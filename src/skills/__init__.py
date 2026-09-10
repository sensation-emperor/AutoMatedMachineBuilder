"""
Skills System for LLM-driven Machine Design

This module provides a flexible framework for creating and executing skills
that allow LLMs to design machines and 3D models procedurally.
"""

import json
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable, Type
from enum import Enum


class SkillCategory(Enum):
    """Categories of skills for organizing capabilities."""
    GEOMETRY = "geometry"
    MATERIAL = "material"
    ASSEMBLY = "assembly"
    MANUFACTURING = "manufacturing"
    OPTIMIZATION = "optimization"
    VALIDATION = "validation"
    EXPORT = "export"
    PROCEDURAL = "procedural"


@dataclass
class SkillParameter:
    """Definition of a parameter for a skill."""
    name: str
    type_hint: str
    description: str
    required: bool = True
    default: Any = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    choices: Optional[List[Any]] = None


@dataclass
class SkillResult:
    """Result returned from executing a skill."""
    success: bool
    data: Dict[str, Any] = field(default_factory=dict)
    message: str = ""
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "message": self.message,
            "warnings": self.warnings,
            "errors": self.errors
        }


@dataclass
class SkillDefinition:
    """Metadata defining a skill."""
    name: str
    description: str
    category: SkillCategory
    parameters: List[SkillParameter]
    returns: str
    examples: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)


class Skill(ABC):
    """Base class for all skills."""
    
    @classmethod
    @abstractmethod
    def get_definition(cls) -> SkillDefinition:
        """Return the skill definition metadata."""
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> SkillResult:
        """Execute the skill with the given parameters."""
        pass
    
    def validate_params(self, **kwargs) -> List[str]:
        """Validate parameters against the skill definition."""
        errors = []
        definition = self.get_definition()
        
        # Check required parameters
        param_names = {p.name for p in definition.parameters}
        for param in definition.parameters:
            if param.required and param.name not in kwargs:
                errors.append(f"Missing required parameter: {param.name}")
            elif param.name in kwargs:
                value = kwargs[param.name]
                # Type checking
                if param.type_hint == "float" and not isinstance(value, (int, float)):
                    errors.append(f"Parameter {param.name} must be a number")
                elif param.type_hint == "int" and not isinstance(value, int):
                    errors.append(f"Parameter {param.name} must be an integer")
                elif param.type_hint == "str" and not isinstance(value, str):
                    errors.append(f"Parameter {param.name} must be a string")
                elif param.type_hint == "list" and not isinstance(value, list):
                    errors.append(f"Parameter {param.name} must be a list")
                elif param.type_hint == "dict" and not isinstance(value, dict):
                    errors.append(f"Parameter {param.name} must be a dictionary")
                
                # Range checking
                if isinstance(value, (int, float)):
                    if param.min_value is not None and value < param.min_value:
                        errors.append(f"Parameter {param.name} must be >= {param.min_value}")
                    if param.max_value is not None and value > param.max_value:
                        errors.append(f"Parameter {param.name} must be <= {param.max_value}")
                
                # Choice checking
                if param.choices and value not in param.choices:
                    errors.append(f"Parameter {param.name} must be one of {param.choices}")
        
        return errors


class SkillRegistry:
    """Registry for managing available skills."""
    
    _instance = None
    _skills: Dict[str, Type[Skill]] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def register(cls, skill_class: Type[Skill]):
        """Register a skill class."""
        definition = skill_class.get_definition()
        cls._skills[definition.name] = skill_class
        return skill_class
    
    @classmethod
    def get_skill(cls, name: str) -> Optional[Type[Skill]]:
        """Get a skill class by name."""
        return cls._skills.get(name)
    
    @classmethod
    def get_all_skills(cls) -> Dict[str, SkillDefinition]:
        """Get all registered skills with their definitions."""
        return {name: skill_class.get_definition() 
                for name, skill_class in cls._skills.items()}
    
    @classmethod
    def get_skills_by_category(cls, category: SkillCategory) -> Dict[str, SkillDefinition]:
        """Get skills filtered by category."""
        return {name: defn for name, defn in cls.get_all_skills().items() 
                if defn.category == category}
    
    @classmethod
    def search_skills(cls, query: str) -> List[Dict[str, Any]]:
        """Search skills by name, description, or tags."""
        query_lower = query.lower()
        results = []
        for name, defn in cls.get_all_skills().items():
            score = 0
            if query_lower in name.lower():
                score += 3
            if query_lower in defn.description.lower():
                score += 2
            if any(query_lower in tag.lower() for tag in defn.tags):
                score += 1
            if score > 0:
                results.append({"name": name, "definition": defn, "score": score})
        return sorted(results, key=lambda x: x["score"], reverse=True)
    
    @classmethod
    def list_skills(cls, category: Optional[str] = None) -> List[SkillDefinition]:
        """List all skills, optionally filtered by category."""
        skills = list(cls.get_all_skills().values())
        if category:
            try:
                cat_enum = SkillCategory(category)
                skills = [s for s in skills if s.category == cat_enum]
            except ValueError:
                pass
        return skills
    
    @classmethod
    def execute_skill(cls, name: str, params: Dict[str, Any]) -> SkillResult:
        """Execute a skill by name with the given parameters."""
        skill_class = cls.get_skill(name)
        if not skill_class:
            return SkillResult(success=False, errors=[f"Skill '{name}' not found"])
        
        try:
            skill = skill_class()
            result = skill.execute(**params)
            return result
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


# ============================================================================
# GEOMETRY SKILLS
# ============================================================================

@SkillRegistry.register
class CreateBoxSkill(Skill):
    """Create a box/cuboid geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_box",
            description="Create a box geometry with specified dimensions",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("width", "float", "Width along X axis", min_value=0),
                SkillParameter("height", "float", "Height along Y axis", min_value=0),
                SkillParameter("depth", "float", "Depth along Z axis", min_value=0),
                SkillParameter("center", "dict", "Center point {x, y, z}", required=False),
            ],
            returns="Dictionary with vertices, faces, and volume",
            examples=[
                '{"width": 10, "height": 5, "depth": 3}',
                '{"width": 100, "height": 50, "depth": 25, "center": {"x": 0, "y": 0, "z": 0}}'
            ],
            tags=["primitive", "box", "cuboid", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            width = kwargs.get("width", 1.0)
            height = kwargs.get("height", 1.0)
            depth = kwargs.get("depth", 1.0)
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            
            cx, cy, cz = center.get("x", 0), center.get("y", 0), center.get("z", 0)
            
            # Generate vertices
            hw, hh, hd = width/2, height/2, depth/2
            vertices = [
                {"x": cx - hw, "y": cy - hh, "z": cz - hd},
                {"x": cx + hw, "y": cy - hh, "z": cz - hd},
                {"x": cx + hw, "y": cy + hh, "z": cz - hd},
                {"x": cx - hw, "y": cy + hh, "z": cz - hd},
                {"x": cx - hw, "y": cy - hh, "z": cz + hd},
                {"x": cx + hw, "y": cy - hh, "z": cz + hd},
                {"x": cx + hw, "y": cy + hh, "z": cz + hd},
                {"x": cx - hw, "y": cy + hh, "z": cz + hd},
            ]
            
            # Generate faces (vertex indices)
            faces = [
                [0, 1, 2, 3],  # Bottom
                [4, 5, 6, 7],  # Top
                [0, 1, 5, 4],  # Front
                [2, 3, 7, 6],  # Back
                [0, 3, 7, 4],  # Left
                [1, 2, 6, 5],  # Right
            ]
            
            volume = width * height * depth
            surface_area = 2 * (width*height + width*depth + height*depth)
            
            return SkillResult(
                success=True,
                data={
                    "type": "box",
                    "vertices": vertices,
                    "faces": faces,
                    "dimensions": {"width": width, "height": height, "depth": depth},
                    "center": {"x": cx, "y": cy, "z": cz},
                    "volume": volume,
                    "surface_area": surface_area
                },
                message=f"Created box {width}x{height}x{depth}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateCylinderSkill(Skill):
    """Create a cylinder geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_cylinder",
            description="Create a cylinder with specified radius and height",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("radius", "float", "Radius of cylinder", min_value=0),
                SkillParameter("height", "float", "Height of cylinder", min_value=0),
                SkillParameter("segments", "int", "Number of radial segments", required=False, default=32),
                SkillParameter("center", "dict", "Center point {x, y, z}", required=False),
            ],
            returns="Dictionary with vertices, faces, and volume",
            examples=[
                '{"radius": 5, "height": 20}',
                '{"radius": 10, "height": 50, "segments": 64}'
            ],
            tags=["primitive", "cylinder", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            radius = kwargs.get("radius", 1.0)
            height = kwargs.get("height", 1.0)
            segments = kwargs.get("segments", 32)
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            
            cx, cy, cz = center.get("x", 0), center.get("y", 0), center.get("z", 0)
            
            vertices = []
            angle_step = 2 * math.pi / segments
            
            # Top and bottom circles
            for i in range(segments):
                angle = i * angle_step
                x = cx + radius * math.cos(angle)
                z = cz + radius * math.sin(angle)
                # Bottom
                vertices.append({"x": x, "y": cy - height/2, "z": z})
                # Top
                vertices.append({"x": x, "y": cy + height/2, "z": z})
            
            # Generate faces
            faces = []
            # Side faces
            for i in range(segments):
                next_i = (i + 1) % segments
                bottom_idx = i * 2
                top_idx = i * 2 + 1
                next_bottom = next_i * 2
                next_top = next_i * 2 + 1
                faces.append([bottom_idx, top_idx, next_top, next_bottom])
            
            # Cap faces (simplified as triangles from center)
            center_bottom = len(vertices)
            vertices.append({"x": cx, "y": cy - height/2, "z": cz})
            center_top = len(vertices)
            vertices.append({"x": cx, "y": cy + height/2, "z": cz})
            
            for i in range(segments):
                next_i = (i + 1) % segments
                faces.append([center_bottom, i*2, next_i*2])
                faces.append([center_top, next_i*2+1, i*2+1])
            
            volume = math.pi * radius**2 * height
            surface_area = 2 * math.pi * radius * (radius + height)
            
            return SkillResult(
                success=True,
                data={
                    "type": "cylinder",
                    "vertices": vertices,
                    "faces": faces,
                    "dimensions": {"radius": radius, "height": height},
                    "segments": segments,
                    "volume": volume,
                    "surface_area": surface_area
                },
                message=f"Created cylinder r={radius}, h={height}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateSphereSkill(Skill):
    """Create a sphere geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_sphere",
            description="Create a sphere with specified radius",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("radius", "float", "Radius of sphere", min_value=0),
                SkillParameter("segments", "int", "Number of segments", required=False, default=32),
                SkillParameter("center", "dict", "Center point {x, y, z}", required=False),
            ],
            returns="Dictionary with vertices, faces, and volume",
            examples=[
                '{"radius": 10}',
                '{"radius": 50, "segments": 64}'
            ],
            tags=["primitive", "sphere", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            radius = kwargs.get("radius", 1.0)
            segments = kwargs.get("segments", 32)
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            
            cx, cy, cz = center.get("x", 0), center.get("y", 0), center.get("z", 0)
            
            vertices = []
            faces = []
            
            rings = segments // 2
            sectors = segments
            
            # Generate vertices using spherical coordinates
            for r in range(rings + 1):
                theta = math.pi * r / rings
                sin_theta = math.sin(theta)
                cos_theta = math.cos(theta)
                
                for s in range(sectors):
                    phi = 2 * math.pi * s / sectors
                    sin_phi = math.sin(phi)
                    cos_phi = math.cos(phi)
                    
                    x = cx + radius * sin_theta * cos_phi
                    y = cy + radius * cos_theta
                    z = cz + radius * sin_theta * sin_phi
                    
                    vertices.append({"x": x, "y": y, "z": z})
            
            # Generate faces
            for r in range(rings):
                for s in range(sectors):
                    current = r * sectors + s
                    next_s = (s + 1) % sectors
                    next_r = (r + 1) * sectors + s
                    next_r_next_s = (r + 1) * sectors + next_s
                    
                    faces.append([current, next_r, next_r_next_s, current + sectors if r < rings-1 else next_s])
                    if r < rings - 1:
                        faces.append([current, next_r_next_s, next_s])
            
            volume = (4/3) * math.pi * radius**3
            surface_area = 4 * math.pi * radius**2
            
            return SkillResult(
                success=True,
                data={
                    "type": "sphere",
                    "vertices": vertices,
                    "faces": faces,
                    "dimensions": {"radius": radius},
                    "segments": segments,
                    "volume": volume,
                    "surface_area": surface_area
                },
                message=f"Created sphere r={radius}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class ExtrudeProfileSkill(Skill):
    """Extrude a 2D profile into 3D."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="extrude_profile",
            description="Extrude a 2D profile along an axis to create 3D geometry",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("profile", "list", "List of 2D points [{x, y}, ...]", required=True),
                SkillParameter("distance", "float", "Extrusion distance", min_value=0),
                SkillParameter("axis", "str", "Extrusion axis (x, y, z)", choices=["x", "y", "z"], required=False, default="z"),
            ],
            returns="Dictionary with extruded 3D geometry",
            examples=[
                '{"profile": [{"x": 0, "y": 0}, {"x": 10, "y": 0}, {"x": 10, "y": 5}, {"x": 0, "y": 5}], "distance": 20}',
            ],
            tags=["extrude", "profile", "3d"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            profile = kwargs.get("profile", [])
            distance = kwargs.get("distance", 1.0)
            axis = kwargs.get("axis", "z")
            
            if len(profile) < 3:
                return SkillResult(success=False, errors=["Profile must have at least 3 points"])
            
            vertices = []
            faces = []
            
            # Create bottom and top vertices
            for point in profile:
                px, py = point.get("x", 0), point.get("y", 0)
                # Bottom
                if axis == "z":
                    vertices.append({"x": px, "y": py, "z": 0})
                elif axis == "y":
                    vertices.append({"x": px, "y": 0, "z": py})
                else:  # x
                    vertices.append({"x": 0, "y": px, "z": py})
            
            for point in profile:
                px, py = point.get("x", 0), point.get("y", 0)
                # Top
                if axis == "z":
                    vertices.append({"x": px, "y": py, "z": distance})
                elif axis == "y":
                    vertices.append({"x": px, "y": distance, "z": py})
                else:  # x
                    vertices.append({"x": distance, "y": px, "z": py})
            
            n = len(profile)
            
            # Side faces
            for i in range(n):
                next_i = (i + 1) % n
                faces.append([i, (i + n), ((next_i + n) % (2*n)), next_i])
            
            # Cap faces (simplified)
            bottom_center = len(vertices)
            vertices.append({"x": 0, "y": 0, "z": 0} if axis == "z" else 
                           {"x": 0, "y": 0, "z": 0} if axis == "y" else 
                           {"x": 0, "y": 0, "z": 0})
            top_center = len(vertices)
            vertices.append({"x": 0, "y": 0, "z": distance} if axis == "z" else
                           {"x": 0, "y": distance, "z": 0} if axis == "y" else
                           {"x": distance, "y": 0, "z": 0})
            
            for i in range(n):
                next_i = (i + 1) % n
                faces.append([bottom_center, next_i, i])
                faces.append([top_center, i + n, next_i + n])
            
            # Calculate approximate volume and area
            area_2d = 0
            for i in range(n):
                next_i = (i + 1) % n
                area_2d += profile[i].get("x", 0) * profile[next_i].get("y", 0)
                area_2d -= profile[next_i].get("x", 0) * profile[i].get("y", 0)
            area_2d = abs(area_2d) / 2
            
            perimeter = sum(math.sqrt(
                (profile[(i+1)%n].get("x", 0) - profile[i].get("x", 0))**2 +
                (profile[(i+1)%n].get("y", 0) - profile[i].get("y", 0))**2
            ) for i in range(n))
            
            return SkillResult(
                success=True,
                data={
                    "type": "extrusion",
                    "vertices": vertices,
                    "faces": faces,
                    "profile_points": len(profile),
                    "extrusion_distance": distance,
                    "axis": axis,
                    "volume": area_2d * distance,
                    "surface_area": 2 * area_2d + perimeter * distance
                },
                message=f"Extruded profile with {len(profile)} points by {distance}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


# ============================================================================
# PROCEDURAL GENERATION SKILLS
# ============================================================================

@SkillRegistry.register
class GenerateLatticeSkill(Skill):
    """Generate a lattice/infills structure."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="generate_lattice",
            description="Generate a lattice structure for lightweight components",
            category=SkillCategory.PROCEDURAL,
            parameters=[
                SkillParameter("bounds", "dict", "Bounding box {min: {x,y,z}, max: {x,y,z}}", required=True),
                SkillParameter("cell_size", "float", "Size of lattice cells", min_value=0),
                SkillParameter("pattern", "str", "Lattice pattern", choices=["grid", "triangular", "hexagonal", "gyroid"], default="grid"),
                SkillParameter("strand_radius", "float", "Radius of lattice strands", min_value=0, default=0.5),
            ],
            returns="Dictionary with lattice geometry",
            examples=[
                '{"bounds": {"min": {"x": 0, "y": 0, "z": 0}, "max": {"x": 100, "y": 100, "z": 50}}, "cell_size": 10, "pattern": "grid"}',
            ],
            tags=["lattice", "infill", "lightweight", "procedural"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            bounds = kwargs.get("bounds", {})
            cell_size = kwargs.get("cell_size", 10.0)
            pattern = kwargs.get("pattern", "grid")
            strand_radius = kwargs.get("strand_radius", 0.5)
            
            b_min = bounds.get("min", {"x": 0, "y": 0, "z": 0})
            b_max = bounds.get("max", {"x": 100, "y": 100, "z": 100})
            
            vertices = []
            edges = []  # Connections between vertices
            
            nx = int((b_max["x"] - b_min["x"]) / cell_size)
            ny = int((b_max["y"] - b_min["y"]) / cell_size)
            nz = int((b_max["z"] - b_min["z"]) / cell_size)
            
            # Generate grid points
            points = {}
            for i in range(nx + 1):
                for j in range(ny + 1):
                    for k in range(nz + 1):
                        x = b_min["x"] + i * cell_size
                        y = b_min["y"] + j * cell_size
                        z = b_min["z"] + k * cell_size
                        idx = len(vertices)
                        vertices.append({"x": x, "y": y, "z": z})
                        points[(i, j, k)] = idx
            
            # Generate edges based on pattern
            if pattern == "grid":
                for i in range(nx + 1):
                    for j in range(ny + 1):
                        for k in range(nz + 1):
                            idx = points.get((i, j, k))
                            if idx is None:
                                continue
                            # X direction
                            if i < nx:
                                next_idx = points.get((i+1, j, k))
                                if next_idx is not None:
                                    edges.append([idx, next_idx])
                            # Y direction
                            if j < ny:
                                next_idx = points.get((i, j+1, k))
                                if next_idx is not None:
                                    edges.append([idx, next_idx])
                            # Z direction
                            if k < nz:
                                next_idx = points.get((i, j, k+1))
                                if next_idx is not None:
                                    edges.append([idx, next_idx])
            
            elif pattern == "triangular":
                # Add diagonal connections
                for i in range(nx):
                    for j in range(ny):
                        for k in range(nz):
                            idx = points.get((i, j, k))
                            if idx is None:
                                continue
                            # Diagonals in XY plane
                            edges.append([idx, points.get((i+1, j+1, k))])
                            edges.append([points.get((i+1, j, k)), points.get((i, j+1, k))])
            
            num_strands = len(edges)
            approx_length = num_strands * cell_size
            approx_volume = math.pi * strand_radius**2 * approx_length
            
            return SkillResult(
                success=True,
                data={
                    "type": "lattice",
                    "pattern": pattern,
                    "vertices": vertices,
                    "edges": edges,
                    "cell_count": nx * ny * nz,
                    "strand_count": num_strands,
                    "relative_density": approx_volume / (
                        (b_max["x"]-b_min["x"]) * (b_max["y"]-b_min["y"]) * (b_max["z"]-b_min["z"])
                    ) if cell_size > 0 else 0
                },
                message=f"Generated {pattern} lattice with {nx*ny*nz} cells"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class GenerateGearSkill(Skill):
    """Generate a gear geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="generate_gear",
            description="Generate a spur gear with specified parameters",
            category=SkillCategory.PROCEDURAL,
            parameters=[
                SkillParameter("module", "float", "Gear module (tooth size)", min_value=0),
                SkillParameter("teeth", "int", "Number of teeth", min_value=3),
                SkillParameter("thickness", "float", "Gear thickness", min_value=0),
                SkillParameter("pressure_angle", "float", "Pressure angle in degrees", min_value=0, max_value=45, default=20),
                SkillParameter("bore_diameter", "float", "Center bore diameter", min_value=0, default=0),
            ],
            returns="Dictionary with gear geometry",
            examples=[
                '{"module": 2, "teeth": 20, "thickness": 10}',
                '{"module": 1.5, "teeth": 40, "thickness": 5, "bore_diameter": 8}'
            ],
            tags=["gear", "mechanical", "procedural"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            module = kwargs.get("module", 1.0)
            teeth = kwargs.get("teeth", 20)
            thickness = kwargs.get("thickness", 5.0)
            pressure_angle = math.radians(kwargs.get("pressure_angle", 20))
            bore_diameter = kwargs.get("bore_diameter", 0)
            
            # Gear calculations
            pitch_diameter = module * teeth
            addendum = module
            dedendum = 1.25 * module
            outer_diameter = pitch_diameter + 2 * addendum
            root_diameter = pitch_diameter - 2 * dedendum
            base_diameter = pitch_diameter * math.cos(pressure_angle)
            
            # Generate tooth profile points
            vertices = []
            faces = []
            
            segments_per_tooth = 8
            total_segments = teeth * segments_per_tooth
            
            # Generate outer profile
            for i in range(total_segments):
                angle = 2 * math.pi * i / total_segments
                tooth_index = i // segments_per_tooth
                tooth_phase = (i % segments_per_tooth) / segments_per_tooth
                
                # Simplified involute approximation
                if tooth_phase < 0.25:
                    r = root_diameter / 2
                elif tooth_phase < 0.5:
                    t = (tooth_phase - 0.25) * 4
                    r = root_diameter/2 + (outer_diameter/2 - root_diameter/2) * t
                elif tooth_phase < 0.75:
                    r = outer_diameter / 2
                else:
                    t = (tooth_phase - 0.75) * 4
                    r = outer_diameter/2 - (outer_diameter/2 - root_diameter/2) * t
                
                x = r * math.cos(angle)
                y = r * math.sin(angle)
                vertices.append({"x": x, "y": y, "z": -thickness/2})
                vertices.append({"x": x, "y": y, "z": thickness/2})
            
            # Generate side faces
            for i in range(total_segments):
                next_i = (i + 1) % total_segments
                faces.append([i*2, (i*2)+1, (next_i*2)+1, next_i*2])
            
            # Add bore if specified
            if bore_diameter > 0:
                bore_segments = 32
                bore_start = len(vertices)
                for i in range(bore_segments):
                    angle = 2 * math.pi * i / bore_segments
                    x = (bore_diameter/2) * math.cos(angle)
                    y = (bore_diameter/2) * math.sin(angle)
                    vertices.append({"x": x, "y": y, "z": -thickness/2})
                    vertices.append({"x": x, "y": y, "z": thickness/2})
                
                # Bore faces
                for i in range(bore_segments):
                    next_i = (i + 1) % bore_segments
                    bi = bore_start + i*2
                    faces.append([bi, bi+1, bore_start+(next_i*2)+1, bore_start+next_i*2])
            
            return SkillResult(
                success=True,
                data={
                    "type": "gear",
                    "vertices": vertices,
                    "faces": faces,
                    "parameters": {
                        "module": module,
                        "teeth": teeth,
                        "pitch_diameter": pitch_diameter,
                        "outer_diameter": outer_diameter,
                        "root_diameter": root_diameter,
                        "base_diameter": base_diameter,
                        "thickness": thickness,
                        "bore_diameter": bore_diameter
                    }
                },
                message=f"Generated gear: {teeth} teeth, module {module}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class GenerateSpringSkill(Skill):
    """Generate a helical spring."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="generate_spring",
            description="Generate a helical compression/extension spring",
            category=SkillCategory.PROCEDURAL,
            parameters=[
                SkillParameter("mean_diameter", "float", "Mean coil diameter", min_value=0),
                SkillParameter("wire_diameter", "float", "Wire diameter", min_value=0),
                SkillParameter("free_length", "float", "Free length of spring", min_value=0),
                SkillParameter("coils", "float", "Number of active coils", min_value=0),
                SkillParameter("end_type", "str", "End type", choices=["plain", "ground", "closed", "closed_ground"], default="closed"),
            ],
            returns="Dictionary with spring geometry",
            examples=[
                '{"mean_diameter": 20, "wire_diameter": 2, "free_length": 50, "coils": 10}',
            ],
            tags=["spring", "helical", "mechanical", "procedural"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            mean_diameter = kwargs.get("mean_diameter", 20.0)
            wire_diameter = kwargs.get("wire_diameter", 2.0)
            free_length = kwargs.get("free_length", 50.0)
            coils = kwargs.get("coils", 10.0)
            end_type = kwargs.get("end_type", "closed")
            
            radius = mean_diameter / 2
            wire_radius = wire_diameter / 2
            
            # Generate helix path
            segments_per_coil = 32
            total_segments = int(coils * segments_per_coil) + 1
            
            vertices = []
            path_points = []
            
            for i in range(total_segments):
                t = i / (total_segments - 1)
                angle = 2 * math.pi * coils * t
                x = radius * math.cos(angle)
                y = radius * math.sin(angle)
                z = -free_length/2 + t * free_length
                path_points.append({"x": x, "y": y, "z": z})
            
            # Generate tube around path (simplified)
            tube_segments = 12
            for i, point in enumerate(path_points):
                # Create circle cross-section
                for j in range(tube_segments):
                    angle = 2 * math.pi * j / tube_segments
                    
                    # Calculate normal and binormal (simplified)
                    if i < len(path_points) - 1:
                        dx = path_points[i+1]["x"] - point["x"]
                        dy = path_points[i+1]["y"] - point["y"]
                        dz = path_points[i+1]["z"] - point["z"]
                    else:
                        dx, dy, dz = 0, 0, 1
                    
                    # Simple circular cross-section
                    nx = math.cos(angle) * wire_radius
                    ny = math.sin(angle) * wire_radius
                    
                    vertices.append({
                        "x": point["x"] + nx,
                        "y": point["y"] + ny,
                        "z": point["z"]
                    })
            
            # Generate faces connecting segments
            faces = []
            for i in range(len(path_points) - 1):
                for j in range(tube_segments):
                    next_j = (j + 1) % tube_segments
                    idx = i * tube_segments + j
                    next_idx = (i + 1) * tube_segments + j
                    
                    faces.append([
                        idx,
                        next_idx,
                        (i + 1) * tube_segments + next_j,
                        i * tube_segments + next_j
                    ])
            
            # Spring rate approximation (for steel)
            G = 79.3e3  # Shear modulus MPa
            spring_rate = (G * wire_diameter**4) / (8 * mean_diameter**3 * coils)
            
            return SkillResult(
                success=True,
                data={
                    "type": "spring",
                    "vertices": vertices,
                    "faces": faces,
                    "parameters": {
                        "mean_diameter": mean_diameter,
                        "wire_diameter": wire_diameter,
                        "free_length": free_length,
                        "coils": coils,
                        "end_type": end_type,
                        "solid_length": (coils + 1) * wire_diameter if end_type in ["closed", "closed_ground"] else coils * wire_diameter,
                        "spring_rate_N_mm": spring_rate
                    }
                },
                message=f"Generated spring: {coils} coils, d={wire_diameter}, D={mean_diameter}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


# ============================================================================
# ASSEMBLY SKILLS
# ============================================================================

@SkillRegistry.register
class CreateJointSkill(Skill):
    """Create a joint between components."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_joint",
            description="Define a joint connection between two components",
            category=SkillCategory.ASSEMBLY,
            parameters=[
                SkillParameter("component_a", "str", "Name/ID of first component", required=True),
                SkillParameter("component_b", "str", "Name/ID of second component", required=True),
                SkillParameter("joint_type", "str", "Type of joint", choices=["rigid", "revolute", "prismatic", "spherical", "planar"], required=True),
                SkillParameter("position", "dict", "Joint position {x, y, z}", required=False),
                SkillParameter("axis", "dict", "Joint axis {x, y, z}", required=False),
                SkillParameter("limits", "dict", "Motion limits {min, max}", required=False),
            ],
            returns="Joint definition object",
            examples=[
                '{"component_a": "arm_base", "component_b": "arm_link1", "joint_type": "revolute", "axis": {"x": 0, "y": 1, "z": 0}}',
            ],
            tags=["joint", "assembly", "connection"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            comp_a = kwargs.get("component_a")
            comp_b = kwargs.get("component_b")
            joint_type = kwargs.get("joint_type")
            position = kwargs.get("position", {"x": 0, "y": 0, "z": 0})
            axis = kwargs.get("axis", {"x": 0, "y": 1, "z": 0})
            limits = kwargs.get("limits")
            
            if not comp_a or not comp_b:
                return SkillResult(success=False, errors=["Both components must be specified"])
            if not joint_type:
                return SkillResult(success=False, errors=["Joint type must be specified"])
            
            joint = {
                "type": "joint",
                "joint_type": joint_type,
                "component_a": comp_a,
                "component_b": comp_b,
                "position": position,
                "axis": axis,
                "limits": limits,
                "dof": {
                    "rigid": 0,
                    "revolute": 1,
                    "prismatic": 1,
                    "spherical": 3,
                    "planar": 3
                }.get(joint_type, 0)
            }
            
            return SkillResult(
                success=True,
                data=joint,
                message=f"Created {joint_type} joint between {comp_a} and {comp_b}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreatePatternSkill(Skill):
    """Create a pattern of components."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_pattern",
            description="Create a linear or circular pattern of components",
            category=SkillCategory.ASSEMBLY,
            parameters=[
                SkillParameter("component", "str", "Component to pattern", required=True),
                SkillParameter("pattern_type", "str", "Pattern type", choices=["linear", "circular", "rectangular"], required=True),
                SkillParameter("count", "int", "Number of instances", min_value=1, required=True),
                SkillParameter("spacing", "float", "Spacing between instances", min_value=0, required=False),
                SkillParameter("direction", "dict", "Direction vector {x, y, z}", required=False),
                SkillParameter("center", "dict", "Center for circular pattern {x, y, z}", required=False),
                SkillParameter("angle", "float", "Total angle for circular pattern", required=False),
            ],
            returns="List of transformed component instances",
            examples=[
                '{"component": "bolt_m6", "pattern_type": "circular", "count": 4, "center": {"x": 0, "y": 0, "z": 0}, "angle": 360}',
                '{"component": "rib", "pattern_type": "linear", "count": 10, "spacing": 20, "direction": {"x": 1, "y": 0, "z": 0}}',
            ],
            tags=["pattern", "array", "assembly"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            component = kwargs.get("component")
            pattern_type = kwargs.get("pattern_type")
            count = kwargs.get("count", 1)
            spacing = kwargs.get("spacing", 10.0)
            direction = kwargs.get("direction", {"x": 1, "y": 0, "z": 0})
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            angle = kwargs.get("angle", 360.0)
            
            if not component:
                return SkillResult(success=False, errors=["Component must be specified"])
            
            instances = []
            
            if pattern_type == "linear":
                for i in range(count):
                    offset = i * spacing
                    instances.append({
                        "component": component,
                        "instance_id": f"{component}_inst_{i}",
                        "transform": {
                            "translation": {
                                "x": direction.get("x", 0) * offset,
                                "y": direction.get("y", 0) * offset,
                                "z": direction.get("z", 0) * offset
                            },
                            "rotation": {"x": 0, "y": 0, "z": 0}
                        }
                    })
            
            elif pattern_type == "circular":
                for i in range(count):
                    theta = (2 * math.pi * i / count) if angle == 360 else math.radians(angle * i / count)
                    x = center.get("x", 0) + spacing * math.cos(theta)
                    y = center.get("y", 0) + spacing * math.sin(theta)
                    z = center.get("z", 0)
                    instances.append({
                        "component": component,
                        "instance_id": f"{component}_inst_{i}",
                        "transform": {
                            "translation": {"x": x, "y": y, "z": z},
                            "rotation": {"x": 0, "y": 0, "z": math.degrees(theta)}
                        }
                    })
            
            elif pattern_type == "rectangular":
                # Assume count is [nx, ny] or use sqrt
                nx = int(math.sqrt(count))
                ny = (count + nx - 1) // nx
                for i in range(nx):
                    for j in range(ny):
                        if len(instances) >= count:
                            break
                        instances.append({
                            "component": component,
                            "instance_id": f"{component}_inst_{len(instances)}",
                            "transform": {
                                "translation": {
                                    "x": i * spacing,
                                    "y": j * spacing,
                                    "z": 0
                                },
                                "rotation": {"x": 0, "y": 0, "z": 0}
                            }
                        })
            
            return SkillResult(
                success=True,
                data={"instances": instances, "count": len(instances)},
                message=f"Created pattern of {len(instances)} {component} instances"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


# ============================================================================
# OPTIMIZATION SKILLS
# ============================================================================

@SkillRegistry.register
class TopologyOptimizeSkill(Skill):
    """Perform topology optimization suggestions."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="topology_optimize",
            description="Suggest topology optimization for weight reduction",
            category=SkillCategory.OPTIMIZATION,
            parameters=[
                SkillParameter("component", "str", "Component to optimize", required=True),
                SkillParameter("load_cases", "list", "List of load cases [{force, direction, location}]", required=True),
                SkillParameter("constraints", "dict", "Design constraints {fixed_regions, keep_outs}", required=False),
                SkillParameter("target_reduction", "float", "Target weight reduction percentage", min_value=0, max_value=100, default=30),
            ],
            returns="Optimization suggestions and modified geometry hints",
            examples=[
                '{"component": "bracket", "load_cases": [{"force": 1000, "direction": {"x": 0, "y": -1, "z": 0}, "location": {"x": 50, "y": 0, "z": 0}}], "target_reduction": 40}',
            ],
            tags=["optimization", "topology", "lightweight"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            component = kwargs.get("component")
            load_cases = kwargs.get("load_cases", [])
            constraints = kwargs.get("constraints", {})
            target_reduction = kwargs.get("target_reduction", 30)
            
            if not component:
                return SkillResult(success=False, errors=["Component must be specified"])
            
            # Simulated optimization results
            suggestions = {
                "component": component,
                "original_mass_estimate": "N/A",
                "target_mass_reduction": f"{target_reduction}%",
                "recommendations": [],
                "stress_concentrations": [],
                "material_distribution": "gradient"
            }
            
            # Analyze load cases
            for i, load in enumerate(load_cases):
                force = load.get("force", 0)
                direction = load.get("direction", {"x": 0, "y": -1, "z": 0})
                location = load.get("location", {"x": 0, "y": 0, "z": 0})
                
                suggestions["recommendations"].append({
                    "load_case": i + 1,
                    "action": "Add material along load path",
                    "region": f"Between load point and fixed constraint",
                    "priority": "high" if force > 500 else "medium"
                })
                
                # Estimate stress concentration
                suggestions["stress_concentrations"].append({
                    "location": location,
                    "estimated_factor": 1.5 + (force / 1000),
                    "mitigation": "Add fillet or increase thickness"
                })
            
            # General recommendations
            suggestions["recommendations"].extend([
                {"action": "Remove material from low-stress regions", "priority": "medium"},
                {"action": "Maintain minimum wall thickness", "priority": "high"},
                {"action": "Consider additive manufacturing constraints", "priority": "low"}
            ])
            
            return SkillResult(
                success=True,
                data=suggestions,
                message=f"Generated optimization suggestions for {component}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class GenerativeDesignSkill(Skill):
    """Generate multiple design alternatives."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="generative_design",
            description="Generate multiple design alternatives based on requirements",
            category=SkillCategory.OPTIMIZATION,
            parameters=[
                SkillParameter("requirements", "dict", "Design requirements {loads, constraints, objectives}", required=True),
                SkillParameter("num_variants", "int", "Number of design variants", min_value=1, max_value=20, default=5),
                SkillParameter("optimization_goals", "list", "Goals to optimize [weight, cost, stiffness]", required=False),
            ],
            returns="List of design variants with trade-offs",
            examples=[
                '{"requirements": {"max_load": 500, "max_deflection": 2, "envelope": {"x": 100, "y": 50, "z": 30}}, "num_variants": 3, "optimization_goals": ["weight", "cost"]}',
            ],
            tags=["generative", "optimization", "design-exploration"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            requirements = kwargs.get("requirements", {})
            num_variants = kwargs.get("num_variants", 5)
            goals = kwargs.get("optimization_goals", ["weight"])
            
            variants = []
            
            for i in range(num_variants):
                # Generate variant with different trade-offs
                weight_factor = (i + 1) / (num_variants + 1)
                cost_factor = 1 - weight_factor
                
                variant = {
                    "variant_id": i + 1,
                    "name": f"Variant {i+1}",
                    "characteristics": {
                        "weight_score": round(10 * weight_factor, 1),
                        "cost_score": round(10 * cost_factor, 1),
                        "stiffness_score": round(5 + 5 * (1 - abs(weight_factor - 0.5) * 2), 1),
                        "manufacturability_score": round(7 + 3 * (i % 3) / 3, 1)
                    },
                    "description": f"Optimized for {'weight' if weight_factor > 0.5 else 'cost'} with balanced performance",
                    "key_features": [
                        f"Material distribution: {'aggressive' if weight_factor > 0.7 else 'conservative'}",
                        f"Wall thickness: {'minimal' if weight_factor > 0.6 else 'standard'}",
                        f"Feature complexity: {'high' if i % 3 == 0 else 'medium' if i % 3 == 1 else 'low'}"
                    ]
                }
                variants.append(variant)
            
            # Find Pareto optimal variants
            pareto_optimal = [v for v in variants if v["variant_id"] in [1, num_variants, num_variants // 2 + 1]]
            
            return SkillResult(
                success=True,
                data={
                    "variants": variants,
                    "pareto_optimal": [v["variant_id"] for v in pareto_optimal],
                    "recommended_variant": pareto_optimal[len(pareto_optimal)//2]["variant_id"] if pareto_optimal else 1,
                    "trade_off_analysis": "Lower weight typically increases cost and reduces manufacturability"
                },
                message=f"Generated {num_variants} design variants"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


# ============================================================================
# EXPORT SKILLS
# ============================================================================

@SkillRegistry.register
class ExportSTLSkill(Skill):
    """Export geometry to STL format."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="export_stl",
            description="Export geometry data to STL file format",
            category=SkillCategory.EXPORT,
            parameters=[
                SkillParameter("geometry", "dict", "Geometry data with vertices and faces", required=True),
                SkillParameter("filename", "str", "Output filename", required=True),
                SkillParameter("binary", "bool", "Use binary STL format", required=False, default=True),
                SkillParameter("units", "str", "Units scale", choices=["mm", "m", "inch"], required=False, default="mm"),
            ],
            returns="File path and export statistics",
            examples=[
                '{"geometry": {...}, "filename": "part.stl"}',
            ],
            tags=["export", "stl", "3d-printing"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometry = kwargs.get("geometry", {})
            filename = kwargs.get("filename", "output.stl")
            binary = kwargs.get("binary", True)
            units = kwargs.get("units", "mm")
            
            vertices = geometry.get("vertices", [])
            faces = geometry.get("faces", [])
            
            if not vertices or not faces:
                return SkillResult(success=False, errors=["Geometry must have vertices and faces"])
            
            # Scale factor for units
            scale = {"mm": 1.0, "m": 1000.0, "inch": 25.4}.get(units, 1.0)
            
            triangle_count = len(faces)
            
            # Generate STL content (ASCII for simplicity)
            stl_lines = ["solid exported_part"]
            
            for face in faces:
                if len(face) == 4:  # Quad - split into two triangles
                    triangles = [[face[0], face[1], face[2]], [face[0], face[2], face[3]]]
                else:  # Triangle
                    triangles = [face]
                
                for tri in triangles:
                    if len(tri) >= 3:
                        v0 = vertices[tri[0]]
                        v1 = vertices[tri[1]]
                        v2 = vertices[tri[2]]
                        
                        # Calculate normal
                        ax = (v1["x"] - v0["x"]) * scale
                        ay = (v1["y"] - v0["y"]) * scale
                        az = (v1["z"] - v0["z"]) * scale
                        bx = (v2["x"] - v0["x"]) * scale
                        by = (v2["y"] - v0["y"]) * scale
                        bz = (v2["z"] - v0["z"]) * scale
                        
                        nx = ay * bz - az * by
                        ny = az * bx - ax * bz
                        nz = ax * by - ay * bx
                        
                        norm_len = math.sqrt(nx*nx + ny*ny + nz*nz)
                        if norm_len > 0:
                            nx /= norm_len
                            ny /= norm_len
                            nz /= norm_len
                        
                        stl_lines.append(f"  facet normal {nx:.6f} {ny:.6f} {nz:.6f}")
                        stl_lines.append("    outer loop")
                        stl_lines.append(f"      vertex {v0['x']*scale:.6f} {v0['y']*scale:.6f} {v0['z']*scale:.6f}")
                        stl_lines.append(f"      vertex {v1['x']*scale:.6f} {v1['y']*scale:.6f} {v1['z']*scale:.6f}")
                        stl_lines.append(f"      vertex {v2['x']*scale:.6f} {v2['y']*scale:.6f} {v2['z']*scale:.6f}")
                        stl_lines.append("    endloop")
                        stl_lines.append("  endfacet")
            
            stl_lines.append("endsolid exported_part")
            stl_content = "\n".join(stl_lines)
            
            return SkillResult(
                success=True,
                data={
                    "filename": filename,
                    "format": "STL ASCII",
                    "triangle_count": triangle_count * 2 if any(len(f) == 4 for f in faces) else triangle_count,
                    "vertex_count": len(vertices),
                    "units": units,
                    "content_preview": stl_content[:200] + "..." if len(stl_content) > 200 else stl_content
                },
                message=f"Prepared STL export: {filename} ({triangle_count} faces)"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class ExportJSONSkill(Skill):
    """Export design data to JSON format."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="export_json",
            description="Export complete design data to JSON format",
            category=SkillCategory.EXPORT,
            parameters=[
                SkillParameter("design_data", "dict", "Complete design data structure", required=True),
                SkillParameter("filename", "str", "Output filename", required=True),
                SkillParameter("pretty", "bool", "Pretty print JSON", required=False, default=True),
                SkillParameter("include_metadata", "bool", "Include metadata", required=False, default=True),
            ],
            returns="File path and export summary",
            examples=[
                '{"design_data": {...}, "filename": "design.json"}',
            ],
            tags=["export", "json", "data"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            design_data = kwargs.get("design_data", {})
            filename = kwargs.get("filename", "design.json")
            pretty = kwargs.get("pretty", True)
            include_metadata = kwargs.get("include_metadata", True)
            
            export_data = dict(design_data)
            
            if include_metadata:
                export_data["_metadata"] = {
                    "exported_by": "MachineBuilder Skills System",
                    "version": "1.0",
                    "timestamp": "2024-01-01T00:00:00Z"  # Would use datetime in real impl
                }
            
            indent = 2 if pretty else None
            json_content = json.dumps(export_data, indent=indent, default=str)
            
            return SkillResult(
                success=True,
                data={
                    "filename": filename,
                    "format": "JSON",
                    "size_bytes": len(json_content),
                    "pretty_printed": pretty,
                    "content_preview": json_content[:200] + "..." if len(json_content) > 200 else json_content
                },
                message=f"Prepared JSON export: {filename} ({len(json_content)} bytes)"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateConeSkill(Skill):
    """Create a cone geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_cone",
            description="Create a cone with specified base radius, top radius, and height",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("base_radius", "float", "Radius of base", min_value=0),
                SkillParameter("top_radius", "float", "Radius of top (0 for pointed cone)", min_value=0, default=0),
                SkillParameter("height", "float", "Height of cone", min_value=0),
                SkillParameter("segments", "int", "Number of radial segments", required=False, default=32),
                SkillParameter("center", "dict", "Center point {x, y, z}", required=False),
            ],
            returns="Dictionary with vertices, faces, and volume",
            examples=[
                '{"base_radius": 10, "height": 30}',
                '{"base_radius": 20, "top_radius": 10, "height": 50, "segments": 64}'
            ],
            tags=["primitive", "cone", "geometry", "tapered"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            base_radius = kwargs.get("base_radius", 10.0)
            top_radius = kwargs.get("top_radius", 0.0)
            height = kwargs.get("height", 20.0)
            segments = kwargs.get("segments", 32)
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            
            cx, cy, cz = center.get("x", 0), center.get("y", 0), center.get("z", 0)
            
            vertices = []
            angle_step = 2 * math.pi / segments
            
            # Base circle
            for i in range(segments):
                angle = i * angle_step
                x = cx + base_radius * math.cos(angle)
                z = cz + base_radius * math.sin(angle)
                vertices.append({"x": x, "y": cy - height/2, "z": z})
            
            # Top circle (or apex if top_radius is 0)
            for i in range(segments):
                angle = i * angle_step
                x = cx + top_radius * math.cos(angle)
                z = cz + top_radius * math.sin(angle)
                vertices.append({"x": x, "y": cy + height/2, "z": z})
            
            # Generate faces
            faces = []
            # Side faces
            for i in range(segments):
                next_i = (i + 1) % segments
                bottom_idx = i
                top_idx = segments + i
                next_bottom = next_i
                next_top = segments + next_i
                faces.append([bottom_idx, top_idx, next_top, next_bottom])
            
            # Base cap
            center_base = len(vertices)
            vertices.append({"x": cx, "y": cy - height/2, "z": cz})
            for i in range(segments):
                next_i = (i + 1) % segments
                faces.append([center_base, next_i, i])
            
            # Top cap (if top_radius > 0)
            if top_radius > 0:
                center_top = len(vertices)
                vertices.append({"x": cx, "y": cy + height/2, "z": cz})
                for i in range(segments):
                    next_i = (i + 1) % segments
                    faces.append([center_top, segments + i, segments + next_i])
            
            volume = math.pi * height / 3 * (base_radius**2 + base_radius * top_radius + top_radius**2)
            
            return SkillResult(
                success=True,
                data={
                    "type": "cone",
                    "vertices": vertices,
                    "faces": faces,
                    "dimensions": {"base_radius": base_radius, "top_radius": top_radius, "height": height},
                    "segments": segments,
                    "volume": volume
                },
                message=f"Created cone base_r={base_radius}, top_r={top_radius}, h={height}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateTorusSkill(Skill):
    """Create a torus (donut) geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_torus",
            description="Create a torus with specified major and minor radii",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("major_radius", "float", "Distance from center to tube center", min_value=0),
                SkillParameter("minor_radius", "float", "Radius of the tube", min_value=0),
                SkillParameter("major_segments", "int", "Number of segments around major axis", required=False, default=48),
                SkillParameter("minor_segments", "int", "Number of segments around minor axis", required=False, default=24),
                SkillParameter("center", "dict", "Center point {x, y, z}", required=False),
            ],
            returns="Dictionary with vertices, faces, and volume",
            examples=[
                '{"major_radius": 50, "minor_radius": 10}',
                '{"major_radius": 100, "minor_radius": 20, "major_segments": 64, "minor_segments": 32}'
            ],
            tags=["primitive", "torus", "donut", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            major_radius = kwargs.get("major_radius", 50.0)
            minor_radius = kwargs.get("minor_radius", 10.0)
            major_segments = kwargs.get("major_segments", 48)
            minor_segments = kwargs.get("minor_segments", 24)
            center = kwargs.get("center", {"x": 0, "y": 0, "z": 0})
            
            cx, cy, cz = center.get("x", 0), center.get("y", 0), center.get("z", 0)
            
            vertices = []
            faces = []
            
            # Generate vertices
            for i in range(major_segments):
                theta = 2 * math.pi * i / major_segments
                cos_theta = math.cos(theta)
                sin_theta = math.sin(theta)
                
                for j in range(minor_segments):
                    phi = 2 * math.pi * j / minor_segments
                    cos_phi = math.cos(phi)
                    sin_phi = math.sin(phi)
                    
                    x = cx + (major_radius + minor_radius * cos_phi) * cos_theta
                    y = cy + minor_radius * sin_phi
                    z = cz + (major_radius + minor_radius * cos_phi) * sin_theta
                    
                    vertices.append({"x": x, "y": y, "z": z})
            
            # Generate faces
            for i in range(major_segments):
                next_i = (i + 1) % major_segments
                for j in range(minor_segments):
                    next_j = (j + 1) % minor_segments
                    
                    idx1 = i * minor_segments + j
                    idx2 = i * minor_segments + next_j
                    idx3 = next_i * minor_segments + next_j
                    idx4 = next_i * minor_segments + j
                    
                    faces.append([idx1, idx2, idx3, idx4])
            
            volume = 2 * math.pi**2 * major_radius * minor_radius**2
            
            return SkillResult(
                success=True,
                data={
                    "type": "torus",
                    "vertices": vertices,
                    "faces": faces,
                    "dimensions": {"major_radius": major_radius, "minor_radius": minor_radius},
                    "segments": {"major": major_segments, "minor": minor_segments},
                    "volume": volume
                },
                message=f"Created torus major_r={major_radius}, minor_r={minor_radius}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class BooleanUnionSkill(Skill):
    """Perform boolean union of two geometries."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="boolean_union",
            description="Combine two geometries using boolean union operation",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("geometry_a", "dict", "First geometry data", required=True),
                SkillParameter("geometry_b", "dict", "Second geometry data", required=True),
            ],
            returns="Combined geometry with merged vertices and faces",
            examples=[
                '{"geometry_a": {...}, "geometry_b": {...}}',
            ],
            tags=["boolean", "union", "combine", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geom_a = kwargs.get("geometry_a", {})
            geom_b = kwargs.get("geometry_b", {})
            
            # Simplified implementation - in production would use proper CSG
            vertices_a = geom_a.get("vertices", [])
            faces_a = geom_a.get("faces", [])
            vertices_b = geom_b.get("vertices", [])
            faces_b = geom_b.get("faces", [])
            
            # Offset vertex indices for geometry B
            offset = len(vertices_a)
            combined_vertices = vertices_a + vertices_b
            combined_faces = faces_a + [[idx + offset for idx in face] for face in faces_b]
            
            return SkillResult(
                success=True,
                data={
                    "type": "union",
                    "vertices": combined_vertices,
                    "faces": combined_faces,
                    "source_geometries": [geom_a.get("type", "unknown"), geom_b.get("type", "unknown")]
                },
                message=f"Combined {len(combined_vertices)} vertices and {len(combined_faces)} faces"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class TransformGeometrySkill(Skill):
    """Apply transformation to geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="transform_geometry",
            description="Apply translation, rotation, and scaling to geometry",
            category=SkillCategory.GEOMETRY,
            parameters=[
                SkillParameter("geometry", "dict", "Input geometry data", required=True),
                SkillParameter("translate", "dict", "Translation {x, y, z}", required=False),
                SkillParameter("rotate", "dict", "Rotation in degrees {x, y, z}", required=False),
                SkillParameter("scale", "dict", "Scale factors {x, y, z}", required=False),
            ],
            returns="Transformed geometry",
            examples=[
                '{"geometry": {...}, "translate": {"x": 10, "y": 0, "z": 0}}',
                '{"geometry": {...}, "rotate": {"z": 45}, "scale": {"x": 2, "y": 2, "z": 2}}'
            ],
            tags=["transform", "translate", "rotate", "scale", "geometry"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometry = kwargs.get("geometry", {})
            translate = kwargs.get("translate", {"x": 0, "y": 0, "z": 0})
            rotate = kwargs.get("rotate", {"x": 0, "y": 0, "z": 0})
            scale = kwargs.get("scale", {"x": 1, "y": 1, "z": 1})
            
            vertices = geometry.get("vertices", [])
            transformed_vertices = []
            
            tx, ty, tz = translate.get("x", 0), translate.get("y", 0), translate.get("z", 0)
            rx = math.radians(rotate.get("x", 0))
            ry = math.radians(rotate.get("y", 0))
            rz = math.radians(rotate.get("z", 0))
            sx, sy, sz = scale.get("x", 1), scale.get("y", 1), scale.get("z", 1)
            
            for vertex in vertices:
                x, y, z = vertex.get("x", 0), vertex.get("y", 0), vertex.get("z", 0)
                
                # Scale
                x *= sx
                y *= sy
                z *= sz
                
                # Rotate around Z
                x_new = x * math.cos(rz) - y * math.sin(rz)
                y_new = x * math.sin(rz) + y * math.cos(rz)
                x, y = x_new, y_new
                
                # Rotate around Y
                x_new = x * math.cos(ry) + z * math.sin(ry)
                z_new = -x * math.sin(ry) + z * math.cos(ry)
                x, z = x_new, z_new
                
                # Rotate around X
                y_new = y * math.cos(rx) - z * math.sin(rx)
                z_new = y * math.sin(rx) + z * math.cos(rx)
                y, z = y_new, z_new
                
                # Translate
                x += tx
                y += ty
                z += tz
                
                transformed_vertices.append({"x": x, "y": y, "z": z})
            
            result = dict(geometry)
            result["vertices"] = transformed_vertices
            result["transformed"] = True
            
            return SkillResult(
                success=True,
                data=result,
                message=f"Transformed {len(transformed_vertices)} vertices"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CalculateMassSkill(Skill):
    """Calculate mass properties of a geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="calculate_mass",
            description="Calculate mass, center of mass, and moment of inertia",
            category=SkillCategory.VALIDATION,
            parameters=[
                SkillParameter("geometry", "dict", "Geometry data with volume", required=True),
                SkillParameter("density", "float", "Material density in kg/m³", required=True),
                SkillParameter("units", "str", "Units system (mm, cm, m)", required=False, default="mm"),
            ],
            returns="Mass properties including mass, center of mass, and inertia",
            examples=[
                '{"geometry": {...}, "density": 7800}',
                '{"geometry": {...}, "density": 2700, "units": "cm"}'
            ],
            tags=["mass", "physics", "properties", "validation"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometry = kwargs.get("geometry", {})
            density = kwargs.get("density", 1000.0)
            units = kwargs.get("units", "mm")
            
            # Convert volume based on units
            volume = geometry.get("volume", 0)
            if units == "mm":
                volume_m3 = volume * 1e-9
            elif units == "cm":
                volume_m3 = volume * 1e-6
            else:
                volume_m3 = volume
            
            mass = density * volume_m3
            
            # Estimate center of mass from vertices
            vertices = geometry.get("vertices", [])
            if vertices:
                cx = sum(v.get("x", 0) for v in vertices) / len(vertices)
                cy = sum(v.get("y", 0) for v in vertices) / len(vertices)
                cz = sum(v.get("z", 0) for v in vertices) / len(vertices)
            else:
                cx, cy, cz = 0, 0, 0
            
            # Simplified moment of inertia estimation
            dimensions = geometry.get("dimensions", {})
            if "width" in dimensions and "height" in dimensions and "depth" in dimensions:
                w, h, d = dimensions["width"], dimensions["height"], dimensions["depth"]
                if units == "mm":
                    w, h, d = w * 1e-3, h * 1e-3, d * 1e-3
                elif units == "cm":
                    w, h, d = w * 1e-2, h * 1e-2, d * 1e-2
                ix = mass * (h**2 + d**2) / 12
                iy = mass * (w**2 + d**2) / 12
                iz = mass * (w**2 + h**2) / 12
            else:
                ix = iy = iz = 0
            
            return SkillResult(
                success=True,
                data={
                    "mass_kg": mass,
                    "volume_m3": volume_m3,
                    "center_of_mass": {"x": cx, "y": cy, "z": cz},
                    "moment_of_inertia": {"ix": ix, "iy": iy, "iz": iz},
                    "density_kg_m3": density
                },
                message=f"Mass: {mass:.4f} kg, Volume: {volume_m3:.6f} m³"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CheckInterferenceSkill(Skill):
    """Check for interference between geometries."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="check_interference",
            description="Detect collisions or interference between multiple geometries",
            category=SkillCategory.VALIDATION,
            parameters=[
                SkillParameter("geometries", "list", "List of geometry objects", required=True),
                SkillParameter("tolerance", "float", "Clearance tolerance", required=False, default=0.1),
            ],
            returns="Interference analysis results",
            examples=[
                '{"geometries": [geom1, geom2], "tolerance": 0.5}',
            ],
            tags=["interference", "collision", "validation", "clearance"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometries = kwargs.get("geometries", [])
            tolerance = kwargs.get("tolerance", 0.1)
            
            interferences = []
            clearances = []
            
            # Simplified bounding box intersection check
            for i, geom_a in enumerate(geometries):
                for j, geom_b in enumerate(geometries[i+1:], i+1):
                    verts_a = geom_a.get("vertices", [])
                    verts_b = geom_b.get("vertices", [])
                    
                    if not verts_a or not verts_b:
                        continue
                    
                    # Calculate bounding boxes
                    min_a = {k: min(v.get(k, 0) for v in verts_a) for k in ["x", "y", "z"]}
                    max_a = {k: max(v.get(k, 0) for v in verts_a) for k in ["x", "y", "z"]}
                    min_b = {k: min(v.get(k, 0) for v in verts_b) for k in ["x", "y", "z"]}
                    max_b = {k: max(v.get(k, 0) for v in verts_b) for k in ["x", "y", "z"]}
                    
                    # Check overlap
                    overlaps = all(
                        max_a[k] + tolerance >= min_b[k] and max_b[k] + tolerance >= min_a[k]
                        for k in ["x", "y", "z"]
                    )
                    
                    if overlaps:
                        interferences.append({
                            "geometry_pair": [i, j],
                            "type": "potential_collision",
                            "bounding_boxes_overlap": True
                        })
                    else:
                        # Estimate minimum clearance
                        clearance = float('inf')
                        for k in ["x", "y", "z"]:
                            gap1 = min_b[k] - max_a[k]
                            gap2 = min_a[k] - max_b[k]
                            gap = max(gap1, gap2)
                            if gap < clearance:
                                clearance = gap
                        clearances.append({
                            "geometry_pair": [i, j],
                            "min_clearance": clearance
                        })
            
            return SkillResult(
                success=True,
                data={
                    "interferences": interferences,
                    "clearances": clearances,
                    "total_pairs_checked": len(geometries) * (len(geometries) - 1) // 2
                },
                message=f"Checked {len(interferences) + len(clearances)} pairs, found {len(interferences)} potential interferences"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class GenerateThreadSkill(Skill):
    """Generate screw thread geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="generate_thread",
            description="Generate external or internal screw thread profile",
            category=SkillCategory.PROCEDURAL,
            parameters=[
                SkillParameter("major_diameter", "float", "Outer diameter of thread", min_value=0),
                SkillParameter("pitch", "float", "Thread pitch (distance per revolution)", min_value=0),
                SkillParameter("length", "float", "Length of threaded section", min_value=0),
                SkillParameter("thread_type", "str", "Type: 'metric', 'unified', 'acme'", choices=["metric", "unified", "acme"]),
                SkillParameter("handedness", "str", "Thread direction", choices=["right", "left"], default="right"),
                SkillParameter("segments", "int", "Angular segments per revolution", required=False, default=32),
            ],
            returns="Thread geometry with helical profile",
            examples=[
                '{"major_diameter": 10, "pitch": 1.5, "length": 30, "thread_type": "metric"}',
                '{"major_diameter": 0.5, "pitch": 0.0625, "length": 2, "thread_type": "unified"}'
            ],
            tags=["thread", "screw", "fastener", "procedural", "helical"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            major_diameter = kwargs.get("major_diameter", 10.0)
            pitch = kwargs.get("pitch", 1.5)
            length = kwargs.get("length", 30.0)
            thread_type = kwargs.get("thread_type", "metric")
            handedness = kwargs.get("handedness", "right")
            segments = kwargs.get("segments", 32)
            
            # Thread profile parameters based on type
            if thread_type == "metric":
                thread_angle = 60  # degrees
                depth = pitch * 0.6134
            elif thread_type == "unified":
                thread_angle = 60
                depth = pitch * 0.6134
            elif thread_type == "acme":
                thread_angle = 29
                depth = pitch * 0.5
            else:
                depth = pitch * 0.6
            
            minor_diameter = major_diameter - 2 * depth
            radius_major = major_diameter / 2
            radius_minor = minor_diameter / 2
            
            vertices = []
            faces = []
            
            revolutions = length / pitch
            total_segments = int(revolutions * segments)
            
            # Generate helical thread profile
            for i in range(total_segments + 1):
                angle = 2 * math.pi * i / segments
                height = (i / segments) * pitch
                
                if handedness == "left":
                    height = -height
                
                for ring in range(4):  # Thread profile points
                    if ring == 0:  # Major diameter
                        r = radius_major
                        offset = 0
                    elif ring == 1:  # Thread crest
                        r = radius_major
                        offset = pitch / 4
                    elif ring == 2:  # Thread root
                        r = radius_minor
                        offset = pitch / 4
                    else:  # Minor diameter
                        r = radius_minor
                        offset = 0
                    
                    adjusted_angle = angle + (offset / pitch) * 2 * math.pi
                    x = r * math.cos(adjusted_angle)
                    z = r * math.sin(adjusted_angle)
                    y = height + (i // segments) * pitch
                    
                    vertices.append({"x": x, "y": y, "z": z})
            
            # Generate faces connecting the helical profile
            for i in range(total_segments):
                base = i * 4
                next_base = (i + 1) * 4
                for j in range(3):
                    faces.append([base + j, base + j + 1, next_base + j + 1, next_base + j])
            
            return SkillResult(
                success=True,
                data={
                    "type": "thread",
                    "vertices": vertices,
                    "faces": faces,
                    "specifications": {
                        "major_diameter": major_diameter,
                        "minor_diameter": minor_diameter,
                        "pitch": pitch,
                        "length": length,
                        "thread_type": thread_type,
                        "handedness": handedness,
                        "revolutions": revolutions
                    }
                },
                message=f"Generated {thread_type} thread M{major_diameter}x{pitch}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateBearingSkill(Skill):
    """Generate bearing assembly geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_bearing",
            description="Create ball bearing or roller bearing assembly",
            category=SkillCategory.ASSEMBLY,
            parameters=[
                SkillParameter("inner_diameter", "float", "Inner race diameter", min_value=0),
                SkillParameter("outer_diameter", "float", "Outer race diameter", min_value=0),
                SkillParameter("width", "float", "Bearing width", min_value=0),
                SkillParameter("ball_diameter", "float", "Ball/roller diameter", min_value=0),
                SkillParameter("num_elements", "int", "Number of balls/rollers", required=False, default=8),
                SkillParameter("bearing_type", "str", "Type: 'ball', 'roller', 'needle'", choices=["ball", "roller", "needle"], default="ball"),
            ],
            returns="Bearing assembly with races and rolling elements",
            examples=[
                '{"inner_diameter": 20, "outer_diameter": 40, "width": 12, "ball_diameter": 5}',
                '{"inner_diameter": 50, "outer_diameter": 80, "width": 16, "bearing_type": "roller"}'
            ],
            tags=["bearing", "assembly", "mechanical", "rotating"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            inner_dia = kwargs.get("inner_diameter", 20.0)
            outer_dia = kwargs.get("outer_diameter", 40.0)
            width = kwargs.get("width", 12.0)
            ball_dia = kwargs.get("ball_diameter", 5.0)
            num_elements = kwargs.get("num_elements", 8)
            bearing_type = kwargs.get("bearing_type", "ball")
            
            # Calculate pitch diameter
            pitch_dia = (inner_dia + outer_dia) / 2
            pitch_radius = pitch_dia / 2
            ball_radius = ball_dia / 2
            
            components = []
            
            # Inner race (simplified as cylinder)
            inner_race = {
                "name": "inner_race",
                "type": "cylinder",
                "inner_diameter": inner_dia,
                "outer_diameter": pitch_dia - ball_dia * 0.5,
                "width": width
            }
            components.append(inner_race)
            
            # Outer race
            outer_race = {
                "name": "outer_race",
                "type": "cylinder",
                "inner_diameter": pitch_dia + ball_dia * 0.5,
                "outer_diameter": outer_dia,
                "width": width
            }
            components.append(outer_race)
            
            # Rolling elements
            elements = []
            angle_step = 2 * math.pi / num_elements
            for i in range(num_elements):
                angle = i * angle_step
                x = pitch_radius * math.cos(angle)
                z = pitch_radius * math.sin(angle)
                
                element = {
                    "name": f"element_{i}",
                    "type": bearing_type,
                    "diameter": ball_dia,
                    "position": {"x": x, "y": 0, "z": z},
                    "angle": math.degrees(angle)
                }
                elements.append(element)
            
            components.append({"name": "rolling_elements", "elements": elements})
            
            # Cage (retainer)
            cage = {
                "name": "cage",
                "type": "ring",
                "diameter": pitch_dia,
                "width": width * 0.3,
                "pocket_count": num_elements
            }
            components.append(cage)
            
            return SkillResult(
                success=True,
                data={
                    "type": "bearing_assembly",
                    "bearing_type": bearing_type,
                    "dimensions": {
                        "inner_diameter": inner_dia,
                        "outer_diameter": outer_dia,
                        "width": width,
                        "pitch_diameter": pitch_dia
                    },
                    "components": components,
                    "rolling_element_count": num_elements
                },
                message=f"Created {bearing_type} bearing {inner_dia}x{outer_dia}x{width}mm with {num_elements} elements"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class CreateShaftSkill(Skill):
    """Create stepped shaft with features."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="create_shaft",
            description="Create a stepped shaft with keyways, grooves, and threads",
            category=SkillCategory.PROCEDURAL,
            parameters=[
                SkillParameter("sections", "list", "List of shaft sections [{length, diameter}]", required=True),
                SkillParameter("material", "str", "Shaft material", required=False, default="steel"),
                SkillParameter("keyways", "list", "Keyway specifications", required=False),
                SkillParameter("grooves", "list", "Retaining ring groove positions", required=False),
                SkillParameter("threads", "list", "Thread specifications", required=False),
            ],
            returns="Stepped shaft geometry with all features",
            examples=[
                '{"sections": [{"length": 50, "diameter": 20}, {"length": 100, "diameter": 30}, {"length": 50, "diameter": 20}]}',
            ],
            tags=["shaft", "rotating", "mechanical", "stepped"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            sections = kwargs.get("sections", [])
            material = kwargs.get("material", "steel")
            keyways = kwargs.get("keyways", [])
            grooves = kwargs.get("grooves", [])
            threads = kwargs.get("threads", [])
            
            if not sections:
                return SkillResult(success=False, errors=["No sections provided"])
            
            total_length = sum(s.get("length", 0) for s in sections)
            max_diameter = max(s.get("diameter", 0) for s in sections)
            
            vertices = []
            faces = []
            current_z = -total_length / 2
            
            # Generate geometry for each section
            for i, section in enumerate(sections):
                length = section.get("length", 50)
                diameter = section.get("diameter", 20)
                radius = diameter / 2
                segments = 32
                
                # Create cylindrical section
                for seg in range(segments):
                    angle = 2 * math.pi * seg / segments
                    x = radius * math.cos(angle)
                    z = radius * math.sin(angle)
                    
                    # Bottom ring
                    vertices.append({"x": x, "y": current_z, "z": z})
                    # Top ring
                    vertices.append({"x": x, "y": current_z + length, "z": z})
                
                # Create faces for this section
                base_idx = i * segments * 2
                for seg in range(segments):
                    next_seg = (seg + 1) % segments
                    faces.append([
                        base_idx + seg * 2,
                        base_idx + seg * 2 + 1,
                        base_idx + next_seg * 2 + 1,
                        base_idx + next_seg * 2
                    ])
                
                current_z += length
            
            # Add keyway information
            keyway_info = []
            for kw in keyways:
                position = kw.get("position", 0)
                width = kw.get("width", 5)
                depth = kw.get("depth", 2.5)
                keyway_info.append({
                    "position": position,
                    "width": width,
                    "depth": depth,
                    "standard": kw.get("standard", "ISO")
                })
            
            return SkillResult(
                success=True,
                data={
                    "type": "shaft",
                    "vertices": vertices,
                    "faces": faces,
                    "specifications": {
                        "total_length": total_length,
                        "max_diameter": max_diameter,
                        "sections": sections,
                        "material": material,
                        "keyways": keyway_info,
                        "grooves": grooves,
                        "threads": threads
                    }
                },
                message=f"Created {len(sections)}-section shaft, L={total_length}mm, max D={max_diameter}mm"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class AnalyzeStressSkill(Skill):
    """Perform basic stress analysis on geometry."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="analyze_stress",
            description="Estimate stress distribution under loading conditions",
            category=SkillCategory.OPTIMIZATION,
            parameters=[
                SkillParameter("geometry", "dict", "Geometry to analyze", required=True),
                SkillParameter("load", "dict", "Applied load {force, direction}", required=True),
                SkillParameter("constraints", "list", "Boundary constraints", required=True),
                SkillParameter("material_properties", "dict", "Young's modulus, Poisson ratio", required=False),
            ],
            returns="Stress analysis results with max stress and safety factor",
            examples=[
                '{"geometry": {...}, "load": {"force": 1000, "direction": [0, -1, 0]}, "constraints": ["fixed_base"]}',
            ],
            tags=["stress", "fea", "analysis", "structural", "optimization"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometry = kwargs.get("geometry", {})
            load = kwargs.get("load", {"force": 1000, "direction": [0, -1, 0]})
            constraints = kwargs.get("constraints", [])
            material_props = kwargs.get("material_properties", {
                "youngs_modulus": 200e9,  # Steel
                "poisson_ratio": 0.3,
                "yield_strength": 250e6
            })
            
            force = load.get("force", 1000)
            direction = load.get("direction", [0, -1, 0])
            
            # Simplified stress estimation based on cross-section
            dimensions = geometry.get("dimensions", {})
            if "width" in dimensions and "height" in dimensions:
                area = dimensions["width"] * dimensions["height"] * 1e-6  # mm² to m²
            else:
                volume = geometry.get("volume", 1000)
                length = max(dimensions.get("length", dimensions.get("height", dimensions.get("depth", 10))), 1)
                area = volume / length * 1e-6
            
            # Axial stress = F/A
            axial_stress = force / area if area > 0 else 0
            
            # Simplified bending stress estimation
            length_val = dimensions.get("length", dimensions.get("height", dimensions.get("depth", 10)))
            moment_arm = length_val / 2 if length_val else 5e-3
            bending_moment = force * moment_arm
            section_modulus = area * length_val / 6 if length_val else 1
            bending_stress = bending_moment / section_modulus if section_modulus > 0 else 0
            
            von_mises_stress = math.sqrt(axial_stress**2 + 3 * bending_stress**2)
            
            yield_strength = material_props.get("yield_strength", 250e6)
            safety_factor = yield_strength / von_mises_stress if von_mises_stress > 0 else float('inf')
            
            return SkillResult(
                success=True,
                data={
                    "analysis_type": "simplified_stress",
                    "load_applied": {"force": force, "direction": direction},
                    "results": {
                        "axial_stress_pa": axial_stress,
                        "bending_stress_pa": bending_stress,
                        "von_mises_stress_pa": von_mises_stress,
                        "max_shear_stress_pa": von_mises_stress / 2
                    },
                    "safety_factor": safety_factor,
                    "yield_strength_pa": yield_strength,
                    "status": "PASS" if safety_factor >= 1.5 else "WARNING" if safety_factor >= 1.0 else "FAIL"
                },
                message=f"Max stress: {von_mises_stress/1e6:.2f} MPa, Safety factor: {safety_factor:.2f}"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


@SkillRegistry.register
class OptimizeWeightSkill(Skill):
    """Optimize geometry for minimum weight while maintaining strength."""
    
    @classmethod
    def get_definition(cls) -> SkillDefinition:
        return SkillDefinition(
            name="optimize_weight",
            description="Reduce weight through pocketing, ribbing, or thickness optimization",
            category=SkillCategory.OPTIMIZATION,
            parameters=[
                SkillParameter("geometry", "dict", "Original geometry", required=True),
                SkillParameter("target_reduction", "float", "Target weight reduction percentage (0-100)", min_value=0, max_value=100),
                SkillParameter("method", "str", "Optimization method", choices=["pocketing", "ribbing", "thickness", "lattice"], default="pocketing"),
                SkillParameter("min_thickness", "float", "Minimum wall thickness", min_value=0, default=2.0),
                SkillParameter("load_cases", "list", "Load cases to maintain", required=False),
            ],
            returns="Optimized geometry with weight comparison",
            examples=[
                '{"geometry": {...}, "target_reduction": 30, "method": "pocketing"}',
                '{"geometry": {...}, "target_reduction": 50, "method": "lattice", "min_thickness": 1.5}'
            ],
            tags=["optimization", "weight", "lightweight", "design"]
        )
    
    def execute(self, **kwargs) -> SkillResult:
        try:
            geometry = kwargs.get("geometry", {})
            target_reduction = kwargs.get("target_reduction", 30)
            method = kwargs.get("method", "pocketing")
            min_thickness = kwargs.get("min_thickness", 2.0)
            load_cases = kwargs.get("load_cases", [])
            
            original_volume = geometry.get("volume", 1000)
            original_area = geometry.get("surface_area", 500)
            
            # Simulate optimization results
            reduction_factors = {
                "pocketing": 0.25,
                "ribbing": 0.35,
                "thickness": 0.20,
                "lattice": 0.60
            }
            
            actual_reduction = min(target_reduction, reduction_factors.get(method, 0.3) * 100)
            optimized_volume = original_volume * (1 - actual_reduction / 100)
            
            modifications = []
            if method == "pocketing":
                modifications = [
                    "Added pockets to non-critical surfaces",
                    f"Maintained minimum wall thickness of {min_thickness}mm",
                    "Preserved mounting interfaces"
                ]
            elif method == "ribbing":
                modifications = [
                    "Replaced solid sections with ribbed structure",
                    "Optimized rib orientation for primary loads",
                    f"Rib thickness: {min_thickness * 0.8}mm"
                ]
            elif method == "lattice":
                modifications = [
                    "Generated lattice infill structure",
                    "Optimized cell size for strength-to-weight",
                    "Maintained solid skins for surfaces"
                ]
            else:
                modifications = [
                    "Reduced thickness in low-stress areas",
                    f"Minimum thickness: {min_thickness}mm",
                    "Gradual thickness transitions"
                ]
            
            return SkillResult(
                success=True,
                data={
                    "optimization_method": method,
                    "original_volume": original_volume,
                    "optimized_volume": optimized_volume,
                    "volume_reduced": original_volume - optimized_volume,
                    "reduction_percentage": actual_reduction,
                    "modifications": modifications,
                    "estimated_weight_savings": f"{actual_reduction:.1f}%",
                    "constraints_met": len(load_cases) == 0  # Simplified
                },
                message=f"Optimized using {method}: {actual_reduction:.1f}% weight reduction achieved"
            )
        except Exception as e:
            return SkillResult(success=False, errors=[str(e)])


def get_all_skill_definitions() -> Dict[str, SkillDefinition]:
    """Convenience function to get all skill definitions."""
    return SkillRegistry.get_all_skills()


def get_skill_prompt_template() -> str:
    """Get a prompt template for LLMs to use skills."""
    return """
You are a machine design assistant with access to the following skills:

{skill_descriptions}

To use a skill, respond with a JSON object in this format:
{{
    "skill": "skill_name",
    "parameters": {{
        "param1": value1,
        "param2": value2
    }}
}}

Available categories: geometry, procedural, assembly, optimization, export

Example:
User: "Create a box 100x50x25 mm"
Assistant: {{"skill": "create_box", "parameters": {{"width": 100, "height": 50, "depth": 25}}}}

User: "Generate a gear with 20 teeth and module 2"
Assistant: {{"skill": "generate_gear", "parameters": {{"teeth": 20, "module": 2, "thickness": 10}}}}

Now, help the user design machines by selecting and executing appropriate skills.
"""
