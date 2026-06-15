from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.planners import BuiltInPlanner
from google.genai import types

from .instructions import SYSTEM_PROMPT
from .tools import choose_random_name, list_collections

thinking_config = types.ThinkingConfig(
    include_thoughts=True,
    thinking_budget=1024
)

planner = BuiltInPlanner(
    thinking_config=thinking_config
)

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3.5:0.8b"),
    name='jarvis',
    description='A helpful assistant for user questions.',
    instruction=SYSTEM_PROMPT,
    planner=planner,
    tools=[choose_random_name, list_collections],
)
