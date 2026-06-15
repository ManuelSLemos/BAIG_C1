# 🤖 FX-Jarvis — Agente de IA con Google ADK

> Proyecto educativo para aprender a construir un **agente de inteligencia artificial**
> usando el [**Google Agent Development Kit (ADK)**](https://google.github.io/adk-docs/),
> ejecutando un modelo de lenguaje **local** con [Ollama](https://ollama.com/) y
> todo orquestado con **Docker Compose**.

---

## 📚 Índice

1. [¿Qué vas a aprender?](#-qué-vas-a-aprender)
2. [Conceptos clave](#-conceptos-clave)
3. [Arquitectura del proyecto](#-arquitectura-del-proyecto)
4. [Estructura de carpetas](#-estructura-de-carpetas)
5. [Anatomía del agente (paso a paso)](#-anatomía-del-agente-paso-a-paso)
6. [Requisitos previos](#-requisitos-previos)
7. [Puesta en marcha](#-puesta-en-marcha)
8. [Hot reload: desarrollo en caliente](#-hot-reload-desarrollo-en-caliente)
9. [Ejercicios propuestos](#-ejercicios-propuestos)
10. [Glosario](#-glosario)

---

## 🎯 ¿Qué vas a aprender?

Al terminar este proyecto serás capaz de:

- Entender qué es un **agente de IA** y en qué se diferencia de una simple llamada a un modelo.
- Construir un agente con **Google ADK** definiendo su modelo, instrucciones, planificador y herramientas.
- Conectar un agente a un **modelo de lenguaje local** (LLM) servido por **Ollama**, sin depender de APIs de pago.
- Dotar al agente de **herramientas** (*tools*): funciones de Python que el modelo puede invocar.
- Empaquetar y ejecutar todo el sistema con **Docker** y **Docker Compose**.
- Trabajar con **recarga en caliente** (*hot reload*) para iterar sobre el código sin reconstruir contenedores.

---

## 🧠 Conceptos clave

| Concepto | Explicación sencilla |
|----------|----------------------|
| **LLM** (*Large Language Model*) | El "cerebro": un modelo entrenado para predecir y generar texto (aquí, `qwen3.5` servido por Ollama). |
| **Agente** | Un programa que usa un LLM para **razonar** y **decidir acciones**, no solo responder. Puede usar herramientas y planificar. |
| **ADK** (*Agent Development Kit*) | Framework de Google que facilita crear, ejecutar y depurar agentes. Aporta la interfaz web, el servidor y la lógica de orquestación. |
| **LiteLLM** | Capa de compatibilidad que permite a ADK hablar con **muchos proveedores de modelos** (OpenAI, Ollama, etc.) usando una misma interfaz. |
| **Tool** (*herramienta*) | Una función de Python que el agente puede **llamar** cuando lo necesita (ej.: consultar una base de datos, elegir un nombre al azar...). |
| **Planner** (*planificador*) | Componente que permite al agente **pensar antes de responder** (razonamiento explícito o *thinking*). |
| **Ollama** | Servidor que ejecuta modelos de lenguaje **en tu propia máquina**. |

> 💡 **Idea central:** un agente = `modelo (cerebro)` + `instrucciones (personalidad)` + `herramientas (manos)` + `planificador (capacidad de razonar)`.

---

## 🏗 Arquitectura del proyecto

El sistema se compone de **tres servicios** que se comunican entre sí dentro de una red de Docker:

```
                 ┌──────────────────────────────────────────────┐
                 │              Docker Compose                   │
                 │                                               │
   Navegador     │   ┌──────────┐        ┌──────────────┐        │
  (tú) :8000 ───────▶│   adk    │───────▶│    ollama    │        │
                 │   │ (agente) │  LLM   │ (modelo LLM) │        │
                 │   └──────────┘        └──────────────┘        │
                 │                              ▲                 │
   Navegador     │   ┌──────────┐               │                │
  (tú) :3013 ───────▶│  webui   │───────────────┘                │
                 │   │ (chat UI)│   (interfaz de chat opcional)   │
                 │   └──────────┘                                 │
                 └──────────────────────────────────────────────┘
```

| Servicio | Imagen / Build | Puerto | Función |
|----------|----------------|--------|---------|
| **ollama** | `ollama/ollama` | `11434` | Sirve el modelo de lenguaje local. Usa GPU NVIDIA si está disponible. |
| **adk** | Construido desde el `Dockerfile` | `8000` | Ejecuta **nuestro agente** y expone la interfaz web de desarrollo de ADK. |
| **webui** | `open-webui` | `3013` | Interfaz de chat alternativa para hablar directamente con Ollama. |

---

## 📁 Estructura de carpetas

```
fx-jarvis/
├── docker-compose.yml      # Orquesta los 3 servicios (ollama, adk, webui)
├── Dockerfile              # Receta para construir la imagen del agente
├── pyproject.toml          # Dependencias del proyecto (gestionadas con uv)
├── uv.lock                 # Versiones exactas de las dependencias (reproducibilidad)
├── .python-version         # Versión de Python (3.12)
├── main.py                 # Punto de entrada de ejemplo (no usado por el agente)
└── jarvis/                 # 📦 Paquete del agente
    ├── __init__.py         # Expone el módulo agent (ADK lo descubre aquí)
    ├── agent.py            # ⭐ Definición del agente (root_agent)
    ├── instructions.py     # System prompt: las instrucciones / personalidad
    ├── tools.py            # Herramientas que el agente puede usar
    └── .env                # Variables de entorno (a partir de .env.sample)
```

> 🔎 **Convención de ADK:** ADK busca, dentro del directorio que le indicas, subcarpetas
> que sean *paquetes de Python* exponiendo una variable `root_agent`. Por eso el agente
> vive en la carpeta `jarvis/` y el `__init__.py` importa `agent`.

---

## 🔬 Anatomía del agente (paso a paso)

El corazón del proyecto está en `jarvis/agent.py`. Vamos a diseccionarlo:

```python
from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.planners import BuiltInPlanner
from google.genai import types

from .instructions import SYSTEM_PROMPT
from .tools import choose_random_name

# 1️⃣ Configuración del "pensamiento" del modelo
thinking_config = types.ThinkingConfig(
    include_thoughts=True,    # El modelo expone su razonamiento
    thinking_budget=256       # Límite de "tokens de pensamiento"
)

# 2️⃣ El planificador usa esa configuración para razonar antes de responder
planner = BuiltInPlanner(
    thinking_config=thinking_config
)

# 3️⃣ Definición del agente principal
root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3.5:0.8b"),  # 🧠 El modelo (vía Ollama)
    name='jarvis',                                     # Nombre del agente
    description='A helpful assistant for user questions.',
    instruction=SYSTEM_PROMPT,                         # 📜 Sus instrucciones
    planner=planner,                                   # 🤔 Su capacidad de razonar
    tools=[choose_random_name],                        # 🔧 Sus herramientas
)
```

**Las cuatro piezas del agente:**

1. **`model`** — Indica *qué* modelo usar. `ollama_chat/qwen3.5:0.8b` le dice a LiteLLM:
   "usa el modelo `qwen3.5:0.8b` a través de Ollama".
2. **`instruction`** — El *system prompt* (`jarvis/instructions.py`): define cómo debe
   comportarse el agente. Cambiarlo cambia la "personalidad".
3. **`planner`** — Permite que el modelo **razone explícitamente** antes de contestar.
4. **`tools`** — Lista de funciones de Python que el agente puede invocar. Aquí incluimos
   `choose_random_name`, definida en `jarvis/tools.py`:

```python
def choose_random_name():
    """Choose a random name from a predefined list."""
    import random
    names = ["Jarvis", "Friday", "Vision", "Cortana", "HAL 9000", "TARS", "KITT", ...]
    return random.choice(names)
```

> 🧩 **¿Cómo sabe el modelo cuándo usar una herramienta?** ADK envía al LLM la *firma* y el
> *docstring* de cada función. El modelo decide, según la conversación, si llamarla. Por eso es
> **fundamental escribir buenos docstrings**: son la "documentación" que lee el modelo.

---

## ✅ Requisitos previos

- [Docker](https://docs.docker.com/get-docker/) y [Docker Compose](https://docs.docker.com/compose/).
- (Opcional pero recomendado) GPU **NVIDIA** con el *NVIDIA Container Toolkit* instalado,
  para acelerar el modelo. Sin GPU, funcionará en CPU (más lento).
- Conexión a internet la primera vez (para descargar imágenes y el modelo).

---

## 🚀 Puesta en marcha

### 1. Prepara las variables de entorno

```bash
cp jarvis/.env.sample jarvis/.env
```

El archivo `.env` indica al agente dónde encontrar Ollama:

```env
OLLAMA_API_BASE="http://ollama:11434"
```

> ℹ️ Usamos `ollama` (no `localhost`) porque, dentro de la red de Docker, cada servicio se
> referencia por **el nombre del servicio**.

### 2. Levanta los servicios

```bash
docker compose up --build
```

Esto:
- Construye la imagen del agente desde el `Dockerfile`.
- Arranca `ollama`, `adk` y `webui`.

### 3. Descarga el modelo en Ollama

La primera vez, el modelo no existe todavía. Descárgalo:

```bash
docker compose exec ollama ollama pull qwen3.5:0.8b
```

### 4. Abre la interfaz

- **Interfaz de desarrollo de ADK** (para probar el agente): <http://localhost:8000>
- **Open WebUI** (chat directo con Ollama): <http://localhost:3013>

---

## 🔥 Hot reload: desarrollo en caliente

Este proyecto está configurado para que **los cambios en el código del agente se apliquen
al instante**, sin reconstruir la imagen. Dos piezas lo hacen posible:

**1. En el `Dockerfile`,** el agente se arranca con el flag `--reload_agents`:

```dockerfile
CMD ["adk", "web", "--host", "0.0.0.0", "--port", "8000", "--reload_agents", "."]
```

**2. En `docker-compose.yml`,** montamos el código del host dentro del contenedor:

```yaml
volumes:
  - .:/app          # Tu código local se ve dentro del contenedor
  - /app/.venv      # ⚠️ Protege el entorno virtual construido en la imagen
```

> ⚠️ **¿Por qué el segundo volumen `/app/.venv`?** El primer volumen (`.:/app`) "tapa" todo
> lo que hay en `/app`, **incluido el `.venv`** instalado durante el build. El volumen anónimo
> `/app/.venv` lo "rescata" para que el entorno virtual del contenedor siga existiendo.

**Flujo de trabajo:**

1. Edita `jarvis/agent.py`, `jarvis/instructions.py` o `jarvis/tools.py`.
2. Guarda. ADK detecta el cambio y **recarga el agente automáticamente**.
3. Refresca <http://localhost:8000> y prueba.

> 📌 **Excepción:** si cambias dependencias en `pyproject.toml`, sí debes reconstruir:
> `docker compose build adk`.

---

## 🧪 Ejercicios propuestos

Para afianzar lo aprendido, intenta:

1. **Cambia la personalidad** del agente editando `jarvis/instructions.py`
   (ej.: que responda como un pirata 🏴‍☠️).
2. **Crea una nueva herramienta** en `jarvis/tools.py` (ej.: una que devuelva la hora actual)
   y añádela a la lista `tools=[...]` del agente. Observa cómo el modelo decide usarla.
3. **Prueba otro modelo** de Ollama cambiando el string en `LiteLlm(model="...")`
   (recuerda hacer `ollama pull` del nuevo modelo).
4. **Ajusta el planificador**: sube o baja el `thinking_budget` y observa cómo cambia el
   razonamiento del agente.
5. **Escribe un docstring deliberadamente malo** en una herramienta y comprueba cómo afecta
   a la capacidad del modelo de usarla correctamente.

---

## 📖 Glosario

- **Token:** unidad mínima de texto que procesa un LLM (≈ una sílaba o palabra corta).
- **System prompt:** instrucción inicial que fija el comportamiento del agente.
- **Bind mount:** volumen de Docker que enlaza una carpeta del host con una del contenedor.
- **Build:** proceso de construir una imagen de Docker a partir de un `Dockerfile`.
- **uv:** gestor de paquetes y entornos de Python, rápido, usado para instalar las dependencias.

---

### 📝 Notas finales

Este proyecto es un **esqueleto educativo**: deliberadamente sencillo para que puedas leerlo
entero y entender cada pieza. A partir de aquí, las posibilidades (memoria, múltiples agentes,
herramientas externas, RAG...) son enormes.

¡Feliz aprendizaje! 🚀
