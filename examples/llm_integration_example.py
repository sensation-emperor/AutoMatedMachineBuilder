"""
Example: Using the AutoMated Machine Builder with LLM Integration

This example demonstrates how to use LM Studio or Ollama for AI-assisted
machine design workflows.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from builder import MachineBuilder


def example_offline_design():
    """Example: Design without LLM (offline mode)"""
    print("=" * 60)
    print("EXAMPLE 1: Offline Design (No LLM)")
    print("=" * 60)
    
    # Create builder in offline mode (default)
    builder = MachineBuilder("Offline Drone", use_llm=False)
    
    # All features work without LLM using predefined templates
    builder.define_application('drone_manufacturing', {
        'additional_requirements': [
            {'category': 'performance', 'description': 'Flight time > 25 min', 'priority': 5},
        ]
    })
    
    builder.generate_concept()
    builder.select_materials({'minimize_weight': True})
    builder.plan_manufacturing()
    builder.simulate_production(quantity=100)
    validation = builder.validate_design()
    
    summary = builder.get_design_summary()
    print(f"\nDesign: {summary['name']}")
    print(f"Components: {summary['component_count']}")
    print(f"Total Mass: {summary['total_mass_kg']:.3f} kg")
    print(f"Total Cost: ${summary['total_cost_usd']:.2f}")
    print(f"Validation: {'PASSED' if validation.success else 'FAILED'}")
    print()


def example_llm_design():
    """Example: Design with LLM integration"""
    print("=" * 60)
    print("EXAMPLE 2: LLM-Assisted Design")
    print("=" * 60)
    
    # Create builder and initialize LLM
    builder = MachineBuilder("LLM-Assisted CNC", use_llm=True)
    
    # Check LLM status
    status = builder.get_llm_status()
    print("\nLLM Provider Status:")
    for provider, info in status.items():
        avail = "✓" if info['available'] else "✗"
        active = " (ACTIVE)" if info['active'] else ""
        print(f"  {avail} {provider.upper()}{active}")
    
    # Try to set active provider
    if status.get('lmstudio', {}).get('available'):
        builder.set_active_llm('lmstudio')
        print("\nUsing LM Studio for AI assistance")
    elif status.get('ollama', {}).get('available'):
        builder.set_active_llm('ollama')
        print("\nUsing Ollama for AI assistance")
    else:
        print("\n⚠ No LLM providers available. Falling back to offline mode.")
        print("   Start LM Studio (http://localhost:1234) or Ollama (http://localhost:11434)")
    
    # Configure LLM settings
    builder.configure_llm('lmstudio', temperature=0.7, max_tokens=3000)
    builder.configure_llm('ollama', temperature=0.7, max_tokens=3000)
    
    # Define application
    builder.define_application('cnc_machine', {
        'description': 'Desktop CNC milling machine for prototyping',
        'additional_requirements': [
            {'category': 'performance', 'description': 'Work area: 300x200x100mm', 'priority': 5},
            {'category': 'constraint', 'description': 'Budget under $5000', 'priority': 4},
        ]
    })
    
    # Generate concept (would use LLM if available)
    builder.generate_concept()
    
    # Select materials
    builder.select_materials({
        'minimize_weight': False,
        'minimize_cost': True,
        'application': 'industrial'
    })
    
    # Plan manufacturing
    builder.plan_manufacturing()
    
    # Get results
    summary = builder.get_design_summary()
    print(f"\nDesign: {summary['name']}")
    print(f"Components: {summary['component_count']}")
    print(f"Assemblies: {summary['assemblies_count']}")
    print(f"Total Mass: {summary['total_mass_kg']:.2f} kg")
    print(f"Total Cost: ${summary['total_cost_usd']:.2f}")
    print()


def example_switch_providers():
    """Example: Switching between LLM providers"""
    print("=" * 60)
    print("EXAMPLE 3: Switching LLM Providers")
    print("=" * 60)
    
    builder = MachineBuilder("Multi-Provider Test")
    builder.initialize_llm()
    
    # Get initial status
    status = builder.get_llm_status()
    print("\nInitial Status:")
    for provider, info in status.items():
        print(f"  {provider}: enabled={info['enabled']}, available={info['available']}")
    
    # Switch to LM Studio
    print("\nAttempting to switch to LM Studio...")
    if builder.set_active_llm('lmstudio'):
        print("  ✓ Switched to LM Studio")
    else:
        print("  ✗ LM Studio not available")
    
    # Switch to Ollama
    print("\nAttempting to switch to Ollama...")
    if builder.set_active_llm('ollama'):
        print("  ✓ Switched to Ollama")
    else:
        print("  ✗ Ollama not available")
    
    # Update settings
    print("\nUpdating LM Studio settings...")
    builder.configure_llm('lmstudio', 
                         base_url='http://localhost:1234',
                         model='local-model',
                         temperature=0.8,
                         max_tokens=4000,
                         enabled=True)
    
    print("  ✓ Settings updated")
    print()


def example_web_gui():
    """Information about the web GUI"""
    print("=" * 60)
    print("WEB GUI AVAILABLE")
    print("=" * 60)
    print("""
A web-based GUI is available for managing LLM providers and 
running agentic workflows:

1. Start the web server:
   python app.py

2. Open your browser to:
   http://localhost:5000

3. Features:
   - ⚙️ LLM Settings: Configure LM Studio and Ollama
   - 🔄 Agentic Workflow: Run complete design workflows
   - 📋 Design View: View and export designs

4. LLM Provider Management:
   - Toggle providers on/off
   - Configure base URLs
   - Select models
   - Adjust temperature and max tokens
   - Real-time availability status

5. Skills/Agents:
   - 🎨 Concept Generator
   - 🔬 Material Selector
   - 🏭 Manufacturing Planner
   - 📊 Production Simulator
   - ✅ Design Validator
   - ⚡ Optimizer (optional)
""")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("AutoMated Machine Builder - LLM Integration Examples")
    print("=" * 60 + "\n")
    
    # Run examples
    example_offline_design()
    example_llm_design()
    example_switch_providers()
    example_web_gui()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60)
