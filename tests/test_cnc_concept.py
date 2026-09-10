"""Tests for CNC machine concept generation."""

import sys
import os
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
sys.path.insert(0, src_path)

from builder import MachineBuilder


def test_cnc_concept_generation():
    """Test that CNC machine concept is generated correctly."""
    builder = MachineBuilder("Test CNC Machine")
    
    # Define application
    result = builder.define_application('cnc_machine')
    assert result.success
    
    # Generate concept
    concept_result = builder.generate_concept()
    assert concept_result.success
    assert concept_result.data['type'] == 'cnc_milling_machine'
    
    # Verify assemblies
    assert len(builder.design.assemblies) == 4
    assembly_names = [a.name for a in builder.design.assemblies]
    assert 'Structural Frame' in assembly_names
    assert 'Motion System' in assembly_names
    assert 'Spindle System' in assembly_names
    assert 'Control System' in assembly_names
    
    # Verify component count
    total_components = builder.design.component_count
    assert total_components >= 10  # At least 10 components in CNC design
    
    # Verify mass and cost are reasonable
    assert builder.design.total_mass > 200  # CNC machines are heavy
    assert builder.design.total_cost > 3000  # CNC machines are expensive
    
    print(f"CNC concept test passed: {total_components} components, {builder.design.total_mass}kg, ${builder.design.total_cost}")


def test_cnc_material_selection():
    """Test material selection for CNC machine."""
    builder = MachineBuilder("Test CNC Machine")
    builder.define_application('cnc_machine')
    builder.generate_concept()
    
    # Select materials optimized for industrial use
    result = builder.select_materials({'application': 'industrial'})
    assert result.success
    
    # Verify materials were assigned
    all_components = builder.design.get_all_components()
    for comp in all_components:
        assert comp.material is not None
        assert len(comp.material) > 0
    
    print(f"Material selection test passed: {len(all_components)} components have materials")


def test_cnc_manufacturing_plan():
    """Test manufacturing planning for CNC machine."""
    builder = MachineBuilder("Test CNC Machine")
    builder.define_application('cnc_machine')
    builder.generate_concept()
    builder.select_materials()
    
    # Plan manufacturing
    result = builder.plan_manufacturing()
    assert result.success
    assert builder.production_line is not None
    
    # Verify production line has workstations
    assert len(builder.production_line.workstations) > 0
    
    print(f"Manufacturing plan test passed: {len(builder.production_line.workstations)} workstations")


if __name__ == "__main__":
    test_cnc_concept_generation()
    test_cnc_material_selection()
    test_cnc_manufacturing_plan()
    print("\nAll CNC concept tests passed!")
