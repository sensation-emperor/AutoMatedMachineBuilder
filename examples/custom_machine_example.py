"""
Example: Custom CNC Machine Design

This script demonstrates designing a custom CNC machine using the MachineBuilder.
"""

import sys
import os

# Add src to path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
sys.path.insert(0, src_path)

from builder import MachineBuilder


def main():
    print("=" * 70)
    print("AutoMated Machine Builder - Custom CNC Machine Example")
    print("=" * 70)
    
    # Create a new builder for a CNC machine
    print("\n1. Creating CNC machine design...")
    builder = MachineBuilder("Precision CNC Milling Machine")
    
    # Define application with custom requirements
    print("\n2. Defining application requirements...")
    result = builder.define_application('cnc_machine', {
        'additional_requirements': [
            {'category': 'performance', 'description': 'Accuracy ±0.01mm', 'priority': 5},
            {'category': 'constraint', 'description': 'Budget under $50,000', 'priority': 4},
            {'category': 'functional', 'description': 'Automatic tool changer with 10 tools', 'priority': 3},
        ]
    })
    print(f"   Application defined: {result.message}")
    print(f"   Requirements added: {len(builder.design.requirements)}")
    
    # Generate concept
    print("\n3. Generating conceptual design...")
    concept_result = builder.generate_concept()
    if concept_result.success:
        print(f"   Concept generated: {concept_result.data.get('type', 'generic')}")
        print(f"   Assemblies: {concept_result.data.get('assemblies', [])}")
    
    # Select materials optimized for cost
    print("\n4. Selecting materials (cost-optimized)...")
    material_result = builder.select_materials({'minimize_cost': True, 'application': 'industrial'})
    if material_result.success:
        print(f"   Materials selected: {material_result.message}")
    
    # Plan manufacturing
    print("\n5. Planning manufacturing processes...")
    mfg_result = builder.plan_manufacturing()
    if mfg_result.success:
        print(f"   Manufacturing planned: {mfg_result.message}")
    
    # Get design summary
    print("\n6. Design Summary:")
    summary = builder.get_design_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    # Validate design
    print("\n7. Validating design...")
    validation = builder.validate_design()
    print(f"   Valid: {validation.data['is_valid']}")
    print(f"   Issues: {validation.data['issue_count']}")
    print(f"   Warnings: {validation.data['warning_count']}")
    
    # Export design
    print("\n8. Design Export (JSON):")
    json_output = builder.export_design()
    print(json_output)
    
    print("\n" + "=" * 70)
    print("CNC Machine example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
