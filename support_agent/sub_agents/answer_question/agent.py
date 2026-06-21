# ─────────────────────────────────────────────────────────────────────────────
#  SUB-AGENTE 3/3 — answer_question
#
#  Redacta la respuesta final en lenguaje natural a partir de la pregunta, la
#  consulta SQL y el resultado. Equivale al nodo `answer_question` de LangGraph.
#
#  Lee del estado la consulta {query} y el resultado {result} que dejaron los
#  sub-agentes anteriores.
# ─────────────────────────────────────────────────────────────────────────────

from google.adk.agents import LlmAgent

from ...config import MODELO

agente_answer_question = LlmAgent(
    name="answer_question",
    model=MODELO,
    description="Redacta la respuesta final en lenguaje natural a partir del resultado SQL.",
    instruction="""\
Responde a la pregunta del usuario en español, de forma clara y concisa, usando
el resultado de la consulta SQL.

Consulta SQL ejecutada:
{query}

Resultado de la consulta:
{result}

Si el resultado indica un error o viene vacío, explícaselo al usuario con
naturalidad en lugar de inventar datos.
""",
    # La respuesta final se guarda en state["answer"].
    output_key="answer",
)
