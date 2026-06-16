from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.planners import BuiltInPlanner
from google.genai import types

from .context_loader import build_static_instruction, instruction_provider
from .tools import QDRANT_TOOLS, choose_random_name

thinking_config = types.ThinkingConfig(
    include_thoughts=True,
    thinking_budget=1024
)

planner = BuiltInPlanner(
    thinking_config=thinking_config
)

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:0.6b"),
    name='jarvis',
    description='A helpful assistant for user questions.',
    static_instruction=build_static_instruction(),
    instruction=instruction_provider,
    planner=planner,
    tools=[choose_random_name, *QDRANT_TOOLS],
)
