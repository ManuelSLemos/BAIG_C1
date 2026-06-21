# ─────────────────────────────────────────────────────────────────────────────
#  HELPER DE BASE DE DATOS  (support_agent)
#
#  Acceso a la BD de ejemplo Chinook (SQLite) usando solo la librería estándar
#  `sqlite3` — no hace falta langchain. Dos utilidades:
#    - obtener_esquema():   devuelve el DDL (CREATE TABLE...) para que el modelo
#                           sepa qué tablas y columnas existen al escribir SQL.
#    - ejecutar_sql(...):   ejecuta una consulta de SOLO LECTURA y devuelve filas.
# ─────────────────────────────────────────────────────────────────────────────

import os
import re
import sqlite3

# Ruta absoluta a la BD, relativa a ESTE archivo (funciona ejecutes donde ejecutes).
RUTA_DB = os.path.join(os.path.dirname(__file__), "Chinook.db")

# Solo permitimos consultas de lectura. Cualquier verbo que modifique datos o
# esquema se rechaza. Es un control de seguridad real (no confiamos en que el
# modelo "se porte bien"): mínimo privilegio sobre la herramienta.
_PALABRAS_PROHIBIDAS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|PRAGMA)\b",
    re.IGNORECASE,
)


def _limpiar_consulta(consulta: str) -> str:
    """Quita vallas markdown (```sql ... ```) y espacios que el modelo suele añadir."""
    consulta = consulta.strip()
    consulta = re.sub(r"^```(?:sql)?", "", consulta, flags=re.IGNORECASE).strip()
    consulta = re.sub(r"```$", "", consulta).strip()
    return consulta.rstrip(";").strip()


def obtener_esquema() -> str:
    """Devuelve el DDL de todas las tablas para inyectarlo en el prompt del modelo."""
    with sqlite3.connect(RUTA_DB) as con:
        filas = con.execute(
            "SELECT sql FROM sqlite_master "
            "WHERE type='table' AND sql IS NOT NULL ORDER BY name"
        ).fetchall()
    return "\n\n".join(f[0] for f in filas)


def ejecutar_sql(consulta: str) -> dict:
    """Ejecuta una consulta SQL de SOLO LECTURA (SELECT) sobre la BD Chinook.

    Args:
        consulta: La sentencia SQL a ejecutar (debe ser un SELECT).

    Returns:
        dict con 'status' y, si todo va bien, 'columnas' y 'filas'; si no, 'mensaje'.
    """
    sql = _limpiar_consulta(consulta)

    # Guard de seguridad: solo SELECT (o WITH ... SELECT). Bloquea escrituras.
    if _PALABRAS_PROHIBIDAS.search(sql) or not re.match(r"(?is)^\s*(SELECT|WITH)\b", sql):
        return {
            "status": "error",
            "mensaje": "Solo se permiten consultas de lectura (SELECT). Consulta rechazada.",
        }

    try:
        with sqlite3.connect(RUTA_DB) as con:
            cur = con.execute(sql)
            columnas = [d[0] for d in cur.description] if cur.description else []
            filas = cur.fetchmany(50)  # límite defensivo: nunca volcamos toda la tabla
    except sqlite3.Error as e:
        return {"status": "error", "mensaje": f"Error de SQL: {e}"}

    return {
        "status": "ok",
        "consulta_ejecutada": sql,
        "columnas": columnas,
        "filas": [list(f) for f in filas],
        "num_filas": len(filas),
    }
