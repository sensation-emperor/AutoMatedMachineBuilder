"""
Machine Builder - Core system for designing complete machines and manufacturing lines.

This module provides the main MachineBuilder class that orchestrates the design
process using LLMs and agentic workflows.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable, Any
from enum import Enum
import json

try:
    from .components import Component, Assembly, Connection, ComponentType, Geometry, ManufacturingMethod
    from .materials import Material, COMMON_MATERIALS, MaterialType
    from .manufacturing import (
        ManufacturingProcess, ProductionLine, Workstation, ProcessType, AutomationLevel,
        COMMON_PROCESSES, create_drone_production_line
    )
    from .llm_client import LLMManager, create_llm_manager
except ImportError:
    from components import Component, Assembly, Connection, ComponentType, Geometry, ManufacturingMethod
    from materials import Material, COMMON_MATERIALS, MaterialType
    from manufacturing import (
        ManufacturingProcess, ProductionLine, Workstation, ProcessType, AutomationLevel,
        COMMON_PROCESSES, create_drone_production_line
    )
    from llm_client import LLMManager, create_llm_manager


class DesignPhase(Enum):
    """Phases of the machine design process."""
    REQUIREMENTS = "requirements"
    CONCEPTUAL = "conceptual"
    PRELIMINARY = "preliminary"
    DETAILED = "detailed"
    MANUFACTURING = "manufacturing"
    VALIDATION = "validation"


class DesignStatus(Enum):
    """Status of a design."""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class DesignRequirement:
    """
    Represents a design requirement.
    
    Attributes:
        id: Unique identifier
        category: Category (functional, performance, constraint, etc.)
        description: Requirement description
        priority: Priority level (1-5, 5 being highest)
        verified: Whether the requirement has been verified
        properties: Additional custom properties
    """
    id: str
    category: str
    description: str
    priority: int = 3
    verified: bool = False
    properties: dict = field(default_factory=dict)
    
    def __post_init__(self):
        if not 1 <= self.priority <= 5:
            raise ValueError("Priority must be between 1 and 5")


@dataclass
class DesignDecision:
    """
    Represents a design decision with rationale.
    
    Attributes:
        id: Unique identifier
        description: What was decided
        alternatives: Alternative options considered
        rationale: Reasoning for the decision
        impact: Impact on other aspects of the design
        timestamp: When the decision was made
    """
    id: str
    description: str
    alternatives: List[str] = field(default_factory=list)
    rationale: str = ""
    impact: str = ""
    timestamp: str = ""


@dataclass
class MachineDesign:
    """
    Represents a complete machine design.
    
    Attributes:
        name: Name of the machine
        description: Description of the machine's purpose
        requirements: List of design requirements
        assemblies: Hierarchical assembly structure
        decisions: Design decisions made during the process
        current_phase: Current design phase
        status: Design status
        metadata: Additional metadata
    """
    name: str
    description: str = ""
    requirements: List[DesignRequirement] = field(default_factory=list)
    assemblies: List[Assembly] = field(default_factory=list)
    decisions: List[DesignDecision] = field(default_factory=list)
    current_phase: DesignPhase = DesignPhase.REQUIREMENTS
    status: DesignStatus = DesignStatus.DRAFT
    metadata: dict = field(default_factory=dict)
    
    @property
    def total_mass(self) -> float:
        """Calculate total mass of all assemblies."""
        return sum(a.total_mass for a in self.assemblies)
    
    @property
    def total_cost(self) -> float:
        """Calculate total cost of all assemblies."""
        return sum(a.total_cost for a in self.assemblies)
    
    @property
    def component_count(self) -> int:
        """Count total number of components."""
        return sum(a.component_count for a in self.assemblies)
    
    def add_requirement(self, requirement: DesignRequirement) -> None:
        """Add a design requirement."""
        self.requirements.append(requirement)
    
    def add_assembly(self, assembly: Assembly) -> None:
        """Add a top-level assembly."""
        self.assemblies.append(assembly)
    
    def add_decision(self, decision: DesignDecision) -> None:
        """Record a design decision."""
        self.decisions.append(decision)
    
    def get_all_components(self) -> List[Component]:
        """Get all components from all assemblies."""
        all_components = []
        for assembly in self.assemblies:
            all_components.extend(assembly.get_all_components())
        return all_components
    
    def get_bill_of_materials(self) -> Dict[str, int]:
        """Generate complete bill of materials."""
        bom = {}
        for component in self.get_all_components():
            material = component.material
            bom[material] = bom.get(material, 0) + 1
        return bom
    
    def to_dict(self) -> Dict:
        """Convert design to dictionary for serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "phase": self.current_phase.value,
            "status": self.status.value,
            "total_mass_kg": self.total_mass,
            "total_cost_usd": self.total_cost,
            "component_count": self.component_count,
            "requirements_count": len(self.requirements),
            "assemblies_count": len(self.assemblies),
            "decisions_count": len(self.decisions),
        }
    
    def export_json(self, indent: int = 2) -> str:
        """Export design summary as JSON string."""
        return json.dumps(self.to_dict(), indent=indent)


class AgentResult:
    """Represents the result of an agent operation."""
    
    def __init__(self, success: bool, data: Any = None, message: str = ""):
        self.success = success
        self.data = data
        self.message = message
    
    def __bool__(self) -> bool:
        return self.success


class MachineBuilder:
    """
    Main class for building machine designs using automated workflows.
    
    The MachineBuilder orchestrates the design process through various phases,
    from requirements gathering to manufacturing planning. It can integrate
    with LLMs for intelligent design decisions.
    
    Attributes:
        design: Current machine design being built
        llm_manager: LLM manager for AI-assisted design (supports LM Studio and Ollama)
        callbacks: Callback functions for various events
    """
    
    def __init__(self, name: str = "New Machine", use_llm: bool = False):
        """
        Initialize the MachineBuilder.
        
        Args:
            name: Name for the new machine design
            use_llm: Whether to initialize LLM client (default False for offline mode)
        """
        self.design = MachineDesign(name=name)
        self.llm_manager = None
        self.callbacks: Dict[str, List[Callable]] = {}
        self.production_line: Optional[ProductionLine] = None
        
        if use_llm:
            self.initialize_llm()
    
    def initialize_llm(self, provider: str = None) -> bool:
        """
        Initialize the LLM manager with specified or auto-detected provider.
        
        Args:
            provider: LLM provider ('lmstudio', 'ollama', or None for auto-detect)
            
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            self.llm_manager = create_llm_manager()
            if provider and provider.lower() in self.llm_manager.clients:
                self.llm_manager.set_active(provider.lower())
            return self.llm_manager.get_active_client() is not None
        except Exception as e:
            print(f"Failed to initialize LLM: {e}")
            return False
    
    def get_llm_status(self) -> Dict[str, Any]:
        """
        Get status of all configured LLM providers.
        
        Returns:
            Dictionary with status information for each provider
        """
        if not self.llm_manager:
            return {"error": "LLM not initialized"}
        return self.llm_manager.get_status()
    
    def set_active_llm(self, provider: str) -> bool:
        """
        Set the active LLM provider.
        
        Args:
            provider: Provider name ('lmstudio' or 'ollama')
            
        Returns:
            True if successfully set, False otherwise
        """
        if not self.llm_manager:
            return False
        if provider.lower() in self.llm_manager.clients:
            self.llm_manager.set_active(provider.lower())
            return True
        return False
    
    def configure_llm(self, provider: str, **settings) -> bool:
        """
        Configure settings for an LLM provider.
        
        Args:
            provider: Provider name ('lmstudio' or 'ollama')
            **settings: Settings like base_url, model, temperature, max_tokens, enabled
            
        Returns:
            True if configuration successful, False otherwise
        """
        if not self.llm_manager:
            return False
        try:
            self.llm_manager.update_settings(provider.lower(), **settings)
            return True
        except Exception:
            return False
    
    def generate_with_llm(self, prompt: str, system_prompt: str = None, **kwargs) -> str:
        """
        Generate text using the active LLM provider.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text
            
        Raises:
            RuntimeError: If no LLM is available
        """
        if not self.llm_manager:
            raise RuntimeError("LLM not initialized. Call initialize_llm() first or set use_llm=True")
        return self.llm_manager.generate(prompt, system_prompt, **kwargs)
    
    def register_callback(self, event: str, callback: Callable) -> None:
        """
        Register a callback for a specific event.
        
        Args:
            event: Event name (e.g., 'phase_change', 'requirement_added')
            callback: Function to call when event occurs
        """
        if event not in self.callbacks:
            self.callbacks[event] = []
        self.callbacks[event].append(callback)
    
    def _trigger_callback(self, event: str, *args, **kwargs) -> None:
        """Trigger all callbacks for an event."""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                pass  # Silently ignore callback errors
    
    def add_requirement(self, category: str, description: str, priority: int = 3) -> DesignRequirement:
        """
        Add a design requirement.
        
        Args:
            category: Requirement category
            description: Requirement description
            priority: Priority level (1-5)
            
        Returns:
            The created DesignRequirement
        """
        import uuid
        requirement = DesignRequirement(
            id=str(uuid.uuid4()),
            category=category,
            description=description,
            priority=priority
        )
        self.design.add_requirement(requirement)
        self._trigger_callback('requirement_added', requirement)
        return requirement
    
    def define_application(self, application_type: str, context: Dict = None) -> AgentResult:
        """
        Define the machine's application and use case.
        
        Args:
            application_type: Type of application (e.g., 'drone_manufacturing')
            context: Additional context information
            
        Returns:
            AgentResult indicating success or failure
        """
        context = context or {}
        
        # Generate standard requirements based on application type
        application_requirements = {
            'drone_manufacturing': [
                ("functional", "Capable of assembling quadcopter drones"),
                ("performance", "Production rate of at least 10 units per hour"),
                ("performance", "Assembly accuracy within ±0.1mm"),
                ("constraint", "Compatible with standard drone components"),
                ("quality", "Defect rate below 0.5%"),
            ],
            'cnc_machine': [
                ("functional", "3-axis CNC milling capability"),
                ("performance", "Positioning accuracy of ±0.01mm"),
                ("performance", "Spindle speed up to 12,000 RPM"),
                ("constraint", "Work envelope of at least 500x300x200mm"),
            ],
            'robotic_arm': [
                ("functional", "6 degrees of freedom"),
                ("performance", "Payload capacity of at least 5kg"),
                ("performance", "Reach of at least 800mm"),
                ("performance", "Repeatability of ±0.05mm"),
            ],
        }
        
        requirements_list = application_requirements.get(application_type, [])
        
        for category, description in requirements_list:
            self.add_requirement(category, description, priority=4)
        
        # Add custom requirements from context
        for req in context.get('additional_requirements', []):
            self.add_requirement(
                req.get('category', 'general'),
                req.get('description', ''),
                req.get('priority', 3)
            )
        
        self.design.metadata['application_type'] = application_type
        self._trigger_callback('application_defined', application_type)
        
        return AgentResult(
            success=True,
            data={'application_type': application_type, 'requirements_added': len(requirements_list)},
            message=f"Defined application: {application_type}"
        )
    
    def generate_concept(self) -> AgentResult:
        """
        Generate conceptual design based on requirements.
        
        Returns:
            AgentResult with concept data or error message
        """
        if not self.design.requirements:
            return AgentResult(
                success=False,
                message="No requirements defined. Call define_application first."
            )
        
        # Create initial assembly structure based on application
        application_type = self.design.metadata.get('application_type', 'generic')
        
        if application_type == 'drone_manufacturing':
            concept = self._generate_drone_concept()
        elif application_type == 'cnc_machine':
            concept = self._generate_cnc_concept()
        else:
            concept = self._generate_generic_concept()
        
        self.design.current_phase = DesignPhase.CONCEPTUAL
        self._trigger_callback('concept_generated', concept)
        
        return AgentResult(
            success=True,
            data=concept,
            message="Conceptual design generated"
        )
    
    def _generate_drone_concept(self) -> Dict:
        """Generate a drone design concept."""
        try:
            from .components import (
                create_drone_motor, create_drone_propeller,
                create_flight_controller, create_battery_mount
            )
        except ImportError:
            from components import (
                create_drone_motor, create_drone_propeller,
                create_flight_controller, create_battery_mount
            )
        
        # Create propulsion assembly
        propulsion_assembly = Assembly(name="Propulsion System")
        
        # Add 4 motors and propellers for a quadcopter
        for i in range(4):
            motor = create_drone_motor(name=f"Motor {i+1}")
            propeller = create_drone_propeller(name=f"Propeller {i+1}")
            propulsion_assembly.add_component(motor)
            propulsion_assembly.add_component(propeller)
            
            # Connect motor to propeller
            connection = Connection(
                component_a_id=motor.id,
                component_b_id=propeller.id,
                connection_type="shaft_mount",
                degrees_of_freedom=1  # Rotation
            )
            propulsion_assembly.add_connection(connection)
        
        # Create electronics assembly
        electronics_assembly = Assembly(name="Electronics System")
        flight_controller = create_flight_controller()
        battery_mount = create_battery_mount()
        electronics_assembly.add_component(flight_controller)
        electronics_assembly.add_component(battery_mount)
        
        # Create frame assembly
        frame_assembly = Assembly(name="Frame")
        
        # Add arms (simplified as structural components)
        for i in range(4):
            arm = Component(
                name=f"Frame Arm {i+1}",
                component_type=ComponentType.STRUCTURAL,
                material="carbon_fiber",
                geometry=Geometry(dimensions=(0.2, 0.03, 0.02)),
                mass=0.08,
                cost=20.0,
                manufacturing_method=ManufacturingMethod.ADDITIVE_3D_PRINTING,
                lead_time_days=5
            )
            frame_assembly.add_component(arm)
        
        # Center plate
        center_plate = Component(
            name="Center Plate",
            component_type=ComponentType.STRUCTURAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.15, 0.15, 0.005)),
            mass=0.15,
            cost=25.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            tolerances=0.05,
            lead_time_days=7
        )
        frame_assembly.add_component(center_plate)
        
        # Add assemblies to design
        self.design.add_assembly(propulsion_assembly)
        self.design.add_assembly(electronics_assembly)
        self.design.add_assembly(frame_assembly)
        
        return {
            'type': 'quadcopter_drone',
            'assemblies': ['propulsion', 'electronics', 'frame'],
            'estimated_mass': propulsion_assembly.total_mass + electronics_assembly.total_mass + frame_assembly.total_mass,
            'estimated_cost': propulsion_assembly.total_cost + electronics_assembly.total_cost + frame_assembly.total_cost,
        }
    
    def _generate_generic_concept(self) -> Dict:
        """Generate a generic machine concept with complete structure."""
        # Create main assembly
        main_assembly = Assembly(name="Main Assembly")
        
        # Base frame
        base = Component(
            name="Base Frame",
            component_type=ComponentType.STRUCTURAL,
            material="steel_1045",
            geometry=Geometry(dimensions=(0.5, 0.3, 0.1)),
            mass=10.0,
            cost=150.0,
            manufacturing_method=ManufacturingMethod.WELDING,
            lead_time_days=14
        )
        main_assembly.add_component(base)
        
        # Motor mount
        motor_mount = Component(
            name="Motor Mount",
            component_type=ComponentType.STRUCTURAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.2, 0.15, 0.05)),
            mass=2.5,
            cost=45.0,
            manufacturing_method=ManufacturingMethod.CNC_MILLING,
            lead_time_days=7
        )
        main_assembly.add_component(motor_mount)
        
        # Drive shaft
        drive_shaft = Component(
            name="Drive Shaft",
            component_type=ComponentType.MECHANICAL,
            material="steel_4140",
            geometry=Geometry(dimensions=(0.05, 0.05, 0.4)),
            mass=3.2,
            cost=80.0,
            manufacturing_method=ManufacturingMethod.TURNING,
            lead_time_days=10
        )
        main_assembly.add_component(drive_shaft)
        
        # Control panel
        control_panel = Component(
            name="Control Panel",
            component_type=ComponentType.ELECTRICAL,
            material="abs_plastic",
            geometry=Geometry(dimensions=(0.3, 0.02, 0.2)),
            mass=0.8,
            cost=120.0,
            manufacturing_method=ManufacturingMethod.INJECTION_MOLDING,
            lead_time_days=21
        )
        main_assembly.add_component(control_panel)
        
        self.design.add_assembly(main_assembly)
        
        return {
            'type': 'generic_machine',
            'assemblies': ['main'],
            'estimated_mass': main_assembly.total_mass,
            'estimated_cost': main_assembly.total_cost,
            'component_count': len(main_assembly.components)
        }
    
    def _generate_cnc_concept(self) -> Dict:
        """Generate a CNC machine design concept."""
        # Create main structural assembly
        structural_assembly = Assembly(name="Structural Frame")
        
        # Base frame
        base_frame = Component(
            name="Base Frame",
            component_type=ComponentType.STRUCTURAL,
            material="steel_1045",
            geometry=Geometry(dimensions=(1.2, 0.8, 0.3)),
            mass=150.0,
            cost=800.0,
            manufacturing_method=ManufacturingMethod.WELDING,
            tolerances=0.5,
            lead_time_days=21
        )
        structural_assembly.add_component(base_frame)
        
        # Column
        column = Component(
            name="Vertical Column",
            component_type=ComponentType.STRUCTURAL,
            material="steel_1045",
            geometry=Geometry(dimensions=(0.3, 0.4, 1.0)),
            mass=80.0,
            cost=500.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            tolerances=0.1,
            lead_time_days=14
        )
        structural_assembly.add_component(column)
        
        # Create motion assembly
        motion_assembly = Assembly(name="Motion System")
        
        # X-axis linear guide
        x_axis = Component(
            name="X-Axis Linear Guide",
            component_type=ComponentType.MECHANICAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.8, 0.1, 0.08)),
            mass=5.0,
            cost=200.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            supplier="THK",
            lead_time_days=7
        )
        motion_assembly.add_component(x_axis)
        
        # Y-axis linear guide
        y_axis = Component(
            name="Y-Axis Linear Guide",
            component_type=ComponentType.MECHANICAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.5, 0.1, 0.08)),
            mass=4.0,
            cost=180.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            supplier="THK",
            lead_time_days=7
        )
        motion_assembly.add_component(y_axis)
        
        # Z-axis linear guide
        z_axis = Component(
            name="Z-Axis Linear Guide",
            component_type=ComponentType.MECHANICAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.1, 0.1, 0.4)),
            mass=3.0,
            cost=150.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            supplier="THK",
            lead_time_days=7
        )
        motion_assembly.add_component(z_axis)
        
        # Spindle assembly
        spindle_assembly = Assembly(name="Spindle System")
        
        spindle = Component(
            name="Main Spindle",
            component_type=ComponentType.ACTUATOR,
            material="steel_1045",
            geometry=Geometry(dimensions=(0.15, 0.15, 0.3)),
            mass=8.0,
            cost=1200.0,
            manufacturing_method=ManufacturingMethod.ASSEMBLY,
            supplier="HSD",
            lead_time_days=30,
            properties={"max_rpm": 12000, "power_kw": 2.2}
        )
        spindle_assembly.add_component(spindle)
        
        # Tool holder
        tool_holder = Component(
            name="BT30 Tool Holder",
            component_type=ComponentType.MECHANICAL,
            material="steel_1045",
            geometry=Geometry(dimensions=(0.05, 0.05, 0.15)),
            mass=1.5,
            cost=80.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING,
            supplier="Lyndex-Nikken",
            lead_time_days=5,
            properties={"tool_capacity": 10}
        )
        spindle_assembly.add_component(tool_holder)
        
        # Create control assembly
        control_assembly = Assembly(name="Control System")
        
        cnc_controller = Component(
            name="CNC Controller",
            component_type=ComponentType.CONTROLLER,
            material="abs_plastic",
            geometry=Geometry(dimensions=(0.3, 0.2, 0.1)),
            mass=2.0,
            cost=800.0,
            manufacturing_method=ManufacturingMethod.ASSEMBLY,
            supplier="Siemens",
            lead_time_days=14,
            properties={"axes": 3, "interface": "touchscreen"}
        )
        control_assembly.add_component(cnc_controller)
        
        # Servo motors
        for i in range(3):
            servo = Component(
                name=f"Servo Motor {i+1}",
                component_type=ComponentType.ACTUATOR,
                material="steel_1045",
                geometry=Geometry(dimensions=(0.12, 0.12, 0.15)),
                mass=3.5,
                cost=350.0,
                manufacturing_method=ManufacturingMethod.ASSEMBLY,
                supplier="Yaskawa",
                lead_time_days=10,
                properties={"torque_nm": 5.0, "rpm": 3000}
            )
            control_assembly.add_component(servo)
        
        # Add all assemblies to design
        self.design.add_assembly(structural_assembly)
        self.design.add_assembly(motion_assembly)
        self.design.add_assembly(spindle_assembly)
        self.design.add_assembly(control_assembly)
        
        total_mass = (structural_assembly.total_mass + motion_assembly.total_mass + 
                     spindle_assembly.total_mass + control_assembly.total_mass)
        total_cost = (structural_assembly.total_cost + motion_assembly.total_cost + 
                     spindle_assembly.total_cost + control_assembly.total_cost)
        
        return {
            'type': 'cnc_milling_machine',
            'assemblies': ['structural_frame', 'motion_system', 'spindle_system', 'control_system'],
            'estimated_mass': total_mass,
            'estimated_cost': total_cost,
            'axes': 3,
            'work_envelope': {'x': 0.5, 'y': 0.3, 'z': 0.2},
        }
    
    def select_materials(self, criteria: Dict = None) -> AgentResult:
        """
        Select optimal materials for components.
        
        Args:
            criteria: Selection criteria (e.g., {'minimize_cost': True, 'application': 'aerospace'})
            
        Returns:
            AgentResult with material selection results
        """
        criteria = criteria or {}
        
        all_components = self.design.get_all_components()
        selections = []
        
        for component in all_components:
            # Find suitable materials
            suitable_materials = []
            for mat_key, material in COMMON_MATERIALS.items():
                # Check application suitability
                application = criteria.get('application')
                if application and not material.is_suitable_for_application(application):
                    continue
                
                suitable_materials.append({
                    'key': mat_key,
                    'material': material,
                    'score': self._score_material(material, component, criteria)
                })
            
            # Sort by score
            suitable_materials.sort(key=lambda x: x['score'], reverse=True)
            
            if suitable_materials:
                best_match = suitable_materials[0]
                selections.append({
                    'component': component.name,
                    'current_material': component.material,
                    'recommended_material': best_match['material'].name,
                    'score': best_match['score']
                })
        
        self.design.metadata['material_selections'] = selections
        
        return AgentResult(
            success=True,
            data=selections,
            message=f"Selected materials for {len(selections)} components"
        )
    
    def _score_material(self, material: Material, component: Component, criteria: Dict) -> float:
        """Score a material for a given component."""
        score = 0.0
        
        # Prefer lighter materials for most applications
        if criteria.get('minimize_weight', False):
            score += 1000 / material.density
        
        # Prefer cheaper materials
        if criteria.get('minimize_cost', True):  # Default to cost minimization
            score += 100 / material.cost_per_kg
        
        # Prefer stronger materials
        score += material.tensile_strength / 100
        
        # Application-specific bonuses
        application = criteria.get('application')
        if application == 'aerospace' and material.density < 3000:
            score += 50
        elif application == 'automotive' and material.cost_per_kg < 5:
            score += 30
        
        return score
    
    def plan_manufacturing(self) -> AgentResult:
        """
        Plan manufacturing processes and production line.
        
        Returns:
            AgentResult with manufacturing plan
        """
        all_components = self.design.get_all_components()
        
        # Determine required processes
        required_processes = set()
        for component in all_components:
            # Map manufacturing methods to processes
            method_to_process = {
                ManufacturingMethod.CNC_MACHINING: 'cnc_milling',
                ManufacturingMethod.ADDITIVE_3D_PRINTING: 'sla_3d_printing',
                ManufacturingMethod.INJECTION_MOLDING: 'injection_molding',
                ManufacturingMethod.WELDING: 'robotic_welding',
                ManufacturingMethod.ASSEMBLY: 'assembly_station',
                ManufacturingMethod.PCB_FABRICATION: 'automated_assembly',
            }
            
            process_key = method_to_process.get(component.manufacturing_method)
            if process_key and process_key in COMMON_PROCESSES:
                required_processes.add(process_key)
        
        # Create production line
        self.production_line = create_drone_production_line(
            f"{self.design.name} Production Line"
        )
        
        plan = {
            'required_processes': list(required_processes),
            'component_count': len(all_components),
            'production_line': self.production_line.name,
            'workstations': len(self.production_line.workstations),
            'estimated_capacity_per_hour': self.production_line.get_line_capacity(),
        }
        
        self.design.current_phase = DesignPhase.MANUFACTURING
        self._trigger_callback('manufacturing_planned', plan)
        
        return AgentResult(
            success=True,
            data=plan,
            message="Manufacturing plan created"
        )
    
    def simulate_production(self, quantity: int) -> AgentResult:
        """
        Simulate production of a given quantity.
        
        Args:
            quantity: Number of units to produce
            
        Returns:
            AgentResult with simulation results
        """
        if not self.production_line:
            return AgentResult(
                success=False,
                message="No production line configured. Call plan_manufacturing first."
            )
        
        simulation = self.production_line.simulate_production(quantity)
        
        # Calculate material requirements
        bom = self.design.get_bill_of_materials()
        
        results = {
            'simulation': simulation,
            'bill_of_materials': bom,
            'total_units': quantity,
        }
        
        return AgentResult(
            success=True,
            data=results,
            message=f"Simulated production of {quantity} units"
        )
    
    def validate_design(self) -> AgentResult:
        """
        Validate the current design.
        
        Returns:
            AgentResult with validation results
        """
        issues = []
        warnings = []
        
        # Check for requirements
        if not self.design.requirements:
            warnings.append("No requirements defined")
        
        # Check for assemblies
        if not self.design.assemblies:
            issues.append("No assemblies defined")
        
        # Validate each assembly
        for assembly in self.design.assemblies:
            connection_errors = assembly.validate_connections()
            issues.extend(connection_errors)
            
            # Check for components without suppliers
            for component in assembly.get_all_components():
                if not component.supplier and component.manufacturing_method != ManufacturingMethod.ASSEMBLY:
                    warnings.append(f"Component '{component.name}' has no supplier")
                
                # Check lead times
                if component.lead_time_days > 30:
                    warnings.append(f"Component '{component.name}' has long lead time ({component.lead_time_days} days)")
        
        # Check mass and cost estimates
        if self.design.total_mass <= 0:
            issues.append("Invalid total mass")
        
        if self.design.total_cost <= 0:
            issues.append("Invalid total cost")
        
        is_valid = len(issues) == 0
        
        validation_result = {
            'is_valid': is_valid,
            'issues': issues,
            'warnings': warnings,
            'issue_count': len(issues),
            'warning_count': len(warnings),
        }
        
        self.design.current_phase = DesignPhase.VALIDATION
        if is_valid:
            self.design.status = DesignStatus.APPROVED
        else:
            self.design.status = DesignStatus.REJECTED
        
        return AgentResult(
            success=is_valid,
            data=validation_result,
            message="Design validated" if is_valid else f"Design has {len(issues)} issues"
        )
    
    def get_design_summary(self) -> Dict:
        """Get a summary of the current design."""
        return self.design.to_dict()
    
    def export_design(self, format: str = 'json') -> str:
        """
        Export the design in specified format.
        
        Args:
            format: Export format ('json' supported)
            
        Returns:
            Exported design as string
        """
        if format == 'json':
            return self.design.export_json()
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def reset(self, name: str = None) -> None:
        """
        Reset the builder to start a new design.
        
        Args:
            name: Optional new name for the design
        """
        new_name = name or "New Machine"
        self.design = MachineDesign(name=new_name)
        self.production_line = None


def create_drone_design(name: str = "Quadcopter Drone") -> MachineBuilder:
    """
    Convenience function to create a complete drone design.
    
    Args:
        name: Name for the drone design
        
    Returns:
        MachineBuilder with complete drone design
    """
    builder = MachineBuilder(name)
    
    # Define application
    builder.define_application('drone_manufacturing', {
        'additional_requirements': [
            {'category': 'performance', 'description': 'Flight time of at least 20 minutes', 'priority': 4},
            {'category': 'performance', 'description': 'Maximum speed of 60 km/h', 'priority': 3},
            {'category': 'constraint', 'description': 'Total mass under 1.5 kg', 'priority': 5},
        ]
    })
    
    # Generate concept
    builder.generate_concept()
    
    # Select materials
    builder.select_materials({'minimize_weight': True, 'application': 'aerospace'})
    
    # Plan manufacturing
    builder.plan_manufacturing()
    
    return builder
