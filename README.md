# AutoMated Machine Builder

A machine builder that can use LLMs and agentic workflows to design complete machines and manufacturing lines. This system is capable of automatically designing machines with materials, manufacturing processes, and production lines - for example, completely automated drone manufacturing at mass production scale.

## Features

- **Material Selection**: Comprehensive material database with properties for mechanical, thermal, and electrical characteristics
- **Component Design**: Define components with geometry, materials, and manufacturing methods
- **Assembly Management**: Hierarchical assembly structure with connection definitions
- **Manufacturing Planning**: Process selection and production line configuration
- **Production Simulation**: Simulate manufacturing throughput and identify bottlenecks
- **Design Validation**: Automated validation of designs against requirements
- **LLM Integration Ready**: Architecture supports integration with LLM clients for AI-assisted design

## Installation

No external dependencies required for core functionality. For testing:

```bash
pip install pytest
```

## Project Structure

```
AutoMatedMachineBuilder/
├── src/
│   ├── __init__.py          # Package initialization
│   ├── materials.py         # Material definitions and properties
│   ├── components.py        # Component and Assembly classes
│   ├── manufacturing.py     # Manufacturing processes and production lines
│   └── builder.py           # Main MachineBuilder class
├── tests/
│   └── test_builder.py      # Comprehensive test suite
├── examples/
│   └── drone_design_example.py  # Example usage
└── README.md                # This file
```

## Quick Start

### Basic Drone Design

```python
from builder import create_drone_design

# Create a complete drone design
builder = create_drone_design("My Quadcopter")

# Get design summary
summary = builder.get_design_summary()
print(f"Total mass: {summary['total_mass_kg']} kg")
print(f"Total cost: ${summary['total_cost_usd']}")
print(f"Components: {summary['component_count']}")

# Validate the design
validation = builder.validate_design()
print(f"Valid: {validation.data['is_valid']}")

# Simulate production
sim = builder.simulate_production(100)
print(f"Production time: {sim.data['simulation']['total_time_hours']:.1f} hours")
print(f"Bottleneck: {sim.data['simulation']['bottleneck']}")
```

### Custom Machine Design

```python
from builder import MachineBuilder

# Create a new builder
builder = MachineBuilder("Custom CNC Machine")

# Define application and requirements
builder.define_application('cnc_machine', {
    'additional_requirements': [
        {'category': 'performance', 'description': 'Accuracy ±0.01mm', 'priority': 5},
        {'category': 'constraint', 'description': 'Budget under $50,000', 'priority': 4},
    ]
})

# Generate concept
result = builder.generate_concept()

# Select optimal materials
builder.select_materials({'minimize_cost': True, 'application': 'automotive'})

# Plan manufacturing
builder.plan_manufacturing()

# Export design
json_output = builder.export_design()
```

## API Overview

### Materials (`materials.py`)

- `Material`: Class for defining materials with physical properties
- `MaterialType`: Enum for material categories (metal, polymer, composite, etc.)
- `COMMON_MATERIALS`: Predefined materials including aluminum, steel, carbon fiber, titanium, ABS

### Components (`components.py`)

- `Component`: Individual part with geometry, material, and manufacturing method
- `Assembly`: Collection of components with connections
- `Connection`: Defines how components are joined
- `Geometry`: Component dimensions and volume calculations
- Helper functions: `create_drone_motor()`, `create_drone_propeller()`, `create_flight_controller()`

### Manufacturing (`manufacturing.py`)

- `ManufacturingProcess`: Process definition with time and cost estimates
- `Workstation`: Production station with machines and operators
- `ProductionLine`: Complete production line with bottleneck analysis
- `COMMON_PROCESSES`: Predefined processes (CNC, 3D printing, injection molding, etc.)

### Builder (`builder.py`)

- `MachineBuilder`: Main class orchestrating the design process
- `MachineDesign`: Represents the complete design
- `DesignPhase`: Design workflow stages (requirements → conceptual → detailed → manufacturing → validation)
- `create_drone_design()`: Convenience function for complete drone design

## Workflow

1. **Requirements**: Define application type and requirements
2. **Conceptual Design**: Generate initial assembly structure
3. **Material Selection**: Optimize material choices based on criteria
4. **Manufacturing Planning**: Define processes and production line
5. **Simulation**: Test production scenarios
6. **Validation**: Verify design meets requirements

## Testing

Run the test suite:

```bash
cd /workspace
python -m pytest tests/test_builder.py -v
```

All 43 tests should pass.

## Example Output

```
Design Summary:
  name: Quadcopter Drone
  total_mass_kg: 0.745
  total_cost_usd: 357.0
  component_count: 15
  
Production Simulation (100 units):
  Total time: 274.66 hours (11.4 days)
  Throughput: 0.36 units/hour
  Bottleneck: Frame Fabrication
  
Bill of Materials:
  abs_plastic: 1 components
  aluminum_6061: 2 components
  carbon_fiber: 8 components
  steel_1045: 4 components
```

## Extending the System

### Adding New Materials

```python
from materials import Material, MaterialType

my_material = Material(
    name="My Alloy",
    material_type=MaterialType.METAL,
    density=2800,
    youngs_modulus=75,
    tensile_strength=350,
    yield_strength=280,
    thermal_conductivity=140,
    electrical_conductivity=2.5e7,
    cost_per_kg=4.0
)
```

### Adding Custom Components

```python
from components import Component, ComponentType, Geometry, ManufacturingMethod

my_component = Component(
    name="Custom Bracket",
    component_type=ComponentType.STRUCTURAL,
    material="aluminum_6061",
    geometry=Geometry(dimensions=(0.1, 0.05, 0.02)),
    mass=0.05,
    cost=15.0,
    manufacturing_method=ManufacturingMethod.CNC_MACHINING,
    tolerances=0.05
)
```

### LLM Integration

The `MachineBuilder` supports optional LLM client integration:

```python
builder = MachineBuilder("AI-Assisted Design")
builder.set_llm_client(my_llm_client)  # Your LLM client
# Future: LLM will be used for design decisions and optimization
```

## License

MIT License
