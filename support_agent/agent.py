# ─────────────────────────────────────────────────────────────────────────────
#  SUPPORT AGENT — Pipeline SQL en Google ADK
#
#  Versión ADK del tutorial de LangGraph (ver ../sql_agent/agent.py). Responde
#  preguntas en lenguaje natural sobre la BD de ejemplo Chinook ejecutando SQL.
#
#  Arquitectura: un SequentialAgent ejecuta tres sub-agentes EN ORDEN, pasándose
#  datos a través del estado de la sesión:
#
#     pregunta del usuario
#          │
#          ▼
#     [1] write_query      → escribe el SQL             → state["query"]
#          ▼
#     [2] execute_query    → ejecuta el SQL (read-only) → state["result"]
#          ▼
#     [3] answer_question  → redacta la respuesta       → state["answer"]
#
#  ADK busca la variable `root_agent` en este módulo.
# ─────────────────────────────────────────────────────────────────────────────

from google.adk.agents import SequentialAgent

from .sub_agents.write_query.agent import agente_write_query
from .sub_agents.execute_query.agent import agente_execute_query
from .sub_agents.answer_question.agent import agente_answer_question

root_agent = SequentialAgent(
    name="support_agent",
    description=(
        "Asistente de datos: responde preguntas en lenguaje natural sobre la base "
        "de datos Chinook traduciéndolas a SQL, ejecutándolas y explicando el "
        "resultado."
    ),
    # El ORDEN importa: cada sub-agente consume lo que dejó el anterior en el estado.
    sub_agents=[
        agente_write_query,
        agente_execute_query,
        agente_answer_question,
    ],
)
