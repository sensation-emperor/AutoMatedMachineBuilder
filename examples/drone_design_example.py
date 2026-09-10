"""
Example usage of the AutoMated Machine Builder package.

This script demonstrates how to use the MachineBuilder to design a drone
and plan its manufacturing process.

Run with: PYTHONPATH=src python examples/drone_design_example.py
"""

import sys
import os

# Add src to path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
sys.path.insert(0, src_path)

from builder import MachineBuilder, create_drone_design


def main():
    print("=" * 70)
    print("AutoMated Machine Builder - Drone Design Example")
    print("=" * 70)
    
    # Create a complete drone design
    print("\n1. Creating drone design...")
    builder = create_drone_design("Quadcopter Drone")
    
    # Get design summary
    print("\n2. Design Summary:")
    summary = builder.get_design_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")
    
    # Validate design
    print("\n3. Validating design...")
    validation = builder.validate_design()
    print(f"   Valid: {validation.data['is_valid']}")
    print(f"   Issues: {validation.data['issue_count']}")
    print(f"   Warnings: {validation.data['warning_count']}")
    if validation.data['warnings']:
        for warning in validation.data['warnings'][:3]:
            print(f"      - {warning}")
        if len(validation.data['warnings']) > 3:
            print(f"      ... and {len(validation.data['warnings']) - 3} more")
    
    # Simulate production
    print("\n4. Production Simulation (100 units):")
    sim_result = builder.simulate_production(100)
    sim = sim_result.data['simulation']
    print(f"   Total time: {sim['total_time_hours']:.2f} hours ({sim['total_time_hours']/24:.1f} days)")
    print(f"   Throughput: {sim['throughput_per_hour']:.2f} units/hour")
    print(f"   Bottleneck: {sim['bottleneck']}")
    print(f"   Line efficiency: {sim['line_efficiency']:.1f}%")
    
    # Show BOM
    print("\n5. Bill of Materials:")
    bom = sim_result.data['bill_of_materials']
    for material, count in sorted(bom.items()):
        print(f"   {material}: {count} components")
    
    # Export design
    print("\n6. Design Export (JSON):")
    json_output = builder.export_design()
    print(json_output)
    
    print("\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
