# ─────────────────────────────────────────────────────────────────────────────
#  SUB-AGENTE 1/3 — write_query
#
#  Traduce la pregunta del usuario (lenguaje natural) a una consulta SQL.
#  Equivale al nodo `write_query` del grafo LangGraph original.
#
#  El esquema de la BD se inyecta en la instrucción para que el modelo sepa qué
#  tablas y columnas existen. Su salida (el SQL) se guarda en el estado de la
#  sesión bajo la clave "query" gracias a `output_key`, para que el siguiente
#  sub-agente la pueda leer.
# ─────────────────────────────────────────────────────────────────────────────

from google.adk.agents import LlmAgent

from ...db import obtener_esquema
from ...config import MODELO

# El esquema se calcula UNA vez al importar (es estable mientras no cambie la BD).
_ESQUEMA = obtener_esquema()

agente_write_query = LlmAgent(
    name="write_query",
    model=MODELO,
    description="Convierte la pregunta del usuario en una consulta SQL para SQLite.",
    instruction=f"""\
Eres un experto en SQL para SQLite. A partir de la pregunta del usuario, escribe
UNA consulta SQL sintácticamente correcta que la responda.

Reglas:
- Devuelve SOLO la consulta SQL, sin explicaciones y sin vallas markdown (nada de ```).
- Usa únicamente las tablas y columnas que aparecen en el esquema de abajo. No
  inventes nombres de tablas ni de columnas.
- Salvo que el usuario pida otra cosa, limita el resultado a 5 filas (LIMIT 5) y
  selecciona solo las columnas relevantes (nunca SELECT *).
- Es una consulta de SOLO LECTURA: empieza siempre por SELECT (o WITH ... SELECT).

Esquema de la base de datos (dialecto SQLite):
{_ESQUEMA}
""",
    # La respuesta del modelo (el SQL) se guarda en state["query"].
    output_key="query",
)
