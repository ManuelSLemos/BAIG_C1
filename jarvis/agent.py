# ─────────────────────────────────────────────────────────────────────────────
# DEFINICIÓN DEL AGENTE  (el "corazón" del proyecto)
#
# ADK busca, dentro del paquete `jarvis/`, una variable llamada `root_agent`.
# Todo lo que configures aquí (modelo, instrucciones, planner, herramientas) es
# lo que define el comportamiento de tu agente.
# ─────────────────────────────────────────────────────────────────────────────

from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm  # Puente hacia Ollama y otros proveedores
from google.adk.planners import BuiltInPlanner
from google.genai import types

# Instrucciones del agente. Se dividen en dos partes (ver context_loader.py):
#   - build_static_instruction(): parte ESTABLE (prompt base + SOULS.md) → cacheable
#   - instruction_provider:        parte DINÁMICA (MEMORY.md) → se relee en cada turno
from .context_loader import build_static_instruction, instruction_provider

# Herramientas: funciones de Python que el modelo puede invocar.
#   - choose_random_name: utilidad de ejemplo
#   - QDRANT_TOOLS:        lista con todas las herramientas de la base vectorial
from .tools import QDRANT_TOOLS, choose_random_name

# 1️⃣ Configuración del "pensamiento" (thinking) del modelo.
#    include_thoughts=True hace que el modelo exponga su razonamiento, y
#    thinking_budget limita cuántos tokens puede dedicar a pensar antes de responder.
thinking_config = types.ThinkingConfig(
    include_thoughts=True,
    thinking_budget=1024,
)

# 2️⃣ El planner envuelve esa configuración: permite al agente razonar paso a paso
#    (decidir si necesita una herramienta, en qué orden, etc.) antes de contestar.
planner = BuiltInPlanner(
    thinking_config=thinking_config,
)

# 3️⃣ El agente principal: aquí se ensamblan todas las piezas.
root_agent = Agent(
    # 🧠 EL MODELO. "ollama_chat/qwen3:0.6b" le dice a LiteLLM: usa el modelo
    #    qwen3:0.6b servido por Ollama. Cambiar este string cambia el "cerebro".
    model=LiteLlm(model="ollama_chat/qwen3:0.6b"),
    name="jarvis",
    description="A helpful assistant for user questions.",
    # 📜 INSTRUCCIÓN ESTÁTICA: prompt base + personalidad (SOULS.md). Se construye
    #    UNA sola vez al arrancar y ADK la envía literal al inicio de cada petición,
    #    lo que permite cachearla (mejor rendimiento). Cambiarla requiere reiniciar.
    static_instruction=build_static_instruction(),
    # 🔄 INSTRUCCIÓN DINÁMICA: un "provider" (función) que ADK llama en CADA turno.
    #    Aquí devolvemos la memoria (MEMORY.md), que así se recarga en caliente.
    instruction=instruction_provider,
    # 🤔 La capacidad de razonar definida arriba.
    planner=planner,
    # 🔧 Las "manos" del agente. El operador * "desempaqueta" la lista QDRANT_TOOLS
    #    para que cada herramienta quede como un elemento individual de la lista.
    tools=[choose_random_name, *QDRANT_TOOLS],
)
