"""
Example: Robotic Arm Design

This script demonstrates designing a 6-axis robotic arm using the MachineBuilder.
"""

import sys
import os

# Add src to path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
sys.path.insert(0, src_path)

from builder import MachineBuilder


def main():
    print("=" * 70)
    print("AutoMated Machine Builder - Robotic Arm Example")
    print("=" * 70)
    
    # Create a new builder for a robotic arm
    print("\n1. Creating robotic arm design...")
    builder = MachineBuilder("6-Axis Industrial Robotic Arm")
    
    # Define application with custom requirements
    print("\n2. Defining application requirements...")
    result = builder.define_application('robotic_arm', {
        'additional_requirements': [
            {'category': 'performance', 'description': 'Payload capacity 10kg', 'priority': 5},
            {'category': 'performance', 'description': 'Repeatability ±0.03mm', 'priority': 4},
            {'category': 'constraint', 'description': 'IP65 rated for industrial environment', 'priority': 3},
        ]
    })
    print(f"   Application defined: {result.message}")
    print(f"   Requirements added: {len(builder.design.requirements)}")
    
    # Generate concept (uses generic since robotic_arm not specifically implemented)
    print("\n3. Generating conceptual design...")
    concept_result = builder.generate_concept()
    if concept_result.success:
        print(f"   Concept generated: {concept_result.data.get('type', 'generic')}")
        print(f"   Assemblies: {concept_result.data.get('assemblies', [])}")
    
    # Select materials optimized for weight and strength
    print("\n4. Selecting materials (weight-optimized for aerospace)...")
    material_result = builder.select_materials({'minimize_weight': True, 'application': 'aerospace'})
    if material_result.success:
        print(f"   Materials selected: {material_result.message}")
    
    # Plan manufacturing
    print("\n5. Planning manufacturing processes...")
    mfg_result = builder.plan_manufacturing()
    if mfg_result.success:
        print(f"   Manufacturing planned: {mfg_result.message}")
    
    # Simulate production
    print("\n6. Simulating production (50 units)...")
    sim_result = builder.simulate_production(50)
    if sim_result.success:
        sim = sim_result.data['simulation']
        print(f"   Total time: {sim['total_time_hours']:.2f} hours")
        print(f"   Throughput: {sim['throughput_per_hour']:.2f} units/hour")
        print(f"   Bottleneck: {sim['bottleneck']}")
    
    # Get design summary
    print("\n7. Design Summary:")
    summary = builder.get_design_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    # Validate design
    print("\n8. Validating design...")
    validation = builder.validate_design()
    print(f"   Valid: {validation.data['is_valid']}")
    print(f"   Issues: {validation.data['issue_count']}")
    print(f"   Warnings: {validation.data['warning_count']}")
    
    # Export design
    print("\n9. Design Export (JSON):")
    json_output = builder.export_design()
    print(json_output)
    
    print("\n" + "=" * 70)
    print("Robotic Arm example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
