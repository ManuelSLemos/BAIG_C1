from google.adk.agents import Agent
from google.adk.models import LiteLlm

root_agent = Agent(
    name="support_agent",
    sub_agents=[]
) 