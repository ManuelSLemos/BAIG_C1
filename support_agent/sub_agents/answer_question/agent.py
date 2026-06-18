from google.adk.agents import Agent
from google.adk.models import LiteLlm

root_agent = Agent(
    name="support_agent",
    description="A support agent that can answer questions about the product.",
    model=LiteLlm("ollama_chat/qwen3:0.6b"),
    instructions="You are a helpful support agent that can answer questions about the product.",
    tools=[]
) 