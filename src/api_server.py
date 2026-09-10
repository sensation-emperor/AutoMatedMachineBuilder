"""
FastAPI backend server for AutoMated Machine Builder.

Provides REST API endpoints for:
- LLM-powered machine design
- Skill execution
- Design export
- Manufacturing simulation
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import uvicorn

from src.builder import MachineBuilder
from src.skills import SkillRegistry
from src.skills.agent import ProceduralDesignWorkflow
from src.skills.llm_client import create_client, LLMProvider

app = FastAPI(title="AutoMated Machine Builder API", version="1.0.0")

# Enable CORS for Electron app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Electron apps run locally
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global builder instance
builder = MachineBuilder()
skill_registry = SkillRegistry()


class DesignRequest(BaseModel):
    """Request model for design generation."""
    design_type: str
    parameters: Optional[Dict[str, Any]] = None
    use_llm: bool = False
    llm_provider: Optional[str] = "ollama"
    llm_model: Optional[str] = None
    prompt: Optional[str] = None


class SkillExecutionRequest(BaseModel):
    """Request model for skill execution."""
    skill_name: str
    parameters: Dict[str, Any]


class ChatRequest(BaseModel):
    """Request model for chat with LLM."""
    message: str
    context: Optional[str] = None
    provider: Optional[str] = "ollama"
    model: Optional[str] = None


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "AutoMated Machine Builder API",
        "version": "1.0.0"
    }


@app.post("/api/design")
async def generate_design(request: DesignRequest):
    """
    Generate a machine design using LLM or procedural methods.
    
    Args:
        request: Design request with type, parameters, and optional LLM config
        
    Returns:
        Generated design with components, assemblies, and metadata
    """
    try:
        if request.use_llm and request.prompt:
            # Use LLM-powered design
            llm_client = create_client(
                provider=request.llm_provider or "ollama",
                model=request.llm_model
            )
            
            if not llm_client.is_available():
                raise HTTPException(
                    status_code=503,
                    detail=f"LLM provider ({request.llm_provider}) not available"
                )
            
            # Use agentic workflow to generate design
            workflow = ProceduralDesignWorkflow(llm_client)
            
            # Execute design based on prompt
            result = workflow.design_component(
                description=request.prompt,
                component_type=request.design_type
            )
            
            return {
                "success": True,
                "design": result,
                "source": "llm"
            }
        else:
            # Use predefined concept generation
            builder.reset()
            builder.define_application(
                application_type=request.design_type,
                requirements=request.parameters or {}
            )
            
            concept = builder.generate_concept()
            
            # Select materials
            builder.select_materials()
            
            # Plan manufacturing
            builder.plan_manufacturing()
            
            # Get design state
            design_state = {
                "components": [
                    {
                        "name": comp.name,
                        "type": comp.component_type.value,
                        "material": comp.material,
                        "mass": comp.mass,
                        "cost": comp.cost,
                        "geometry": {
                            "dimensions": comp.geometry.dimensions if comp.geometry else None
                        }
                    }
                    for assembly in builder.design.assemblies.values()
                    for comp in assembly.components.values()
                ],
                "assemblies": [
                    {
                        "name": asm.name,
                        "component_count": len(asm.components),
                        "total_mass": asm.total_mass,
                        "total_cost": asm.total_cost
                    }
                    for asm in builder.design.assemblies.values()
                ],
                "concept": concept
            }
            
            return {
                "success": True,
                "design": design_state,
                "source": "procedural"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/skill/execute")
async def execute_skill(request: SkillExecutionRequest):
    """
    Execute a procedural design skill.
    
    Args:
        request: Skill name and parameters
        
    Returns:
        Skill execution result
    """
    try:
        skill = skill_registry.get_skill(request.skill_name)
        
        if not skill:
            raise HTTPException(
                status_code=404,
                detail=f"Skill '{request.skill_name}' not found"
            )
        
        # Validate and execute skill
        result = skill_registry.execute_skill(request.skill_name, request.parameters)
        
        return {
            "success": result.success,
            "result": result.data if result.success else None,
            "error": result.error_message if not result.success else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/skills")
async def list_skills(category: Optional[str] = None):
    """
    List available skills, optionally filtered by category.
    
    Args:
        category: Optional category filter
        
    Returns:
        List of skill definitions
    """
    skills = skill_registry.list_skills(category=category)
    return {
        "skills": [
            {
                "name": skill.name,
                "description": skill.description,
                "category": skill.category.value if hasattr(skill.category, 'value') else str(skill.category),
                "parameters": [
                    {
                        "name": param.name,
                        "type": param.type_hint,
                        "required": param.required,
                        "description": param.description,
                        "default": param.default,
                        "min": param.min_value,
                        "max": param.max_value,
                        "choices": param.choices
                    }
                    for param in skill.parameters
                ]
            }
            for skill in skills
        ]
    }


@app.post("/api/chat")
async def chat_with_llm(request: ChatRequest):
    """
    Chat with LLM for design assistance.
    
    Args:
        request: Chat message and context
        
    Returns:
        LLM response
    """
    try:
        llm_client = create_client(
            provider=request.provider or "ollama",
            model=request.model
        )
        
        if not llm_client.is_available():
            raise HTTPException(
                status_code=503,
                detail=f"LLM provider ({request.provider}) not available"
            )
        
        # Build messages with context
        messages = []
        
        if request.context:
            messages.append({
                "role": "system",
                "content": f"You are an expert machine design assistant. {request.context}"
            })
        
        messages.append({"role": "user", "content": request.message})
        
        response = llm_client.chat(messages)
        
        return {
            "success": True,
            "response": response.get("content", ""),
            "model": response.get("model", "")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/llm/status")
async def check_llm_status(provider: Optional[str] = "ollama"):
    """
    Check LLM provider availability and list models.
    
    Args:
        provider: LLM provider name
        
    Returns:
        Provider status and available models
    """
    try:
        llm_client = create_client(provider=provider or "ollama")
        
        is_available = llm_client.is_available()
        models = llm_client.list_models() if is_available else []
        
        return {
            "available": is_available,
            "provider": provider,
            "models": models,
            "base_url": llm_client.config.base_url
        }
        
    except Exception as e:
        return {
            "available": False,
            "provider": provider,
            "error": str(e)
        }


@app.get("/api/design/export/{format}")
async def export_design(format: str):
    """
    Export current design in specified format.
    
    Args:
        format: Export format (json, stl, bom)
        
    Returns:
        Exported design data
    """
    try:
        if format.lower() == "json":
            export_data = builder.export_design()
            return {"success": True, "data": export_data}
        elif format.lower() == "bom":
            bom = builder.generate_bom()
            return {"success": True, "data": bom}
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported export format: {format}"
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/manufacturing/simulate")
async def simulate_production(batch_size: int = 100):
    """
    Simulate production line for current design.
    
    Args:
        batch_size: Number of units to simulate
        
    Returns:
        Simulation results with throughput and bottleneck analysis
    """
    try:
        if not builder.production_line:
            builder.plan_manufacturing()
        
        results = builder.simulate_production(batch_size=batch_size)
        
        return {
            "success": True,
            "simulation": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
