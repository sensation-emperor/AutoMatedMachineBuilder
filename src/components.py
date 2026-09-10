"""
Component and Assembly definitions for machine building.

This module provides classes for defining machine components and their assemblies.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import uuid


class ComponentType(Enum):
    """Types of components in a machine."""
    STRUCTURAL = "structural"
    MECHANICAL = "mechanical"
    ELECTRICAL = "electrical"
    ELECTRONIC = "electronic"
    HYDRAULIC = "hydraulic"
    PNEUMATIC = "pneumatic"
    THERMAL = "thermal"
    OPTICAL = "optical"
    SENSOR = "sensor"
    ACTUATOR = "actuator"
    CONTROLLER = "controller"


class ManufacturingMethod(Enum):
    """Manufacturing methods for components."""
    CNC_MACHINING = "cnc_machining"
    ADDITIVE_3D_PRINTING = "additive_3d_printing"
    INJECTION_MOLDING = "injection_molding"
    CASTING = "casting"
    FORGING = "forging"
    SHEET_METAL = "sheet_metal"
    WELDING = "welding"
    ASSEMBLY = "assembly"
    PCB_FABRICATION = "pcb_fabrication"


@dataclass
class Geometry:
    """
    Represents the geometry of a component.
    
    Attributes:
        dimensions: Dimensions in meters (length, width, height)
        volume: Volume in cubic meters
        surface_area: Surface area in square meters
        cad_file: Path to CAD file
        mesh_file: Path to mesh file for simulation
    """
    dimensions: Tuple[float, float, float]  # (length, width, height) in meters
    volume: Optional[float] = None  # m³
    surface_area: Optional[float] = None  # m²
    cad_file: Optional[str] = None
    mesh_file: Optional[str] = None
    
    def __post_init__(self):
        """Calculate volume and surface area if not provided."""
        if self.volume is None:
            self.volume = self.dimensions[0] * self.dimensions[1] * self.dimensions[2]
        if self.surface_area is None:
            l, w, h = self.dimensions
            self.surface_area = 2 * (l*w + l*h + w*h)
    
    def get_bounding_box_volume(self) -> float:
        """Get the bounding box volume."""
        return self.volume


@dataclass
class Component:
    """
    Represents a component in a machine.
    
    Attributes:
        name: Name of the component
        component_type: Type classification of the component
        material: Material name or reference
        geometry: Geometry definition
        mass: Mass in kg
        cost: Cost in USD
        manufacturing_method: How the component is manufactured
        tolerances: Manufacturing tolerances in mm
        supplier: Supplier name
        lead_time_days: Lead time in days
        properties: Additional custom properties
    """
    name: str
    component_type: ComponentType
    material: str
    geometry: Geometry
    mass: float  # kg
    cost: float  # USD
    manufacturing_method: ManufacturingMethod
    tolerances: Optional[float] = None  # mm
    supplier: Optional[str] = None
    lead_time_days: int = 0
    properties: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def __post_init__(self):
        """Validate component properties after initialization."""
        if self.mass <= 0:
            raise ValueError("Mass must be positive")
        if self.cost < 0:
            raise ValueError("Cost cannot be negative")
    
    def get_density(self) -> float:
        """Calculate density from mass and volume."""
        if self.geometry.volume > 0:
            return self.mass / self.geometry.volume
        return 0
    
    def get_cost_per_kg(self) -> float:
        """Calculate cost per kilogram."""
        if self.mass > 0:
            return self.cost / self.mass
        return float('inf')
    
    def estimate_manufacturing_time(self) -> float:
        """
        Estimate manufacturing time in hours based on method and mass.
        
        Returns:
            Estimated manufacturing time in hours
        """
        base_times = {
            ManufacturingMethod.CNC_MACHINING: 2.0,  # hours per kg
            ManufacturingMethod.ADDITIVE_3D_PRINTING: 5.0,  # hours per kg
            ManufacturingMethod.INJECTION_MOLDING: 0.5,  # hours per kg (after mold)
            ManufacturingMethod.CASTING: 1.0,  # hours per kg
            ManufacturingMethod.FORGING: 0.8,  # hours per kg
            ManufacturingMethod.SHEET_METAL: 1.5,  # hours per kg
            ManufacturingMethod.WELDING: 1.2,  # hours per kg
            ManufacturingMethod.ASSEMBLY: 0.3,  # hours per component
            ManufacturingMethod.PCB_FABRICATION: 0.1,  # hours per component
        }
        
        base_time = base_times.get(self.manufacturing_method, 1.0)
        
        if self.manufacturing_method == ManufacturingMethod.ASSEMBLY:
            return base_time
        elif self.manufacturing_method == ManufacturingMethod.PCB_FABRICATION:
            return base_time
        else:
            return base_time * self.mass


@dataclass
class Connection:
    """
    Represents a connection between two components.
    
    Attributes:
        component_a_id: ID of the first component
        component_b_id: ID of the second component
        connection_type: Type of connection (e.g., 'bolted', 'welded', 'soldered')
        degrees_of_freedom: Number of degrees of freedom (0 = fixed, 6 = free)
        properties: Additional connection properties
    """
    component_a_id: str
    component_b_id: str
    connection_type: str
    degrees_of_freedom: int = 0
    properties: dict = field(default_factory=dict)


@dataclass
class Assembly:
    """
    Represents an assembly of components.
    
    Attributes:
        name: Name of the assembly
        components: List of components in the assembly
        connections: Connections between components
        subassemblies: Nested subassemblies
        total_mass: Total mass of the assembly
        total_cost: Total cost of the assembly
        properties: Additional custom properties
    """
    name: str
    components: List[Component] = field(default_factory=list)
    connections: List[Connection] = field(default_factory=list)
    subassemblies: List['Assembly'] = field(default_factory=list)
    properties: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    @property
    def total_mass(self) -> float:
        """Calculate total mass of the assembly."""
        component_mass = sum(c.mass for c in self.components)
        subassembly_mass = sum(a.total_mass for a in self.subassemblies)
        return component_mass + subassembly_mass
    
    @property
    def total_cost(self) -> float:
        """Calculate total cost of the assembly."""
        component_cost = sum(c.cost for c in self.components)
        subassembly_cost = sum(a.total_cost for a in self.subassemblies)
        return component_cost + subassembly_cost
    
    @property
    def component_count(self) -> int:
        """Count total number of components including subassemblies."""
        direct_count = len(self.components)
        subassembly_count = sum(a.component_count for a in self.subassemblies)
        return direct_count + subassembly_count
    
    def add_component(self, component: Component) -> None:
        """Add a component to the assembly."""
        self.components.append(component)
    
    def add_connection(self, connection: Connection) -> None:
        """Add a connection between components."""
        self.connections.append(connection)
    
    def add_subassembly(self, assembly: 'Assembly') -> None:
        """Add a subassembly."""
        self.subassemblies.append(assembly)
    
    def get_all_components(self) -> List[Component]:
        """Get all components recursively including subassemblies."""
        all_components = list(self.components)
        for subassembly in self.subassemblies:
            all_components.extend(subassembly.get_all_components())
        return all_components
    
    def get_component_by_id(self, component_id: str) -> Optional[Component]:
        """Find a component by its ID."""
        for component in self.components:
            if component.id == component_id:
                return component
        for subassembly in self.subassemblies:
            found = subassembly.get_component_by_id(component_id)
            if found:
                return found
        return None
    
    def get_bill_of_materials(self) -> Dict[str, int]:
        """
        Generate a bill of materials (BOM).
        
        Returns:
            Dictionary mapping material names to quantities
        """
        bom = {}
        for component in self.get_all_components():
            material = component.material
            bom[material] = bom.get(material, 0) + 1
        return bom
    
    def validate_connections(self) -> List[str]:
        """
        Validate that all connections reference existing components.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        all_component_ids = {c.id for c in self.get_all_components()}
        
        for connection in self.connections:
            if connection.component_a_id not in all_component_ids:
                errors.append(f"Connection references non-existent component: {connection.component_a_id}")
            if connection.component_b_id not in all_component_ids:
                errors.append(f"Connection references non-existent component: {connection.component_b_id}")
        
        return errors


# Predefined common components for drone manufacturing
def create_drone_motor(name: str = "Brushless Motor", kv: float = 1000) -> Component:
    """Create a standard brushless motor component for drones."""
    return Component(
        name=name,
        component_type=ComponentType.ACTUATOR,
        material="steel_1045",
        geometry=Geometry(dimensions=(0.05, 0.05, 0.04)),
        mass=0.035,
        cost=25.0,
        manufacturing_method=ManufacturingMethod.ASSEMBLY,
        supplier="T-Motor",
        lead_time_days=7,
        properties={"kv": kv, "max_power": "500W"}
    )


def create_drone_propeller(name: str = "Carbon Fiber Propeller", diameter: float = 0.3) -> Component:
    """Create a carbon fiber propeller component."""
    return Component(
        name=name,
        component_type=ComponentType.MECHANICAL,
        material="carbon_fiber",
        geometry=Geometry(dimensions=(diameter, diameter, 0.01)),
        mass=0.015,
        cost=15.0,
        manufacturing_method=ManufacturingMethod.ADDITIVE_3D_PRINTING,
        supplier="APC",
        lead_time_days=3,
        properties={"pitch": "4.5\"", "blades": 2}
    )


def create_flight_controller(name: str = "Flight Controller") -> Component:
    """Create a flight controller electronic component."""
    return Component(
        name=name,
        component_type=ComponentType.CONTROLLER,
        material="abs_plastic",
        geometry=Geometry(dimensions=(0.04, 0.04, 0.015)),
        mass=0.025,
        cost=80.0,
        manufacturing_method=ManufacturingMethod.PCB_FABRICATION,
        supplier="Holybro",
        lead_time_days=5,
        properties={"imu": "MPU6000", "mcu": "STM32F7", "osd": True}
    )


def create_battery_mount(name: str = "Battery Mount") -> Component:
    """Create a battery mount structural component."""
    return Component(
        name=name,
        component_type=ComponentType.STRUCTURAL,
        material="aluminum_6061",
        geometry=Geometry(dimensions=(0.15, 0.08, 0.03)),
        mass=0.05,
        cost=12.0,
        manufacturing_method=ManufacturingMethod.CNC_MACHINING,
        tolerances=0.1,
        lead_time_days=10,
        properties={"battery_type": "4S LiPo", "strap_included": True}
    )
