"""
Material definitions for machine building.

This module provides material classes with properties needed for
manufacturing and design decisions.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class MaterialType(Enum):
    """Types of materials used in manufacturing."""
    METAL = "metal"
    POLYMER = "polymer"
    COMPOSITE = "composite"
    CERAMIC = "ceramic"
    SEMICONDUCTOR = "semiconductor"


@dataclass
class Material:
    """
    Represents a material with its physical and mechanical properties.
    
    Attributes:
        name: Name of the material
        material_type: Type classification of the material
        density: Density in kg/m³
        youngs_modulus: Young's modulus in GPa
        tensile_strength: Tensile strength in MPa
        yield_strength: Yield strength in MPa
        thermal_conductivity: Thermal conductivity in W/(m·K)
        electrical_conductivity: Electrical conductivity in S/m
        cost_per_kg: Cost per kilogram in USD
        suppliers: List of supplier names
        properties: Additional custom properties
    """
    name: str
    material_type: MaterialType
    density: float  # kg/m³
    youngs_modulus: float  # GPa
    tensile_strength: float  # MPa
    yield_strength: float  # MPa
    thermal_conductivity: float  # W/(m·K)
    electrical_conductivity: float  # S/m
    cost_per_kg: float  # USD
    suppliers: List[str] = field(default_factory=list)
    properties: dict = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate material properties after initialization."""
        if self.density <= 0:
            raise ValueError("Density must be positive")
        if self.youngs_modulus <= 0:
            raise ValueError("Young's modulus must be positive")
        if self.tensile_strength <= 0:
            raise ValueError("Tensile strength must be positive")
    
    def get_specific_strength(self) -> float:
        """Calculate specific strength (strength-to-weight ratio)."""
        return self.tensile_strength / (self.density * 9.81)
    
    def get_cost_efficiency(self) -> float:
        """Calculate cost efficiency (strength per dollar)."""
        return self.tensile_strength / self.cost_per_kg
    
    def is_suitable_for_application(self, application: str) -> bool:
        """
        Check if material is suitable for a specific application.
        
        Args:
            application: Application type (e.g., 'aerospace', 'automotive', 'electronics')
            
        Returns:
            True if material is suitable for the application
        """
        suitability_rules = {
            'aerospace': lambda m: m.density < 3000 and m.tensile_strength > 300,
            'automotive': lambda m: m.cost_per_kg < 10 and m.yield_strength > 200,
            'electronics': lambda m: m.electrical_conductivity > 1e6 or m.thermal_conductivity > 100,
            'structural': lambda m: m.youngs_modulus > 50 and m.tensile_strength > 400,
        }
        
        rule = suitability_rules.get(application)
        if rule:
            return rule(self)
        return True  # Default to suitable if no rule exists


# Predefined common materials
COMMON_MATERIALS = {
    'aluminum_6061': Material(
        name="Aluminum 6061",
        material_type=MaterialType.METAL,
        density=2700,
        youngs_modulus=68.9,
        tensile_strength=310,
        yield_strength=276,
        thermal_conductivity=167,
        electrical_conductivity=2.6e7,
        cost_per_kg=3.5,
        suppliers=["Alcoa", "Constellium"],
        properties={"weldable": True, "corrosion_resistant": True}
    ),
    'steel_1045': Material(
        name="Steel 1045",
        material_type=MaterialType.METAL,
        density=7850,
        youngs_modulus=205,
        tensile_strength=585,
        yield_strength=310,
        thermal_conductivity=50,
        electrical_conductivity=6.9e6,
        cost_per_kg=1.2,
        suppliers=["ArcelorMittal", "Nucor"],
        properties={"heat_treatable": True, "machinable": True}
    ),
    'carbon_fiber': Material(
        name="Carbon Fiber Reinforced Polymer",
        material_type=MaterialType.COMPOSITE,
        density=1600,
        youngs_modulus=150,
        tensile_strength=1500,
        yield_strength=1200,
        thermal_conductivity=10,
        electrical_conductivity=1e4,
        cost_per_kg=45.0,
        suppliers=["Toray", "Hexcel"],
        properties={"lightweight": True, "high_strength": True}
    ),
    'titanium_ti64': Material(
        name="Titanium Ti-6Al-4V",
        material_type=MaterialType.METAL,
        density=4430,
        youngs_modulus=113.8,
        tensile_strength=950,
        yield_strength=880,
        thermal_conductivity=6.7,
        electrical_conductivity=5.8e5,
        cost_per_kg=35.0,
        suppliers=["Timet", "ATI"],
        properties={"biocompatible": True, "corrosion_resistant": True}
    ),
    'abs_plastic': Material(
        name="ABS Plastic",
        material_type=MaterialType.POLYMER,
        density=1040,
        youngs_modulus=2.3,
        tensile_strength=40,
        yield_strength=35,
        thermal_conductivity=0.2,
        electrical_conductivity=1e-14,
        cost_per_kg=2.5,
        suppliers=["BASF", "LG Chem"],
        properties={"easy_to_mold": True, "impact_resistant": True}
    ),
}
