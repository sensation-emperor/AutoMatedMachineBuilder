"""
AutoMated Machine Builder - A system for designing complete machines and manufacturing lines using LLMs and agentic workflows.

This package provides tools for:
- Machine design automation
- Manufacturing process planning
- Material selection
- Production line optimization
- Drone manufacturing workflows
"""

__version__ = "0.1.0"
__author__ = "AutoMated Machine Builder Team"

from .builder import MachineBuilder
from .components import Component, Assembly
from .manufacturing import ManufacturingProcess, ProductionLine
from .materials import Material

__all__ = [
    "MachineBuilder",
    "Component",
    "Assembly",
    "ManufacturingProcess",
    "ProductionLine",
    "Material",
]
