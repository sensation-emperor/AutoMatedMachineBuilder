"""
Example: Compare Drone vs CNC Machine Designs

This script demonstrates comparing different machine designs.
"""

import sys
import os

# Add src to path for imports
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
sys.path.insert(0, src_path)

from builder import create_drone_design, MachineBuilder


def compare_designs():
    print("=" * 70)
    print("Machine Design Comparison: Drone vs CNC Machine")
    print("=" * 70)
    
    # Create drone design
    print("\n--- DRONE DESIGN ---")
    drone_builder = create_drone_design("Quadcopter Drone")
    drone_summary = drone_builder.get_design_summary()
    
    print(f"\nDrone Summary:")
    print(f"  Mass: {drone_summary['total_mass_kg']} kg")
    print(f"  Cost: ${drone_summary['total_cost_usd']}")
    print(f"  Components: {drone_summary['component_count']}")
    print(f"  Assemblies: {drone_summary['assemblies_count']}")
    
    # Simulate drone production
    drone_sim = drone_builder.simulate_production(100)
    print(f"  Production (100 units): {drone_sim.data['simulation']['total_time_hours']:.1f} hours")
    print(f"  Throughput: {drone_sim.data['simulation']['throughput_per_hour']:.2f} units/hour")
    
    # Create CNC machine design
    print("\n--- CNC MACHINE DESIGN ---")
    cnc_builder = MachineBuilder("Precision CNC Milling Machine")
    cnc_builder.define_application('cnc_machine')
    cnc_builder.generate_concept()
    cnc_builder.select_materials({'minimize_cost': True})
    cnc_builder.plan_manufacturing()
    cnc_summary = cnc_builder.get_design_summary()
    
    print(f"\nCNC Machine Summary:")
    print(f"  Mass: {cnc_summary['total_mass_kg']} kg")
    print(f"  Cost: ${cnc_summary['total_cost_usd']}")
    print(f"  Components: {cnc_summary['component_count']}")
    print(f"  Assemblies: {cnc_summary['assemblies_count']}")
    
    # Simulate CNC production
    cnc_sim = cnc_builder.simulate_production(10)
    print(f"  Production (10 units): {cnc_sim.data['simulation']['total_time_hours']:.1f} hours")
    print(f"  Throughput: {cnc_sim.data['simulation']['throughput_per_hour']:.2f} units/hour")
    
    # Comparison table
    print("\n" + "=" * 70)
    print("COMPARISON TABLE")
    print("=" * 70)
    print(f"{'Metric':<30} {'Drone':<20} {'CNC Machine':<20}")
    print("-" * 70)
    print(f"{'Total Mass (kg)':<30} {drone_summary['total_mass_kg']:<20.2f} {cnc_summary['total_mass_kg']:<20.2f}")
    print(f"{'Total Cost (USD)':<30} ${drone_summary['total_cost_usd']:<19.2f} ${cnc_summary['total_cost_usd']:<19.2f}")
    print(f"{'Component Count':<30} {drone_summary['component_count']:<20} {cnc_summary['component_count']:<20}")
    print(f"{'Assembly Count':<30} {drone_summary['assemblies_count']:<20} {cnc_summary['assemblies_count']:<20}")
    print(f"{'Mass per Component (kg)':<30} {drone_summary['total_mass_kg']/drone_summary['component_count']:<20.3f} {cnc_summary['total_mass_kg']/cnc_summary['component_count']:<20.3f}")
    print(f"{'Cost per Component (USD)':<30} ${drone_summary['total_cost_usd']/drone_summary['component_count']:<19.2f} ${cnc_summary['total_cost_usd']/cnc_summary['component_count']:<19.2f}")
    
    # BOM comparison
    print("\n" + "=" * 70)
    print("BILL OF MATERIALS COMPARISON")
    print("=" * 70)
    
    drone_bom = drone_builder.design.get_bill_of_materials()
    cnc_bom = cnc_builder.design.get_bill_of_materials()
    
    all_materials = set(drone_bom.keys()) | set(cnc_bom.keys())
    print(f"{'Material':<25} {'Drone':<15} {'CNC Machine':<15}")
    print("-" * 55)
    for material in sorted(all_materials):
        drone_count = drone_bom.get(material, 0)
        cnc_count = cnc_bom.get(material, 0)
        print(f"{material:<25} {drone_count:<15} {cnc_count:<15}")
    
    print("\n" + "=" * 70)
    print("Comparison completed!")
    print("=" * 70)


if __name__ == "__main__":
    compare_designs()
