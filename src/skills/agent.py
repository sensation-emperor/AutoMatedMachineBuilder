"""
Agentic Workflow Engine for LLM-driven Machine Design

This module provides agents that coordinate skills execution using LLMs
to design machines procedurally through multi-step workflows.
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .llm_client import LLMClient, LLMProvider
from . import SkillRegistry, SkillResult, SkillCategory, get_skill_prompt_template


class AgentState(Enum):
    """States for agent execution."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    WAITING_INPUT = "waiting_input"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class AgentMessage:
    """Message in agent conversation history."""
    role: str  # "system", "user", "assistant"
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata
        }


@dataclass
class WorkflowStep:
    """A step in the agent workflow."""
    name: str
    description: str
    skill_name: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    result: Optional[SkillResult] = None
    status: str = "pending"  # pending, running, completed, failed


@dataclass
class WorkflowExecution:
    """Complete workflow execution record."""
    workflow_name: str
    user_request: str
    steps: List[WorkflowStep] = field(default_factory=list)
    final_result: Dict[str, Any] = field(default_factory=dict)
    state: AgentState = AgentState.IDLE
    messages: List[AgentMessage] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "workflow_name": self.workflow_name,
            "user_request": self.user_request,
            "steps": [
                {
                    "name": s.name,
                    "description": s.description,
                    "skill_name": s.skill_name,
                    "parameters": s.parameters,
                    "status": s.status,
                    "result": s.result.to_dict() if s.result else None
                }
                for s in self.steps
            ],
            "final_result": self.final_result,
            "state": self.state.value,
            "message_count": len(self.messages)
        }


class DesignAgent:
    """
    An agent that coordinates machine design tasks using skills and LLM guidance.
    
    The agent can:
    - Interpret natural language design requests
    - Select and execute appropriate skills
    - Chain multiple skills together for complex designs
    - Maintain conversation context
    - Provide explanations of design decisions
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()
        self.state = AgentState.IDLE
        self.message_history: List[AgentMessage] = []
        self.current_workflow: Optional[WorkflowExecution] = None
        self.available_skills = SkillRegistry.get_all_skills()
        
        # Build system prompt
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt with skill descriptions."""
        skill_descriptions = []
        
        for name, definition in self.available_skills.items():
            param_str = ", ".join(
                f"{p.name} ({p.type_hint})" 
                for p in definition.parameters
            )
            skill_descriptions.append(
                f"- **{name}**: {definition.description}\n"
                f"  Parameters: {param_str}\n"
                f"  Returns: {definition.returns}"
            )
        
        skills_text = "\n\n".join(skill_descriptions)
        
        return f"""You are an expert machine design assistant with access to procedural design skills.

## Available Skills

{skills_text}

## How to Use Skills

When the user requests a design task, you should:
1. Analyze what they want to create
2. Select the appropriate skill(s)
3. Extract the required parameters from their request
4. Respond with a JSON object specifying the skill and parameters

Respond in this exact JSON format to execute a skill:
```json
{{
    "action": "execute_skill",
    "skill": "skill_name",
    "parameters": {{
        "param1": value1,
        "param2": value2
    }}
}}
```

For multi-step designs, you can chain skills by responding with multiple actions:
```json
{{
    "action": "execute_sequence",
    "steps": [
        {{"skill": "skill1", "parameters": {{...}}}},
        {{"skill": "skill2", "parameters": {{...}}}}
    ]
}}
```

If you need more information from the user, respond with:
```json
{{
    "action": "ask_clarification",
    "question": "What specific dimensions do you need?"
}}
```

To provide a summary or explanation without executing skills:
```json
{{
    "action": "respond",
    "content": "Your explanation here..."
}}
```

## Design Principles

- Always validate dimensions are reasonable (not too small or large)
- Suggest standard sizes for mechanical components
- Consider manufacturability in your designs
- Optimize for weight when appropriate using lattice structures
- Use appropriate tolerances for fits
- Suggest materials based on application requirements

Start by greeting the user and offering to help design machines, components, or assemblies.
"""
    
    def reset(self):
        """Reset the agent state."""
        self.state = AgentState.IDLE
        self.message_history = []
        self.current_workflow = None
    
    def process_request(self, user_message: str) -> Dict[str, Any]:
        """
        Process a user request and return the response.
        
        Args:
            user_message: The user's natural language request
            
        Returns:
            Dictionary with response type and content
        """
        self.state = AgentState.THINKING
        
        # Add user message to history
        self.message_history.append(AgentMessage(
            role="user",
            content=user_message
        ))
        
        # Get LLM response
        messages = [
            {"role": "system", "content": self.system_prompt},
            *[m.to_dict() for m in self.message_history]
        ]
        
        try:
            response = self.llm_client.chat(messages, temperature=0.7)
            assistant_message = response.get("content", "")
            
            # Add assistant response to history
            self.message_history.append(AgentMessage(
                role="assistant",
                content=assistant_message
            ))
            
            # Parse and execute action
            action_result = self._parse_and_execute_action(assistant_message)
            
            return action_result
            
        except Exception as e:
            self.state = AgentState.ERROR
            return {
                "type": "error",
                "content": f"Error processing request: {str(e)}"
            }
    
    def _parse_and_execute_action(self, response: str) -> Dict[str, Any]:
        """Parse LLM response and execute the specified action."""
        
        # Try to extract JSON from response
        json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if not json_match:
            # Try direct JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
        
        if json_match:
            try:
                action_data = json.loads(json_match.group(1))
                action = action_data.get("action", "respond")
                
                if action == "execute_skill":
                    return self._execute_skill_action(action_data)
                elif action == "execute_sequence":
                    return self._execute_sequence_action(action_data)
                elif action == "ask_clarification":
                    self.state = AgentState.WAITING_INPUT
                    return {
                        "type": "clarification",
                        "content": action_data.get("question", "Need more information"),
                        "raw_response": response
                    }
                elif action == "respond":
                    return {
                        "type": "response",
                        "content": action_data.get("content", response),
                        "raw_response": response
                    }
                else:
                    return {
                        "type": "response",
                        "content": response,
                        "raw_response": response
                    }
                    
            except json.JSONDecodeError:
                pass
        
        # Default: treat as plain response
        return {
            "type": "response",
            "content": response,
            "raw_response": response
        }
    
    def _execute_skill_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single skill action."""
        self.state = AgentState.EXECUTING
        
        skill_name = action_data.get("skill")
        parameters = action_data.get("parameters", {})
        
        if not skill_name:
            return {
                "type": "error",
                "content": "No skill specified in action"
            }
        
        skill_class = SkillRegistry.get_skill(skill_name)
        if not skill_class:
            return {
                "type": "error",
                "content": f"Unknown skill: {skill_name}. Available skills: {list(self.available_skills.keys())}"
            }
        
        try:
            skill = skill_class()
            
            # Validate parameters
            validation_errors = skill.validate_params(**parameters)
            if validation_errors:
                return {
                    "type": "validation_error",
                    "content": "Parameter validation failed: " + "; ".join(validation_errors),
                    "skill": skill_name,
                    "parameters": parameters
                }
            
            # Execute skill
            result = skill.execute(**parameters)
            
            if result.success:
                self.state = AgentState.COMPLETE
                
                # Add skill execution to message history
                self.message_history.append(AgentMessage(
                    role="system",
                    content=f"Executed skill '{skill_name}' with result: {result.message}",
                    metadata={"skill": skill_name, "result": result.to_dict()}
                ))
                
                return {
                    "type": "skill_result",
                    "skill": skill_name,
                    "result": result.to_dict(),
                    "message": result.message
                }
            else:
                return {
                    "type": "skill_error",
                    "skill": skill_name,
                    "errors": result.errors,
                    "message": "Skill execution failed"
                }
                
        except Exception as e:
            self.state = AgentState.ERROR
            return {
                "type": "error",
                "content": f"Error executing skill {skill_name}: {str(e)}"
            }
    
    def _execute_sequence_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a sequence of skill actions."""
        self.state = AgentState.EXECUTING
        
        steps = action_data.get("steps", [])
        results = []
        errors = []
        
        for i, step in enumerate(steps):
            skill_name = step.get("skill")
            parameters = step.get("parameters", {})
            
            skill_class = SkillRegistry.get_skill(skill_name)
            if not skill_class:
                errors.append(f"Step {i+1}: Unknown skill '{skill_name}'")
                continue
            
            try:
                skill = skill_class()
                result = skill.execute(**parameters)
                
                if result.success:
                    results.append({
                        "step": i + 1,
                        "skill": skill_name,
                        "result": result.to_dict(),
                        "success": True
                    })
                else:
                    errors.append(f"Step {i+1} ({skill_name}): {result.errors}")
                    results.append({
                        "step": i + 1,
                        "skill": skill_name,
                        "errors": result.errors,
                        "success": False
                    })
            except Exception as e:
                errors.append(f"Step {i+1} ({skill_name}): {str(e)}")
                results.append({
                    "step": i + 1,
                    "skill": skill_name,
                    "error": str(e),
                    "success": False
                })
        
        self.state = AgentState.COMPLETE if not errors else AgentState.ERROR
        
        return {
            "type": "sequence_result",
            "results": results,
            "success_count": len([r for r in results if r.get("success")]),
            "error_count": len(errors),
            "errors": errors,
            "message": f"Executed {len(results)} steps: {len(results) - len(errors)} successful, {len(errors)} failed"
        }
    
    def start_workflow(self, workflow_name: str, user_request: str) -> WorkflowExecution:
        """Start a new workflow execution."""
        self.current_workflow = WorkflowExecution(
            workflow_name=workflow_name,
            user_request=user_request,
            state=AgentState.RUNNING
        )
        
        # Add initial messages
        self.current_workflow.messages.append(AgentMessage(
            role="system",
            content=self.system_prompt
        ))
        self.current_workflow.messages.append(AgentMessage(
            role="user",
            content=user_request
        ))
        
        return self.current_workflow
    
    def get_context_summary(self) -> str:
        """Get a summary of the current conversation context."""
        if not self.message_history:
            return "No conversation history."
        
        summary_lines = [f"Conversation has {len(self.message_history)} messages:"]
        
        for i, msg in enumerate(self.message_history[-5:], 1):  # Last 5 messages
            preview = msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
            summary_lines.append(f"  {i}. [{msg.role}] {preview}")
        
        return "\n".join(summary_lines)


class ProceduralDesignWorkflow:
    """
    High-level workflow for procedural machine design.
    
    Coordinates multiple agents and skills to complete complex design tasks.
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.design_agent = DesignAgent(llm_client)
        self.execution_log: List[WorkflowExecution] = []
    
    def design_component(self, 
                        description: str,
                        requirements: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Design a component based on natural language description.
        
        Args:
            description: Natural language description of the component
            requirements: Optional structured requirements
            
        Returns:
            Design result with geometry and specifications
        """
        workflow = self.design_agent.start_workflow(
            "design_component",
            f"Design a component: {description}"
        )
        
        if requirements:
            req_str = json.dumps(requirements, indent=2)
            workflow.user_request += f"\n\nRequirements:\n{req_str}"
        
        # First interaction: get initial design approach
        response = self.design_agent.process_request(workflow.user_request)
        
        # Continue conversation until we have a complete design
        iterations = 0
        max_iterations = 10
        
        while iterations < max_iterations:
            iterations += 1
            
            if response.get("type") == "skill_result":
                # We got a skill result, check if we need more steps
                skill_result = response.get("result", {})
                
                # Ask agent if more steps are needed
                follow_up = self.design_agent.process_request(
                    "Is the design complete? If not, what additional steps are needed? "
                    "If complete, summarize the final design."
                )
                
                if follow_up.get("type") == "response":
                    content = follow_up.get("content", "")
                    if "complete" in content.lower() or "summary" in content.lower():
                        break
            
            elif response.get("type") == "clarification":
                # Need more info - in real scenario would ask user
                # For now, use defaults
                response = self.design_agent.process_request(
                    "Use reasonable default values and proceed."
                )
            
            elif response.get("type") in ["error", "skill_error"]:
                break
            
            else:
                # Generic response, try to extract next action
                response = self.design_agent.process_request(
                    "Based on the design so far, what is the next step? "
                    "Execute the appropriate skill."
                )
        
        workflow.state = AgentState.COMPLETE
        workflow.final_result = response
        
        self.execution_log.append(workflow)
        
        return {
            "workflow": workflow.to_dict(),
            "final_response": response,
            "component_description": description
        }
    
    def design_assembly(self,
                       description: str,
                       components: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Design an assembly of multiple components.
        
        Args:
            description: Description of the assembly
            components: Optional list of component names to include
            
        Returns:
            Assembly design with components and joints
        """
        request = f"Design an assembly: {description}"
        if components:
            request += f"\nInclude these components: {', '.join(components)}"
        
        # Start with component design, then add joints
        workflow = self.design_agent.start_workflow("design_assembly", request)
        
        # Design individual components first
        response = self.design_agent.process_request(request)
        
        # Then define joints/connections
        joint_request = "Now define the joints and connections between the components to create the assembly."
        joint_response = self.design_agent.process_request(joint_request)
        
        workflow.state = AgentState.COMPLETE
        workflow.final_result = {
            "components": response,
            "joints": joint_response
        }
        
        self.execution_log.append(workflow)
        
        return workflow.to_dict()
    
    def optimize_design(self,
                       design_data: Dict[str, Any],
                       objectives: List[str]) -> Dict[str, Any]:
        """
        Optimize an existing design.
        
        Args:
            design_data: Current design data
            objectives: Optimization objectives (e.g., ["weight", "cost", "stiffness"])
            
        Returns:
            Optimized design suggestions
        """
        objectives_str = ", ".join(objectives)
        request = f"Optimize this design for: {objectives_str}\n\nCurrent design: {json.dumps(design_data, indent=2)}"
        
        workflow = self.design_agent.start_workflow("optimize_design", request)
        
        # Use topology optimization or generative design skills
        response = self.design_agent.process_request(request)
        
        workflow.state = AgentState.COMPLETE
        workflow.final_result = response
        
        self.execution_log.append(workflow)
        
        return workflow.to_dict()
    
    def export_design(self,
                     design_data: Dict[str, Any],
                     format: str = "stl",
                     filename: str = "output") -> Dict[str, Any]:
        """
        Export design data to a file format.
        
        Args:
            design_data: Design data to export
            format: Export format (stl, json, step, etc.)
            filename: Output filename (without extension)
            
        Returns:
            Export result
        """
        if format.lower() == "stl":
            skill_name = "export_stl"
            params = {"geometry": design_data, "filename": f"{filename}.stl"}
        elif format.lower() == "json":
            skill_name = "export_json"
            params = {"design_data": design_data, "filename": f"{filename}.json"}
        else:
            return {
                "success": False,
                "error": f"Unsupported export format: {format}"
            }
        
        request = f"Export design to {format.upper()} format as '{filename}.{format}'"
        workflow = self.design_agent.start_workflow("export_design", request)
        
        response = self.design_agent.process_request(request)
        
        # Execute the export skill directly
        skill_class = SkillRegistry.get_skill(skill_name)
        if skill_class:
            skill = skill_class()
            export_result = skill.execute(**params)
            response["export_result"] = export_result.to_dict()
        
        workflow.state = AgentState.COMPLETE
        workflow.final_result = response
        
        self.execution_log.append(workflow)
        
        return workflow.to_dict()
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get history of all workflow executions."""
        return [w.to_dict() for w in self.execution_log]
    
    def clear_history(self):
        """Clear execution history and reset agent."""
        self.execution_log = []
        self.design_agent.reset()


def create_design_session(provider: str = "ollama", 
                         model: Optional[str] = None,
                         base_url: Optional[str] = None) -> ProceduralDesignWorkflow:
    """
    Create a new design session with specified LLM configuration.
    
    Args:
        provider: LLM provider ("ollama", "lmstudio", "openai")
        model: Model name (optional, will use provider default)
        base_url: Custom base URL for the API
        
    Returns:
        Configured ProceduralDesignWorkflow instance
    """
    from .llm_client import LLMClient, LLMProvider
    
    client = LLMClient(
        provider=LLMProvider(provider.lower()),
        model=model,
        base_url=base_url
    )
    
    return ProceduralDesignWorkflow(llm_client=client)
