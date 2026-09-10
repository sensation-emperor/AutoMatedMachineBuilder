"""
Manufacturing process and production line definitions.

This module provides classes for defining manufacturing processes and production lines.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import time


class ProcessType(Enum):
    """Types of manufacturing processes."""
    MACHINING = "machining"
    ADDITIVE = "additive"
    FORMING = "forming"
    JOINING = "joining"
    FINISHING = "finishing"
    ASSEMBLY = "assembly"
    INSPECTION = "inspection"
    HEAT_TREATMENT = "heat_treatment"
    COATING = "coating"
    QUALITY_CONTROL = "quality_control"


class AutomationLevel(Enum):
    """Levels of automation for processes."""
    MANUAL = "manual"
    SEMI_AUTOMATED = "semi_automated"
    AUTOMATED = "automated"
    FULLY_AUTOMATED = "fully_automated"
    ROBOTIC = "robotic"


@dataclass
class MachineCapability:
    """
    Represents the capabilities of a manufacturing machine.
    
    Attributes:
        max_dimensions: Maximum workpiece dimensions (length, width, height) in meters
        min_dimensions: Minimum workpiece dimensions in meters
        max_weight: Maximum workpiece weight in kg
        accuracy: Positioning accuracy in mm
        repeatability: Repeatability in mm
        power: Power consumption in kW
        speed_range: Operating speed range (min, max)
        tool_capacity: Number of tools that can be held
    """
    max_dimensions: Tuple[float, float, float]  # meters
    min_dimensions: Tuple[float, float, float]  # meters
    max_weight: float  # kg
    accuracy: float  # mm
    repeatability: float  # mm
    power: float  # kW
    speed_range: Optional[Tuple[float, float]] = None
    tool_capacity: int = 0
    additional_capabilities: dict = field(default_factory=dict)


@dataclass
class ManufacturingProcess:
    """
    Represents a manufacturing process.
    
    Attributes:
        name: Name of the process
        process_type: Type of manufacturing process
        description: Detailed description
        duration: Estimated duration in hours
        cost_per_hour: Cost per hour in USD
        setup_time: Setup time in hours
        automation_level: Level of automation
        required_skills: Required operator skills
        quality_requirements: Quality specifications
        environmental_impact: Environmental impact factors
        properties: Additional custom properties
    """
    name: str
    process_type: ProcessType
    description: str = ""
    duration: float = 1.0  # hours
    cost_per_hour: float = 50.0  # USD
    setup_time: float = 0.5  # hours
    automation_level: AutomationLevel = AutomationLevel.SEMI_AUTOMATED
    required_skills: List[str] = field(default_factory=list)
    quality_requirements: dict = field(default_factory=dict)
    environmental_impact: dict = field(default_factory=dict)
    properties: dict = field(default_factory=dict)
    
    def estimate_cost(self, quantity: int = 1) -> float:
        """
        Estimate total cost for producing given quantity.
        
        Args:
            quantity: Number of units to produce
            
        Returns:
            Total cost in USD
        """
        # Setup cost is one-time
        setup_cost = self.setup_time * self.cost_per_hour
        
        # Running cost scales with quantity
        running_cost = self.duration * self.cost_per_hour * quantity
        
        return setup_cost + running_cost
    
    def estimate_time(self, quantity: int = 1, batch_size: int = 1) -> float:
        """
        Estimate total time for producing given quantity.
        
        Args:
            quantity: Number of units to produce
            batch_size: Number of units per batch
            
        Returns:
            Total time in hours
        """
        num_batches = (quantity + batch_size - 1) // batch_size
        
        # Setup time per batch
        setup_total = self.setup_time * num_batches
        
        # Production time
        production_total = self.duration * quantity
        
        return setup_total + production_total
    
    def can_process_component(self, component) -> bool:
        """
        Check if this process can handle a given component.
        
        Args:
            component: Component to check
            
        Returns:
            True if the process can handle the component
        """
        # Default implementation - always True
        # Subclasses or specific processes can override
        return True


@dataclass
class Workstation:
    """
    Represents a workstation in a production line.
    
    Attributes:
        name: Name of the workstation
        processes: List of processes that can be performed
        machines: List of machines available
        operators: Number of operators
        cycle_time: Cycle time in hours
        uptime: Uptime percentage (0-100)
        location: Location identifier
        properties: Additional custom properties
    """
    name: str
    processes: List[ManufacturingProcess] = field(default_factory=list)
    machines: List[str] = field(default_factory=list)
    operators: int = 1
    cycle_time: float = 1.0  # hours
    uptime: float = 95.0  # percentage
    location: str = ""
    properties: dict = field(default_factory=dict)
    
    def get_effective_cycle_time(self) -> float:
        """Get cycle time adjusted for uptime."""
        return self.cycle_time / (self.uptime / 100)
    
    def get_throughput_per_hour(self) -> float:
        """Calculate throughput in units per hour."""
        return 1.0 / self.get_effective_cycle_time()
    
    def add_process(self, process: ManufacturingProcess) -> None:
        """Add a process to the workstation."""
        self.processes.append(process)
    
    def remove_process(self, process_name: str) -> bool:
        """Remove a process by name."""
        for i, process in enumerate(self.processes):
            if process.name == process_name:
                self.processes.pop(i)
                return True
        return False


@dataclass
class ProductionLine:
    """
    Represents a complete production line.
    
    Attributes:
        name: Name of the production line
        workstations: Ordered list of workstations
        buffer_capacity: Buffer capacity between stations
        takt_time: Target takt time in hours
        layout: Layout type (linear, u-shaped, cellular)
        properties: Additional custom properties
    """
    name: str
    workstations: List[Workstation] = field(default_factory=list)
    buffer_capacity: int = 10
    takt_time: float = 1.0  # hours
    layout: str = "linear"
    properties: dict = field(default_factory=dict)
    
    def add_workstation(self, workstation: Workstation) -> None:
        """Add a workstation to the production line."""
        self.workstations.append(workstation)
    
    def get_bottleneck(self) -> Optional[Workstation]:
        """
        Identify the bottleneck workstation.
        
        Returns:
            The workstation with the longest effective cycle time
        """
        if not self.workstations:
            return None
        
        return max(self.workstations, key=lambda w: w.get_effective_cycle_time())
    
    def get_line_capacity(self) -> float:
        """
        Calculate the production line capacity.
        
        Returns:
            Maximum throughput in units per hour
        """
        bottleneck = self.get_bottleneck()
        if bottleneck:
            return bottleneck.get_throughput_per_hour()
        return 0
    
    def get_total_cycle_time(self) -> float:
        """
        Calculate total cycle time through all workstations.
        
        Returns:
            Total cycle time in hours
        """
        return sum(w.get_effective_cycle_time() for w in self.workstations)
    
    def calculate_efficiency(self) -> float:
        """
        Calculate line efficiency.
        
        Returns:
            Efficiency as a percentage (0-100)
        """
        if not self.workstations:
            return 0
        
        total_cycle_time = self.get_total_cycle_time()
        bottleneck_time = self.get_bottleneck().get_effective_cycle_time()
        ideal_time = bottleneck_time * len(self.workstations)
        
        if ideal_time > 0:
            return (total_cycle_time / ideal_time) * 100
        return 0
    
    def simulate_production(self, quantity: int, start_time: float = 0) -> Dict:
        """
        Simulate production of a given quantity.
        
        Args:
            quantity: Number of units to produce
            start_time: Start time offset in hours
            
        Returns:
            Simulation results including time, cost, and utilization
        """
        if not self.workstations:
            return {"error": "No workstations in production line"}
        
        bottleneck = self.get_bottleneck()
        bottleneck_time = bottleneck.get_effective_cycle_time()
        
        # First unit takes full cycle time through all stations
        first_unit_time = self.get_total_cycle_time()
        
        # Subsequent units come out at bottleneck rate
        remaining_units_time = bottleneck_time * (quantity - 1)
        
        total_time = first_unit_time + remaining_units_time
        
        # Calculate utilization for each workstation
        utilizations = {}
        for ws in self.workstations:
            ws_time = ws.get_effective_cycle_time()
            utilization = (bottleneck_time / ws_time) * 100 if ws_time > 0 else 0
            utilizations[ws.name] = min(utilization, 100)
        
        return {
            "quantity": quantity,
            "total_time_hours": total_time,
            "first_unit_time_hours": first_unit_time,
            "throughput_per_hour": quantity / total_time if total_time > 0 else 0,
            "bottleneck": bottleneck.name,
            "utilizations": utilizations,
            "line_efficiency": self.calculate_efficiency(),
        }
    
    def optimize_line_balancing(self) -> List[str]:
        """
        Suggest optimizations for line balancing.
        
        Returns:
            List of optimization recommendations
        """
        recommendations = []
        
        if not self.workstations:
            return recommendations
        
        bottleneck = self.get_bottleneck()
        bottleneck_time = bottleneck.get_effective_cycle_time()
        
        # Find underutilized stations
        for ws in self.workstations:
            ws_time = ws.get_effective_cycle_time()
            utilization = (ws_time / bottleneck_time) * 100 if bottleneck_time > 0 else 0
            
            if utilization < 50:
                recommendations.append(
                    f"Workstation '{ws.name}' is underutilized ({utilization:.1f}%). "
                    f"Consider combining tasks or reducing resources."
                )
            elif utilization > 95 and ws != bottleneck:
                recommendations.append(
                    f"Workstation '{ws.name}' is near bottleneck. "
                    f"Monitor for potential issues."
                )
        
        if bottleneck:
            recommendations.append(
                f"Bottleneck is at '{bottleneck.name}'. "
                f"Focus improvement efforts here for maximum impact."
            )
        
        return recommendations


# Predefined manufacturing processes
COMMON_PROCESSES = {
    'cnc_milling': ManufacturingProcess(
        name="CNC Milling",
        process_type=ProcessType.MACHINING,
        description="Computer-controlled milling for precise metal parts",
        duration=2.0,
        cost_per_hour=75.0,
        setup_time=1.0,
        automation_level=AutomationLevel.AUTOMATED,
        required_skills=["CNC Programming", "Metrology"],
        quality_requirements={"tolerance": "±0.01mm", "surface_finish": "Ra 1.6"},
        environmental_impact={"coolant_usage": "moderate", "energy": "high"}
    ),
    'cnc_turning': ManufacturingProcess(
        name="CNC Turning",
        process_type=ProcessType.MACHINING,
        description="Computer-controlled lathe operations",
        duration=1.5,
        cost_per_hour=65.0,
        setup_time=0.75,
        automation_level=AutomationLevel.AUTOMATED,
        required_skills=["CNC Programming", "Tool Selection"],
        quality_requirements={"tolerance": "±0.01mm", "roundness": "0.005mm"}
    ),
    'sla_3d_printing': ManufacturingProcess(
        name="SLA 3D Printing",
        process_type=ProcessType.ADDITIVE,
        description="Stereolithography additive manufacturing",
        duration=4.0,
        cost_per_hour=40.0,
        setup_time=0.5,
        automation_level=AutomationLevel.AUTOMATED,
        required_skills=["CAD Design", "Post-processing"],
        quality_requirements={"layer_height": "0.05mm", "accuracy": "±0.1mm"}
    ),
    'slm_3d_printing': ManufacturingProcess(
        name="SLM Metal 3D Printing",
        process_type=ProcessType.ADDITIVE,
        description="Selective Laser Melting for metal parts",
        duration=8.0,
        cost_per_hour=150.0,
        setup_time=2.0,
        automation_level=AutomationLevel.AUTOMATED,
        required_skills=["Metal AM", "Heat Treatment Knowledge"],
        quality_requirements={"density": ">99.5%", "surface_finish": "Ra 6.3"}
    ),
    'injection_molding': ManufacturingProcess(
        name="Injection Molding",
        process_type=ProcessType.FORMING,
        description="High-volume plastic part production",
        duration=0.05,  # Very fast per part after setup
        cost_per_hour=100.0,
        setup_time=4.0,  # Long setup for mold changes
        automation_level=AutomationLevel.FULLY_AUTOMATED,
        required_skills=["Mold Setup", "Process Optimization"],
        quality_requirements={"dimensional_stability": "±0.05mm"}
    ),
    'robotic_welding': ManufacturingProcess(
        name="Robotic Welding",
        process_type=ProcessType.JOINING,
        description="Automated robotic welding operations",
        duration=0.5,
        cost_per_hour=80.0,
        setup_time=0.5,
        automation_level=AutomationLevel.ROBOTIC,
        required_skills=["Weld Programming", "Fixture Design"],
        quality_requirements={"weld_penetration": "full", "defect_rate": "<0.1%"}
    ),
    'assembly_station': ManufacturingProcess(
        name="Manual Assembly",
        process_type=ProcessType.ASSEMBLY,
        description="Manual assembly operations",
        duration=0.25,
        cost_per_hour=35.0,
        setup_time=0.1,
        automation_level=AutomationLevel.MANUAL,
        required_skills=["Assembly Techniques", "Quality Inspection"],
        quality_requirements={"torque_specifications": "per drawing"}
    ),
    'automated_assembly': ManufacturingProcess(
        name="Automated Assembly",
        process_type=ProcessType.ASSEMBLY,
        description="Robotic assembly with vision systems",
        duration=0.05,
        cost_per_hour=120.0,
        setup_time=1.0,
        automation_level=AutomationLevel.ROBOTIC,
        required_skills=["Robot Programming", "Vision System Setup"],
        quality_requirements={"placement_accuracy": "±0.02mm"}
    ),
    'coordinate_measuring': ManufacturingProcess(
        name="CMM Inspection",
        process_type=ProcessType.INSPECTION,
        description="Coordinate measuring machine inspection",
        duration=0.5,
        cost_per_hour=90.0,
        setup_time=0.25,
        automation_level=AutomationLevel.AUTOMATED,
        required_skills=["GD&T", "CMM Programming"],
        quality_requirements={"measurement_uncertainty": "±0.002mm"}
    ),
    'powder_coating': ManufacturingProcess(
        name="Powder Coating",
        process_type=ProcessType.COATING,
        description="Electrostatic powder coating finish",
        duration=0.3,
        cost_per_hour=45.0,
        setup_time=0.5,
        automation_level=AutomationLevel.SEMI_AUTOMATED,
        required_skills=["Surface Preparation", "Coating Application"],
        quality_requirements={"thickness": "60-80μm", "adhesion": "ASTM D3359 5B"}
    ),
}


def create_drone_production_line(name: str = "Drone Assembly Line") -> ProductionLine:
    """Create a standard drone production line configuration."""
    
    # Frame fabrication workstation
    frame_ws = Workstation(
        name="Frame Fabrication",
        processes=[COMMON_PROCESSES['cnc_milling'], COMMON_PROCESSES['sla_3d_printing']],
        machines=["CNC Mill", "SLA Printer"],
        operators=1,
        cycle_time=2.5,
        uptime=92,
        location="Zone A"
    )
    
    # Electronics assembly workstation
    electronics_ws = Workstation(
        name="Electronics Assembly",
        processes=[COMMON_PROCESSES['automated_assembly']],
        machines=["Pick and Place", "Reflow Oven"],
        operators=1,
        cycle_time=0.5,
        uptime=95,
        location="Zone B"
    )
    
    # Motor assembly workstation
    motor_ws = Workstation(
        name="Motor Assembly",
        processes=[COMMON_PROCESSES['assembly_station']],
        machines=["Balancing Machine", "Test Stand"],
        operators=2,
        cycle_time=0.75,
        uptime=90,
        location="Zone C"
    )
    
    # Final assembly workstation
    final_assembly_ws = Workstation(
        name="Final Assembly",
        processes=[COMMON_PROCESSES['assembly_station']],
        machines=["Assembly Jigs", "Torque Tools"],
        operators=3,
        cycle_time=1.0,
        uptime=95,
        location="Zone D"
    )
    
    # Quality control workstation
    qc_ws = Workstation(
        name="Quality Control",
        processes=[COMMON_PROCESSES['coordinate_measuring']],
        machines=["CMM", "Flight Test Area"],
        operators=2,
        cycle_time=0.5,
        uptime=98,
        location="Zone E"
    )
    
    line = ProductionLine(
        name=name,
        workstations=[frame_ws, electronics_ws, motor_ws, final_assembly_ws, qc_ws],
        buffer_capacity=20,
        takt_time=1.0,
        layout="linear"
    )
    
    return line
