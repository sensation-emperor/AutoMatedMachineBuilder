"""
Tests for the AutoMated Machine Builder package.
"""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from materials import Material, MaterialType, COMMON_MATERIALS
from components import (
    Component, Assembly, Connection, Geometry, 
    ComponentType, ManufacturingMethod,
    create_drone_motor, create_drone_propeller,
    create_flight_controller, create_battery_mount
)
from manufacturing import (
    ManufacturingProcess, ProductionLine, Workstation, ProcessType, AutomationLevel,
    COMMON_PROCESSES, create_drone_production_line
)
from builder import (
    MachineBuilder, MachineDesign, DesignRequirement, DesignPhase, DesignStatus,
    create_drone_design
)


class TestMaterial:
    """Tests for Material class."""
    
    def test_material_creation(self):
        """Test creating a material."""
        mat = Material(
            name="Test Material",
            material_type=MaterialType.METAL,
            density=2700,
            youngs_modulus=70,
            tensile_strength=300,
            yield_strength=250,
            thermal_conductivity=150,
            electrical_conductivity=2e7,
            cost_per_kg=5.0
        )
        assert mat.name == "Test Material"
        assert mat.density == 2700
    
    def test_material_validation(self):
        """Test material validation."""
        with pytest.raises(ValueError):
            Material(
                name="Invalid",
                material_type=MaterialType.METAL,
                density=-100,  # Invalid
                youngs_modulus=70,
                tensile_strength=300,
                yield_strength=250,
                thermal_conductivity=150,
                electrical_conductivity=2e7,
                cost_per_kg=5.0
            )
    
    def test_specific_strength(self):
        """Test specific strength calculation."""
        mat = COMMON_MATERIALS['aluminum_6061']
        specific_strength = mat.get_specific_strength()
        assert specific_strength > 0
    
    def test_cost_efficiency(self):
        """Test cost efficiency calculation."""
        mat = COMMON_MATERIALS['steel_1045']
        efficiency = mat.get_cost_efficiency()
        assert efficiency > 0
    
    def test_suitability_aerospace(self):
        """Test aerospace suitability check."""
        aluminum = COMMON_MATERIALS['aluminum_6061']
        steel = COMMON_MATERIALS['steel_1045']
        
        assert aluminum.is_suitable_for_application('aerospace') == True
        assert steel.is_suitable_for_application('aerospace') == False  # Too dense
    
    def test_common_materials_exist(self):
        """Test that common materials are defined."""
        assert 'aluminum_6061' in COMMON_MATERIALS
        assert 'steel_1045' in COMMON_MATERIALS
        assert 'carbon_fiber' in COMMON_MATERIALS


class TestGeometry:
    """Tests for Geometry class."""
    
    def test_geometry_creation(self):
        """Test creating geometry."""
        geom = Geometry(dimensions=(0.1, 0.2, 0.3))
        assert geom.dimensions == (0.1, 0.2, 0.3)
        assert abs(geom.volume - 0.006) < 0.0001  # 0.1 * 0.2 * 0.3
    
    def test_surface_area_calculation(self):
        """Test surface area calculation."""
        geom = Geometry(dimensions=(1.0, 1.0, 1.0))
        assert geom.surface_area == 6.0  # Cube with side 1
    
    def test_custom_volume(self):
        """Test custom volume specification."""
        geom = Geometry(dimensions=(0.1, 0.2, 0.3), volume=0.01)
        assert geom.volume == 0.01


class TestComponent:
    """Tests for Component class."""
    
    def test_component_creation(self):
        """Test creating a component."""
        comp = Component(
            name="Test Part",
            component_type=ComponentType.STRUCTURAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.1, 0.1, 0.05)),
            mass=0.5,
            cost=25.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING
        )
        assert comp.name == "Test Part"
        assert comp.mass == 0.5
    
    def test_component_validation(self):
        """Test component validation."""
        with pytest.raises(ValueError):
            Component(
                name="Invalid",
                component_type=ComponentType.STRUCTURAL,
                material="aluminum_6061",
                geometry=Geometry(dimensions=(0.1, 0.1, 0.05)),
                mass=-1.0,  # Invalid
                cost=25.0,
                manufacturing_method=ManufacturingMethod.CNC_MACHINING
            )
    
    def test_density_calculation(self):
        """Test density calculation."""
        comp = Component(
            name="Test",
            component_type=ComponentType.STRUCTURAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.1, 0.1, 0.1)),
            mass=0.27,
            cost=10.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING
        )
        density = comp.get_density()
        assert abs(density - 270) < 1  # mass/volume = 0.27/0.001 = 270 kg/m³
    
    def test_manufacturing_time_estimate(self):
        """Test manufacturing time estimation."""
        comp = Component(
            name="Test",
            component_type=ComponentType.STRUCTURAL,
            material="aluminum_6061",
            geometry=Geometry(dimensions=(0.1, 0.1, 0.1)),
            mass=1.0,
            cost=50.0,
            manufacturing_method=ManufacturingMethod.CNC_MACHINING
        )
        time = comp.estimate_manufacturing_time()
        assert time == 2.0  # 2.0 hours per kg * 1 kg


class TestAssembly:
    """Tests for Assembly class."""
    
    def test_assembly_creation(self):
        """Test creating an assembly."""
        assembly = Assembly(name="Test Assembly")
        assert assembly.name == "Test Assembly"
        assert assembly.total_mass == 0
        assert assembly.total_cost == 0
    
    def test_add_component(self):
        """Test adding components to assembly."""
        assembly = Assembly(name="Test")
        motor = create_drone_motor()
        assembly.add_component(motor)
        
        assert assembly.component_count == 1
        assert assembly.total_mass == motor.mass
        assert assembly.total_cost == motor.cost
    
    def test_nested_assemblies(self):
        """Test nested assemblies."""
        main = Assembly(name="Main")
        sub = Assembly(name="Sub")
        
        motor = create_drone_motor()
        sub.add_component(motor)
        main.add_subassembly(sub)
        
        assert main.component_count == 1
        assert main.total_mass == motor.mass
    
    def test_connections(self):
        """Test component connections."""
        assembly = Assembly(name="Test")
        motor = create_drone_motor()
        propeller = create_drone_propeller()
        
        assembly.add_component(motor)
        assembly.add_component(propeller)
        
        connection = Connection(
            component_a_id=motor.id,
            component_b_id=propeller.id,
            connection_type="shaft_mount"
        )
        assembly.add_connection(connection)
        
        errors = assembly.validate_connections()
        assert len(errors) == 0
    
    def test_invalid_connection(self):
        """Test invalid connection detection."""
        assembly = Assembly(name="Test")
        motor = create_drone_motor()
        assembly.add_component(motor)
        
        connection = Connection(
            component_a_id=motor.id,
            component_b_id="nonexistent_id",
            connection_type="shaft_mount"
        )
        assembly.add_connection(connection)
        
        errors = assembly.validate_connections()
        assert len(errors) == 1
    
    def test_bill_of_materials(self):
        """Test BOM generation."""
        assembly = Assembly(name="Test")
        assembly.add_component(create_drone_motor())
        assembly.add_component(create_drone_motor())
        assembly.add_component(create_drone_propeller())
        
        bom = assembly.get_bill_of_materials()
        assert 'steel_1045' in bom
        assert 'carbon_fiber' in bom


class TestManufacturingProcess:
    """Tests for ManufacturingProcess class."""
    
    def test_process_creation(self):
        """Test creating a manufacturing process."""
        process = ManufacturingProcess(
            name="Test Process",
            process_type=ProcessType.MACHINING,
            duration=2.0,
            cost_per_hour=50.0
        )
        assert process.name == "Test Process"
        assert process.duration == 2.0
    
    def test_cost_estimation(self):
        """Test cost estimation."""
        process = COMMON_PROCESSES['cnc_milling']
        cost = process.estimate_cost(10)
        
        # Setup cost + running cost
        expected_setup = process.setup_time * process.cost_per_hour
        expected_running = process.duration * process.cost_per_hour * 10
        expected = expected_setup + expected_running
        
        assert cost == expected
    
    def test_time_estimation(self):
        """Test time estimation."""
        process = COMMON_PROCESSES['cnc_milling']
        time = process.estimate_time(10, batch_size=5)
        
        # 2 batches * setup_time + 10 * duration
        expected = 2 * process.setup_time + 10 * process.duration
        
        assert time == expected


class TestWorkstation:
    """Tests for Workstation class."""
    
    def test_workstation_creation(self):
        """Test creating a workstation."""
        ws = Workstation(
            name="Test Station",
            cycle_time=1.0,
            uptime=95.0
        )
        assert ws.name == "Test Station"
        assert ws.get_throughput_per_hour() > 0
    
    def test_effective_cycle_time(self):
        """Test effective cycle time calculation."""
        ws = Workstation(
            name="Test",
            cycle_time=1.0,
            uptime=80.0
        )
        effective = ws.get_effective_cycle_time()
        assert effective == 1.25  # 1.0 / 0.8


class TestProductionLine:
    """Tests for ProductionLine class."""
    
    def test_production_line_creation(self):
        """Test creating a production line."""
        line = ProductionLine(name="Test Line")
        assert line.name == "Test Line"
        assert line.get_line_capacity() == 0  # No workstations
    
    def test_add_workstation(self):
        """Test adding workstations."""
        line = ProductionLine(name="Test")
        ws = Workstation(name="Station 1", cycle_time=1.0)
        line.add_workstation(ws)
        
        assert len(line.workstations) == 1
        assert line.get_line_capacity() > 0
    
    def test_bottleneck_detection(self):
        """Test bottleneck detection."""
        line = ProductionLine(name="Test")
        line.add_workstation(Workstation(name="Fast", cycle_time=0.5))
        line.add_workstation(Workstation(name="Slow", cycle_time=2.0))
        line.add_workstation(Workstation(name="Medium", cycle_time=1.0))
        
        bottleneck = line.get_bottleneck()
        assert bottleneck.name == "Slow"
    
    def test_simulation(self):
        """Test production simulation."""
        line = create_drone_production_line()
        result = line.simulate_production(100)
        
        assert 'quantity' in result
        assert result['quantity'] == 100
        assert 'total_time_hours' in result
        assert 'bottleneck' in result
    
    def test_line_balancing_recommendations(self):
        """Test line balancing recommendations."""
        line = create_drone_production_line()
        recommendations = line.optimize_line_balancing()
        
        assert isinstance(recommendations, list)
        # Should have at least bottleneck recommendation
        assert len(recommendations) >= 1


class TestMachineBuilder:
    """Tests for MachineBuilder class."""
    
    def test_builder_creation(self):
        """Test creating a machine builder."""
        builder = MachineBuilder(name="Test Machine")
        assert builder.design.name == "Test Machine"
        assert builder.design.current_phase == DesignPhase.REQUIREMENTS
    
    def test_define_application(self):
        """Test defining application."""
        builder = MachineBuilder()
        result = builder.define_application('drone_manufacturing')
        
        assert result.success == True
        assert builder.design.metadata['application_type'] == 'drone_manufacturing'
        assert len(builder.design.requirements) > 0
    
    def test_generate_concept(self):
        """Test concept generation."""
        builder = MachineBuilder()
        builder.define_application('drone_manufacturing')
        result = builder.generate_concept()
        
        assert result.success == True
        assert len(builder.design.assemblies) > 0
    
    def test_generate_concept_without_requirements(self):
        """Test concept generation without requirements."""
        builder = MachineBuilder()
        result = builder.generate_concept()
        
        assert result.success == False
    
    def test_select_materials(self):
        """Test material selection."""
        builder = MachineBuilder()
        builder.define_application('drone_manufacturing')
        builder.generate_concept()
        
        result = builder.select_materials({'minimize_weight': True})
        assert result.success == True
    
    def test_plan_manufacturing(self):
        """Test manufacturing planning."""
        builder = MachineBuilder()
        builder.define_application('drone_manufacturing')
        builder.generate_concept()
        
        result = builder.plan_manufacturing()
        assert result.success == True
        assert builder.production_line is not None
    
    def test_simulate_production(self):
        """Test production simulation."""
        builder = MachineBuilder()
        builder.define_application('drone_manufacturing')
        builder.generate_concept()
        builder.plan_manufacturing()
        
        result = builder.simulate_production(50)
        assert result.success == True
        assert 'simulation' in result.data
    
    def test_validate_design(self):
        """Test design validation."""
        builder = MachineBuilder()
        builder.define_application('drone_manufacturing')
        builder.generate_concept()
        
        result = builder.validate_design()
        # May have warnings but should complete
        assert 'is_valid' in result.data
    
    def test_design_summary(self):
        """Test design summary."""
        builder = create_drone_design()
        summary = builder.get_design_summary()
        
        assert 'name' in summary
        assert 'component_count' in summary
        assert summary['component_count'] > 0
    
    def test_export_design(self):
        """Test design export."""
        builder = create_drone_design()
        json_output = builder.export_design(format='json')
        
        assert isinstance(json_output, str)
        assert 'name' in json_output
    
    def test_reset(self):
        """Test builder reset."""
        builder = create_drone_design()
        builder.reset("New Design")
        
        assert builder.design.name == "New Design"
        assert len(builder.design.assemblies) == 0


class TestDroneDesign:
    """Tests for drone-specific design functions."""
    
    def test_create_drone_design(self):
        """Test complete drone design creation."""
        builder = create_drone_design("Test Drone")
        
        assert builder.design.name == "Test Drone"
        assert len(builder.design.requirements) > 0
        assert len(builder.design.assemblies) > 0
    
    def test_drone_components(self):
        """Test drone component creation."""
        motor = create_drone_motor()
        assert motor.component_type == ComponentType.ACTUATOR
        
        propeller = create_drone_propeller()
        assert propeller.material == "carbon_fiber"
        
        fc = create_flight_controller()
        assert fc.component_type == ComponentType.CONTROLLER
    
    def test_drone_production_line(self):
        """Test drone production line creation."""
        line = create_drone_production_line("Test Line")
        
        assert line.name == "Test Line"
        assert len(line.workstations) == 5  # Frame, Electronics, Motor, Final, QC
        
        # Simulate production
        result = line.simulate_production(10)
        assert result['quantity'] == 10


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
