"""
Tests for the Skills System.
"""

import pytest
from src.skills import (
    SkillRegistry, 
    SkillCategory, 
    get_all_skill_definitions,
    CreateBoxSkill,
    CreateCylinderSkill,
    CreateSphereSkill,
    ExtrudeProfileSkill,
    GenerateLatticeSkill,
    GenerateGearSkill,
    GenerateSpringSkill,
    CreateJointSkill,
    CreatePatternSkill,
    TopologyOptimizeSkill,
    GenerativeDesignSkill,
    ExportSTLSkill,
    ExportJSONSkill,
    SkillResult
)


class TestSkillRegistry:
    """Test skill registration and discovery."""
    
    def test_get_all_skills(self):
        """Test retrieving all registered skills."""
        skills = get_all_skill_definitions()
        assert len(skills) > 0
        assert "create_box" in skills
        assert "generate_gear" in skills
    
    def test_get_skills_by_category(self):
        """Test filtering skills by category."""
        geometry_skills = SkillRegistry.get_skills_by_category(SkillCategory.GEOMETRY)
        assert len(geometry_skills) > 0
        assert "create_box" in geometry_skills
        assert "create_cylinder" in geometry_skills
        
        procedural_skills = SkillRegistry.get_skills_by_category(SkillCategory.PROCEDURAL)
        assert "generate_gear" in procedural_skills
        assert "generate_lattice" in procedural_skills
    
    def test_search_skills(self):
        """Test searching skills."""
        results = SkillRegistry.search_skills("box")
        assert len(results) > 0
        assert any(r["name"] == "create_box" for r in results)
        
        # Search should find skills by description too
        results = SkillRegistry.search_skills("gear")
        assert any(r["name"] == "generate_gear" for r in results)


class TestGeometrySkills:
    """Test geometry creation skills."""
    
    def test_create_box(self):
        """Test box creation."""
        skill = CreateBoxSkill()
        result = skill.execute(width=10, height=5, depth=3)
        
        assert result.success
        assert result.data["type"] == "box"
        assert result.data["volume"] == 150
        assert len(result.data["vertices"]) == 8
        assert len(result.data["faces"]) == 6
    
    def test_create_box_with_center(self):
        """Test box creation with custom center."""
        skill = CreateBoxSkill()
        result = skill.execute(
            width=10, height=10, depth=10,
            center={"x": 5, "y": 5, "z": 5}
        )
        
        assert result.success
        # Center vertex should be at (0, 0, 0) relative to center
        first_vertex = result.data["vertices"][0]
        assert first_vertex["x"] == 0
        assert first_vertex["y"] == 0
        assert first_vertex["z"] == 0
    
    def test_create_cylinder(self):
        """Test cylinder creation."""
        skill = CreateCylinderSkill()
        result = skill.execute(radius=5, height=20, segments=16)
        
        assert result.success
        assert result.data["type"] == "cylinder"
        assert abs(result.data["volume"] - 1570.8) < 1  # pi * 5^2 * 20
    
    def test_create_sphere(self):
        """Test sphere creation."""
        skill = CreateSphereSkill()
        result = skill.execute(radius=10, segments=16)
        
        assert result.success
        assert result.data["type"] == "sphere"
        # Volume should be close to 4/3 * pi * r^3
        expected_volume = (4/3) * 3.14159 * 1000
        assert abs(result.data["volume"] - expected_volume) < 100
    
    def test_extrude_profile(self):
        """Test profile extrusion."""
        skill = ExtrudeProfileSkill()
        profile = [
            {"x": 0, "y": 0},
            {"x": 10, "y": 0},
            {"x": 10, "y": 5},
            {"x": 0, "y": 5}
        ]
        result = skill.execute(profile=profile, distance=20, axis="z")
        
        assert result.success
        assert result.data["type"] == "extrusion"
        assert result.data["volume"] == 1000  # 10 * 5 * 20


class TestProceduralSkills:
    """Test procedural generation skills."""
    
    def test_generate_lattice_grid(self):
        """Test grid lattice generation."""
        skill = GenerateLatticeSkill()
        result = skill.execute(
            bounds={"min": {"x": 0, "y": 0, "z": 0}, "max": {"x": 30, "y": 30, "z": 30}},
            cell_size=10,
            pattern="grid"
        )
        
        assert result.success
        assert result.data["pattern"] == "grid"
        assert result.data["cell_count"] == 27  # 3x3x3
    
    def test_generate_gear(self):
        """Test gear generation."""
        skill = GenerateGearSkill()
        result = skill.execute(module=2, teeth=20, thickness=10)
        
        assert result.success
        assert result.data["type"] == "gear"
        params = result.data["parameters"]
        assert params["teeth"] == 20
        assert params["pitch_diameter"] == 40  # module * teeth
        assert params["module"] == 2
    
    def test_generate_gear_with_bore(self):
        """Test gear generation with bore."""
        skill = GenerateGearSkill()
        result = skill.execute(module=2, teeth=20, thickness=10, bore_diameter=8)
        
        assert result.success
        assert result.data["parameters"]["bore_diameter"] == 8
    
    def test_generate_spring(self):
        """Test spring generation."""
        skill = GenerateSpringSkill()
        result = skill.execute(
            mean_diameter=20,
            wire_diameter=2,
            free_length=50,
            coils=10
        )
        
        assert result.success
        assert result.data["type"] == "spring"
        params = result.data["parameters"]
        assert params["coils"] == 10
        assert params["mean_diameter"] == 20


class TestAssemblySkills:
    """Test assembly-related skills."""
    
    def test_create_joint(self):
        """Test joint creation."""
        skill = CreateJointSkill()
        result = skill.execute(
            component_a="base",
            component_b="arm",
            joint_type="revolute",
            axis={"x": 0, "y": 1, "z": 0}
        )
        
        assert result.success
        assert result.data["joint_type"] == "revolute"
        assert result.data["component_a"] == "base"
        assert result.data["component_b"] == "arm"
        assert result.data["dof"] == 1  # Revolute has 1 DOF
    
    def test_create_pattern_linear(self):
        """Test linear pattern creation."""
        skill = CreatePatternSkill()
        result = skill.execute(
            component="bolt",
            pattern_type="linear",
            count=5,
            spacing=10,
            direction={"x": 1, "y": 0, "z": 0}
        )
        
        assert result.success
        assert result.data["count"] == 5
        assert len(result.data["instances"]) == 5
    
    def test_create_pattern_circular(self):
        """Test circular pattern creation."""
        skill = CreatePatternSkill()
        result = skill.execute(
            component="hole",
            pattern_type="circular",
            count=4,
            spacing=50,
            center={"x": 0, "y": 0, "z": 0},
            angle=360
        )
        
        assert result.success
        assert result.data["count"] == 4


class TestOptimizationSkills:
    """Test optimization skills."""
    
    def test_topology_optimize(self):
        """Test topology optimization suggestions."""
        skill = TopologyOptimizeSkill()
        result = skill.execute(
            component="bracket",
            load_cases=[
                {"force": 1000, "direction": {"x": 0, "y": -1, "z": 0}, "location": {"x": 50, "y": 0, "z": 0}}
            ],
            target_reduction=40
        )
        
        assert result.success
        assert result.data["component"] == "bracket"
        assert result.data["target_mass_reduction"] == "40%"
        assert len(result.data["recommendations"]) > 0
    
    def test_generative_design(self):
        """Test generative design variant generation."""
        skill = GenerativeDesignSkill()
        result = skill.execute(
            requirements={"max_load": 500, "envelope": {"x": 100, "y": 50, "z": 30}},
            num_variants=5,
            optimization_goals=["weight", "cost"]
        )
        
        assert result.success
        assert len(result.data["variants"]) == 5
        assert "pareto_optimal" in result.data


class TestExportSkills:
    """Test export skills."""
    
    def test_export_stl(self):
        """Test STL export preparation."""
        skill = ExportSTLSkill()
        
        # Create simple triangle geometry
        geometry = {
            "vertices": [
                {"x": 0, "y": 0, "z": 0},
                {"x": 10, "y": 0, "z": 0},
                {"x": 5, "y": 10, "z": 0}
            ],
            "faces": [[0, 1, 2]]
        }
        
        result = skill.execute(geometry=geometry, filename="test.stl")
        
        assert result.success
        assert "test.stl" in result.data["filename"]
        assert result.data["triangle_count"] == 1
    
    def test_export_json(self):
        """Test JSON export preparation."""
        skill = ExportJSONSkill()
        
        design_data = {
            "name": "Test Design",
            "components": ["part1", "part2"],
            "metadata": {"version": "1.0"}
        }
        
        result = skill.execute(design_data=design_data, filename="test.json")
        
        assert result.success
        assert "test.json" in result.data["filename"]
        assert result.data["format"] == "JSON"


class TestSkillValidation:
    """Test parameter validation."""
    
    def test_validate_required_params(self):
        """Test that required parameters are validated."""
        skill = CreateBoxSkill()
        errors = skill.validate_params()  # No params
        
        assert len(errors) > 0
        assert any("width" in e for e in errors)
    
    def test_validate_range(self):
        """Test range validation."""
        skill = CreateBoxSkill()
        errors = skill.validate_params(width=-5, height=10, depth=10)
        
        assert len(errors) > 0
        assert any(">=" in e for e in errors)
    
    def test_validate_choices(self):
        """Test choice validation."""
        skill = CreateJointSkill()
        errors = skill.validate_params(
            component_a="a",
            component_b="b",
            joint_type="invalid_type"
        )
        
        assert len(errors) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
