# ADK descubre el agente importando el paquete y buscando `root_agent`.
# Esta línea hace que `from vulnerable_agent import agent` funcione y que
# `adk web` / `adk run` encuentren el agente automáticamente.
from . import agent
