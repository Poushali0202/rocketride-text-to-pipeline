import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
load_dotenv()
class InputLink(BaseModel):
    lane: str = Field(description="The data lane, e.g., 'questions', 'answers', 'text', 'documents'")
    from_node: str = Field(alias="from", description="The ID of the upstream node supplying this data")
class UIConfig(BaseModel):
    position: Dict[str, float] = Field(description="{'x': float, 'y': float} for visual layout. Increment X by 250 for each sequential node.")
    data: Dict[str, Any] = Field(default_factory=dict, description="UI data, must include 'provider' matching the node provider")
class NodeComponent(BaseModel):
    id: str = Field(description="Unique ID for this node (e.g., 'chat_1', 'llm_1')")
    provider: str = Field(description="Provider type (e.g., 'chat', 'llm_openai', 'response', 'search_exa', 'vector_redis', 'ocr_tesseract')")
    name: str = Field(description="Display name")
    config: Dict[str, Any] = Field(description="Provider specific config (e.g., model name, api keys, prompt templates)")
    ui: UIConfig = Field(description="Visual position in the canvas")
    input: Optional[List[InputLink]] = Field(default=None, description="How this node connects to previous nodes")
class Viewport(BaseModel):
    x: float = 89.25
    y: float = 66.43
    zoom: float = 0.83
class Pipeline(BaseModel):
    viewport: Viewport = Field(default_factory=Viewport)
    name: str = Field(description="A catchy name for this pipeline")
    description: str = Field(description="Summary of what the pipeline does")
    components: List[NodeComponent] = Field(description="The nodes making up the pipeline")
    source: str = Field(description="The ID of the entrypoint node (usually a chat or webhook node)")
    project_id: str = "default-project"
def generate_pipeline(user_request: str) -> str:
    import uuid
    import json
    
    # Use standard JSON mode
    llm = ChatOpenAI(model="gpt-4o", temperature=0).bind(response_format={"type": "json_object"})
    
    schema_instructions = """
    You are an expert AI Data Pipeline Architect for the RocketRide platform.
    RocketRide pipelines are defined via a JSON schema containing 'components' (nodes). 
    Translate the user's natural language request into a valid RocketRide Pipeline JSON.
    
    CRITICAL: You must respond ONLY with raw, valid JSON. Do not use markdown blocks (```json).
    
    JSON Schema Requirements:
    {
      "viewport": {"x": 89.25, "y": 66.43, "zoom": 0.83},
      "name": "Catchy Pipeline Name",
      "description": "Summary of pipeline",
      "source": "chat_1",
      "components": [
        {
          "id": "chat_1",
          "provider": "chat",
          "name": "Input",
          "config": {"mode": "Source", "type": "chat"},
          "ui": {"position": {"x": 0, "y": 0}},
          "input": []
        }
      ]
    }
    
    Ensure logical connections by linking nodes via the 'input' array in the component.
    Each input item MUST include: 'lane' (target lane), and 'from' (source node ID).
    CRITICAL: For conversational/LLM pipelines, the source node MUST be a 'chat' component.
    CRITICAL: For 'llm_openai' nodes, the target 'lane' MUST be 'questions' (lowercase).
    CRITICAL: For 'response_answers' nodes, the target 'lane' MUST be 'answers' (lowercase).
    CRITICAL: For 'llm_openai', always use 'profile': 'openai-4o'.
    CRITICAL: You MUST include a 'response_answers' node at the end of the pipeline that takes from the last node.
    Space nodes horizontally by setting the UI position X coordinate 250 pixels apart for each step.
    """
    
    messages = [
        SystemMessage(content=schema_instructions),
        HumanMessage(content=user_request)
    ]
    
    result = llm.invoke(messages)
    
    # INDUSTRIAL STRENGTH POST-PROCESSING
    try:
        pipeline = json.loads(result.content)
        
        # 1. Ensure project_id is a unique GUID
        pipeline["project_id"] = str(uuid.uuid4())
        
        # 2. Inject real API Key into any LLM profiles found
        api_key = os.getenv("ROCKETRIDE_OPENAI_KEY") or os.getenv("OPENAI_API_KEY")
        for comp in pipeline.get("components", []):
            if comp.get("provider") == "llm_openai":
                profile_name = comp.get("config", {}).get("profile", "openai-4o")
                if profile_name not in comp["config"]:
                    comp["config"][profile_name] = {}
                comp["config"][profile_name]["apikey"] = api_key
        
        # 3. Fix JSON Field Order (components MUST be first for VS Code extension)
        ordered_pipeline = {"components": pipeline.pop("components")}
        ordered_pipeline.update(pipeline)
        
        return json.dumps(ordered_pipeline, indent=2)
        
    except Exception as e:
        # Fallback to raw output if parsing fails
        return result.content