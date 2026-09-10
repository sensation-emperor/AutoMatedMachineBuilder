"""
Example: Procedural Machine Design using Skills and LLM Agents

This example demonstrates how to use the skills system to design machines
procedurally with LLM assistance.
"""

from src.skills import (
    SkillRegistry, 
    get_all_skill_definitions,
    CreateBoxSkill,
    GenerateGearSkill,
    GenerateLatticeSkill,
    CreatePatternSkill,
    CreateJointSkill,
    ExportSTLSkill,
    ExportJSONSkill
)
from src.skills.llm_client import create_client
from src.skills.agent import DesignAgent, ProceduralDesignWorkflow


def demo_basic_skills():
    """Demonstrate basic skill execution without LLM."""
    print("=" * 60)
    print("DEMO: Basic Skills Execution")
    print("=" * 60)
    
    # List all available skills
    skills = get_all_skill_definitions()
    print(f"\nAvailable skills ({len(skills)} total):")
    for name, defn in list(skills.items())[:5]:
        print(f"  - {name}: {defn.description}")
    print(f"  ... and {len(skills) - 5} more")
    
    # Execute some skills directly
    print("\n--- Executing Skills ---")
    
    # Create a box
    box = CreateBoxSkill()
    result = box.execute(width=100, height=50, depth=25)
    print(f"\n✓ Created box: {result.message}")
    print(f"  Volume: {result.data['volume']} cubic units")
    
    # Create gears
    gear = GenerateGearSkill()
    result = gear.execute(module=2, teeth=24, thickness=10)
    print(f"\n✓ Created gear: {result.message}")
    print(f"  Pitch diameter: {result.data['parameters']['pitch_diameter']} mm")
    
    # Create lattice infill
    lattice = GenerateLatticeSkill()
    result = lattice.execute(
        bounds={"min": {"x": 0, "y": 0, "z": 0}, "max": {"x": 100, "y": 100, "z": 50}},
        cell_size=10,
        pattern="grid"
    )
    print(f"\n✓ Created lattice: {result.message}")
    print(f"  Cells: {result.data['cell_count']}, Strands: {result.data['strand_count']}")
    
    # Create bolt pattern
    pattern = CreatePatternSkill()
    result = pattern.execute(
        component="mounting_hole",
        pattern_type="circular",
        count=4,
        spacing=75,
        center={"x": 0, "y": 0, "z": 0}
    )
    print(f"\n✓ Created pattern: {result.message}")
    print(f"  Instances: {result.data['count']}")


def demo_agent_workflow():
    """Demonstrate agent-based workflow (works offline with mock responses)."""
    print("\n" + "=" * 60)
    print("DEMO: Agent-Based Design Workflow")
    print("=" * 60)
    
    # Create a design agent (will work even without LLM server running)
    try:
        client = create_client("ollama", model="llama2")
        agent = DesignAgent(llm_client=client)
        print("\n✓ Design agent initialized with Ollama")
    except Exception as e:
        print(f"\n⚠ LLM not available, using agent in offline mode")
        agent = DesignAgent()
    
    # Show available skills to the agent
    print(f"\nAgent has access to {len(agent.available_skills)} skills:")
    for name in list(agent.available_skills.keys())[:8]:
        print(f"  - {name}")
    
    # Demonstrate skill execution through agent interface
    print("\n--- Simulated Agent Interaction ---")
    
    # Direct skill execution (simulating what agent would do)
    box_result = CreateBoxSkill().execute(width=200, height=100, depth=50)
    print(f"\nUser: 'Create a base plate 200x100x50mm'")
    print(f"Agent: [executes create_box skill]")
    print(f"Result: {box_result.message}")
    
    gear_result = GenerateGearSkill().execute(module=3, teeth=30, thickness=15)
    print(f"\nUser: 'Add a gear with 30 teeth, module 3'")
    print(f"Agent: [executes generate_gear skill]")
    print(f"Result: {gear_result.message}")


def demo_procedural_assembly():
    """Demonstrate creating a procedural assembly."""
    print("\n" + "=" * 60)
    print("DEMO: Procedural Assembly Design")
    print("=" * 60)
    
    # Design a simple gearbox assembly
    print("\n--- Designing Gearbox Assembly ---")
    
    # Create housing
    housing = CreateBoxSkill()
    housing_result = housing.execute(
        width=150, height=100, depth=80,
        center={"x": 0, "y": 0, "z": 0}
    )
    print(f"1. Housing: {housing_result.message}")
    
    # Create input gear
    input_gear = GenerateGearSkill()
    input_result = input_gear.execute(
        module=2.5, teeth=20, thickness=12,
        bore_diameter=15
    )
    print(f"2. Input Gear: {input_result.message}")
    
    # Create output gear
    output_gear = GenerateGearSkill()
    output_result = output_gear.execute(
        module=2.5, teeth=40, thickness=12,
        bore_diameter=20
    )
    print(f"3. Output Gear: {output_result.message}")
    
    # Create mounting hole pattern
    holes = CreatePatternSkill()
    holes_result = holes.execute(
        component="mounting_bolt",
        pattern_type="rectangular",
        count=4,
        spacing=120
    )
    print(f"4. Mounting Holes: {holes_result.message}")
    
    # Define joints
    joint1 = CreateJointSkill()
    joint1_result = joint1.execute(
        component_a="housing",
        component_b="input_gear",
        joint_type="revolute",
        axis={"x": 1, "y": 0, "z": 0}
    )
    print(f"5. Input Shaft Joint: {joint1_result.message}")
    
    joint2 = CreateJointSkill()
    joint2_result = joint2.execute(
        component_a="housing",
        component_b="output_gear",
        joint_type="revolute",
        axis={"x": 1, "y": 0, "z": 0}
    )
    print(f"6. Output Shaft Joint: {joint2_result.message}")
    
    # Calculate gear ratio
    input_teeth = input_result.data["parameters"]["teeth"]
    output_teeth = output_result.data["parameters"]["teeth"]
    ratio = output_teeth / input_teeth
    print(f"\n--- Gearbox Specifications ---")
    print(f"  Gear Ratio: {ratio}:1")
    print(f"  Input Speed @ 1000 RPM → Output: {1000/ratio:.0f} RPM")
    print(f"  Input Torque @ 10 Nm → Output: {10*ratio:.1f} Nm")


def demo_export():
    """Demonstrate exporting designs."""
    print("\n" + "=" * 60)
    print("DEMO: Export Design Data")
    print("=" * 60)
    
    # Create a simple geometry
    box = CreateBoxSkill()
    box_result = box.execute(width=50, height=30, depth=20)
    
    # Export to STL
    stl_export = ExportSTLSkill()
    stl_result = stl_export.execute(
        geometry=box_result.data,
        filename="example_part.stl",
        units="mm"
    )
    print(f"\n✓ STL Export: {stl_result.message}")
    print(f"  Triangles: {stl_result.data['triangle_count']}")
    
    # Export complete design to JSON
    design_data = {
        "name": "Example Part",
        "type": "box",
        "dimensions": box_result.data["dimensions"],
        "volume": box_result.data["volume"],
        "material": "Aluminum 6061"
    }
    
    json_export = ExportJSONSkill()
    json_result = json_export.execute(
        design_data=design_data,
        filename="design.json"
    )
    print(f"\n✓ JSON Export: {json_result.message}")
    print(f"  Size: {json_result.data['size_bytes']} bytes")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 60)
    print("  AUTOMATED MACHINE BUILDER - SKILLS DEMONSTRATION")
    print("=" * 60)
    
    demo_basic_skills()
    demo_agent_workflow()
    demo_procedural_assembly()
    demo_export()
    
    print("\n" + "=" * 60)
    print("  DEMONSTRATION COMPLETE")
    print("=" * 60)
    print("\nThe skills system is ready for LLM-driven machine design!")
    print("\nNext steps:")
    print("  1. Start Ollama: ollama serve")
    print("  2. Pull a model: ollama pull llama2")
    print("  3. Use the agent for interactive design sessions")
    print("\nExample interactive session:")
    print("  >>> from src.skills.agent import create_design_session")
    print("  >>> workflow = create_design_session('ollama', model='llama2')")
    print("  >>> result = workflow.design_component('a motor mount bracket')")


if __name__ == "__main__":
    main()
