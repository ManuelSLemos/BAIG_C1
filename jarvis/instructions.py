# Prompt base del agente: la instrucción mínima e inmutable.
#
# Es solo el PUNTO DE PARTIDA. context_loader.py lo combina con los archivos
# markdown de la carpeta context/ (SOULS.md, MEMORY.md) para formar la
# instrucción final. Aquí dejamos algo genérico a propósito; la personalidad
# concreta vive en context/SOULS.md, que es más fácil de editar para el alumno.
SYSTEM_PROMPT = """
You are a helpful assistant.
"""
