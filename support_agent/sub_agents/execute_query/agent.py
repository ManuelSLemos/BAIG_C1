# ─────────────────────────────────────────────────────────────────────────────
#  SUB-AGENTE 2/3 — execute_query
#
#  Ejecuta la consulta SQL que generó el sub-agente anterior. Equivale al nodo
#  `execute_query` del grafo LangGraph (allí había un "interrupt" para aprobación
#  humana antes de ejecutar; aquí el control de seguridad es el guard de SOLO
#  LECTURA dentro de la herramienta `ejecutar_sql`).
#
#  Lee la consulta del estado con la plantilla {query} (la dejó write_query) y la
#  pasa a la herramienta. El resultado se guarda en state["result"].
# ─────────────────────────────────────────────────────────────────────────────

from google.adk.agents import LlmAgent

from ...db import ejecutar_sql
from ...config import MODELO

agente_execute_query = LlmAgent(
    name="execute_query",
    model=MODELO,
    description="Ejecuta la consulta SQL generada y devuelve las filas.",
    instruction="""\
Tu única tarea es EJECUTAR una consulta SQL ya escrita. Llama a la herramienta
`ejecutar_sql` pasando EXACTAMENTE esta consulta, sin cambiarla:

{query}

Después de llamar a la herramienta, responde únicamente con el resultado que
devuelva (las filas), sin añadir explicaciones.
""",
    tools=[ejecutar_sql],
    # El resultado (la salida del agente) se guarda en state["result"].
    output_key="result",
)
