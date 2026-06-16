# 🤖 FX-Jarvis — Agente de IA con Google ADK

> Proyecto educativo para aprender a construir un **agente de inteligencia artificial**
> usando el [**Google Agent Development Kit (ADK)**](https://google.github.io/adk-docs/),
> ejecutando un modelo de lenguaje **local** con [Ollama](https://ollama.com/), con
> **memoria/personalidad en archivos markdown** y una **base de datos vectorial**
> ([Qdrant](https://qdrant.tech/)), todo orquestado con **Docker Compose**.

---

## 📚 Índice

1. [¿Qué vas a aprender?](#-qué-vas-a-aprender)
2. [Conceptos clave](#-conceptos-clave)
3. [Arquitectura del proyecto](#-arquitectura-del-proyecto)
4. [Estructura de carpetas](#-estructura-de-carpetas)
5. [Anatomía del agente (paso a paso)](#-anatomía-del-agente-paso-a-paso)
6. [Personalidad y memoria: los archivos markdown](#-personalidad-y-memoria-los-archivos-markdown)
7. [Las herramientas de Qdrant](#-las-herramientas-de-qdrant)
8. [Requisitos previos](#-requisitos-previos)
9. [Puesta en marcha](#-puesta-en-marcha)
10. [Hot reload: desarrollo en caliente](#-hot-reload-desarrollo-en-caliente)
11. [Ejercicios propuestos](#-ejercicios-propuestos)
12. [Glosario](#-glosario)

---

## 🎯 ¿Qué vas a aprender?

Al terminar este proyecto serás capaz de:

- Entender qué es un **agente de IA** y en qué se diferencia de una simple llamada a un modelo.
- Construir un agente con **Google ADK** definiendo su modelo, instrucciones, planificador y herramientas.
- Conectar un agente a un **modelo de lenguaje local** (LLM) servido por **Ollama**, sin depender de APIs de pago.
- Dotar al agente de **herramientas** (*tools*): funciones de Python que el modelo puede invocar.
- Separar la **personalidad** (`SOULS.md`) y la **memoria** (`MEMORY.md`) del agente en archivos markdown, y
  entender la diferencia entre instrucción **estática** (cacheable) y **dinámica** (recarga en caliente).
- Conectar el agente a una **base de datos vectorial** (Qdrant) y darle herramientas para consultarla y gestionarla.
- Empaquetar y ejecutar todo el sistema con **Docker** y **Docker Compose**.
- Trabajar con **recarga en caliente** (*hot reload*) para iterar sobre el código sin reconstruir contenedores.

---

## 🧠 Conceptos clave

| Concepto | Explicación sencilla |
|----------|----------------------|
| **LLM** (*Large Language Model*) | El "cerebro": un modelo entrenado para predecir y generar texto (aquí, `qwen3:0.6b` servido por Ollama). |
| **Agente** | Un programa que usa un LLM para **razonar** y **decidir acciones**, no solo responder. Puede usar herramientas y planificar. |
| **ADK** (*Agent Development Kit*) | Framework de Google que facilita crear, ejecutar y depurar agentes. Aporta la interfaz web, el servidor y la lógica de orquestación. |
| **LiteLLM** | Capa de compatibilidad que permite a ADK hablar con **muchos proveedores de modelos** (OpenAI, Ollama, etc.) usando una misma interfaz. |
| **Tool** (*herramienta*) | Una función de Python que el agente puede **llamar** cuando lo necesita (ej.: listar colecciones de Qdrant, elegir un nombre al azar...). |
| **Planner** (*planificador*) | Componente que permite al agente **pensar antes de responder** (razonamiento explícito o *thinking*). |
| **Ollama** | Servidor que ejecuta modelos de lenguaje **en tu propia máquina**. |
| **Base de datos vectorial** | Almacén especializado en **vectores** (listas de números) que permite buscar por *similitud*, no por coincidencia exacta. Aquí: **Qdrant**. |
| **Embedding** | Representación numérica (vector) de un texto/imagen. Textos parecidos → vectores cercanos. |
| **Instrucción estática vs dinámica** | La **estática** no cambia y se puede cachear (mejor rendimiento); la **dinámica** se recalcula en cada turno (permite recarga en caliente). |

> 💡 **Idea central:** un agente = `modelo (cerebro)` + `instrucciones (personalidad + memoria)` + `herramientas (manos)` + `planificador (capacidad de razonar)`.

---

## 🏗 Arquitectura del proyecto

El sistema se compone de **cuatro servicios** que se comunican dentro de una red de Docker:

```
              ┌──────────────────────────────────────────────────────┐
              │                   Docker Compose                      │
              │                                                       │
 Navegador    │   ┌──────────┐   LLM    ┌──────────────┐             │
(tú) :8000 ──────▶│   adk    │─────────▶│    ollama    │             │
              │   │ (agente) │          │ (modelo LLM) │             │
              │   └────┬─────┘          └──────────────┘             │
              │        │ vectores              ▲                      │
              │        ▼                        │                     │
              │   ┌──────────┐            ┌─────┴────┐                │
              │   │  qdrant  │            │  webui   │◀── :3013 (tú)  │
              │   │ (vectorDB)│           │ (chat UI)│                │
              │   └──────────┘            └──────────┘                │
              └──────────────────────────────────────────────────────┘
```

| Servicio | Imagen / Build | Puerto | Función |
|----------|----------------|--------|---------|
| **ollama** | `ollama/ollama` | `11434` | Sirve el modelo de lenguaje local. Usa GPU NVIDIA si está disponible. |
| **adk** | Construido desde el `Dockerfile` | `8000` | Ejecuta **nuestro agente** y expone la interfaz web de desarrollo de ADK. |
| **qdrant** | `qdrant/qdrant` | `6333` (REST/UI), `6334` (gRPC) | **Base de datos vectorial.** Guarda colecciones de vectores y permite búsquedas por similitud. |
| **webui** | `open-webui` | `3013` | Interfaz de chat alternativa para hablar directamente con Ollama. |

> 🔢 **¿Por qué dos versiones (cliente y servidor) de Qdrant?** Hay **dos piezas distintas**:
> el **servidor** Qdrant (el contenedor `qdrant/qdrant:vX.Y.Z` de `docker-compose.yml`) y la **librería
> cliente** de Python (`qdrant-client` en `pyproject.toml`). Conviene que coincidan en *major.minor*;
> si se separan mucho, el cliente lanza un *warning* de incompatibilidad. En este proyecto ambos van por la 1.18.

---

## 📁 Estructura de carpetas

```
fx-jarvis/
├── docker-compose.yml      # Orquesta los 4 servicios (ollama, adk, qdrant, webui)
├── Dockerfile              # Receta para construir la imagen del agente
├── pyproject.toml          # Dependencias del proyecto (gestionadas con uv)
├── uv.lock                 # Versiones exactas de las dependencias (reproducibilidad)
├── .python-version         # Versión de Python (3.12)
├── main.py                 # Punto de entrada de ejemplo (no usado por el agente)
└── jarvis/                 # 📦 Paquete del agente
    ├── __init__.py         # Expone el módulo agent (ADK lo descubre aquí)
    ├── agent.py            # ⭐ Definición del agente (root_agent)
    ├── instructions.py     # Prompt base mínimo (punto de partida de las instrucciones)
    ├── context_loader.py   # 🧩 Combina el prompt base + los .md (estático y dinámico)
    ├── vector_store.py     # 🔌 Conexión (cacheada) al servidor Qdrant
    ├── context/            # 📝 Personalidad y memoria en markdown
    │   ├── SOULS.md        #   → personalidad/valores (estático, cacheable)
    │   └── MEMORY.md       #   → hechos persistentes (dinámico, recarga en caliente)
    ├── tools/              # 🔧 Paquete de herramientas del agente
    │   ├── __init__.py     #   → reexporta todo y define la lista QDRANT_TOOLS
    │   ├── qdrant.py       #   → herramientas sobre la base vectorial Qdrant
    │   └── misc.py         #   → herramientas varias (ej.: choose_random_name)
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

from .context_loader import build_static_instruction, instruction_provider
from .tools import QDRANT_TOOLS, choose_random_name

# 1️⃣ Configuración del "pensamiento" del modelo
thinking_config = types.ThinkingConfig(
    include_thoughts=True,    # El modelo expone su razonamiento
    thinking_budget=1024      # Límite de "tokens de pensamiento"
)

# 2️⃣ El planificador usa esa configuración para razonar antes de responder
planner = BuiltInPlanner(thinking_config=thinking_config)

# 3️⃣ Definición del agente principal
root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:0.6b"),    # 🧠 El modelo (vía Ollama)
    name="jarvis",
    description="A helpful assistant for user questions.",
    static_instruction=build_static_instruction(),     # 📜 Estable: prompt base + SOULS.md
    instruction=instruction_provider,                   # 🔄 Dinámica: MEMORY.md (hot reload)
    planner=planner,                                    # 🤔 Su capacidad de razonar
    tools=[choose_random_name, *QDRANT_TOOLS],          # 🔧 Sus herramientas
)
```

**Las piezas del agente:**

1. **`model`** — Indica *qué* modelo usar. `ollama_chat/qwen3:0.6b` le dice a LiteLLM:
   "usa el modelo `qwen3:0.6b` a través de Ollama".
2. **`static_instruction`** — La parte **estable** de las instrucciones (prompt base + personalidad).
   Se construye una vez al arrancar y ADK la envía literal al inicio de cada petición, por lo que
   **se puede cachear** → mejor rendimiento. Cambiarla requiere **reiniciar**.
3. **`instruction`** — Aquí pasamos una **función** (un *InstructionProvider*), no un texto. ADK la
   llama en **cada turno**, así que su contenido (la memoria) **se recarga en caliente**.
4. **`planner`** — Permite que el modelo **razone explícitamente** antes de contestar.
5. **`tools`** — Lista de funciones que el agente puede invocar. El `*QDRANT_TOOLS` "desempaqueta"
   la lista de herramientas de Qdrant para añadirlas una a una.

> 🧩 **¿Cómo sabe el modelo cuándo usar una herramienta?** ADK envía al LLM la *firma* y el
> *docstring* de cada función. El modelo decide, según la conversación, si llamarla. Por eso es
> **fundamental escribir buenos docstrings**: son la "documentación" que lee el modelo.

> ⚙️ **¿Por qué separar estático y dinámico?** Si TODA la instrucción fuera dinámica (una función),
> ADK no podría cachearla y avisaría de un problema de rendimiento. Poniendo lo que no cambia en
> `static_instruction` y solo lo volátil (la memoria) en `instruction`, conseguimos lo mejor de
> ambos mundos: caché para lo estable + recarga en caliente para lo que cambia.

---

## 📝 Personalidad y memoria: los archivos markdown

En lugar de meter un *system prompt* gigante en el código, este proyecto separa el contexto del
agente en archivos markdown fáciles de editar, dentro de `jarvis/context/`:

| Archivo | Contenido | ¿Cómo se carga? | ¿Recarga en caliente? |
|---------|-----------|------------------|------------------------|
| `SOULS.md` | Personalidad, valores, tono de voz | `static_instruction` | ❌ No (requiere reiniciar) |
| `MEMORY.md` | Hechos y preferencias persistentes | `instruction` (provider) | ✅ Sí |

El módulo `jarvis/context_loader.py` es quien los **combina con el prompt base** sin sustituirlo:

```python
# Estos dos listados deciden qué archivo va a cada "nivel":
STATIC_FILES  = ["SOULS.md"]    # estable + cacheable
DYNAMIC_FILES = ["MEMORY.md"]   # recarga en caliente
```

- `build_static_instruction()` → `SYSTEM_PROMPT` (de `instructions.py`) **+** `SOULS.md`.
- `instruction_provider()` → solo `MEMORY.md`, releído en cada invocación.

> 💡 **Para el alumno:** edita `context/SOULS.md` para cambiar la personalidad (necesitarás reiniciar
> el contenedor `adk`), o `context/MEMORY.md` para añadir datos que el agente debe recordar
> (¡estos se aplican al instante, sin reiniciar!). Si añades un `.md` nuevo, solo tienes que listarlo
> en `STATIC_FILES` o `DYNAMIC_FILES`.

---

## 🧰 Las herramientas de Qdrant

Las herramientas viven en el paquete `jarvis/tools/`. Las relacionadas con la base vectorial están
en `tools/qdrant.py` y se agrupan en la lista `QDRANT_TOOLS` (en `tools/__init__.py`), que el agente
recibe en su parámetro `tools`.

Todas usan la conexión **cacheada** de `vector_store.get_client()` y devuelven **datos serializables**
(diccionarios/listas), capturando los errores como `{"error": ...}` en vez de lanzar excepciones —así
una llamada fallida nunca rompe el bucle del agente.

| Herramienta | Qué hace |
|-------------|----------|
| `list_collections` | Lista los nombres de todas las colecciones |
| `collection_exists` | Comprueba si una colección existe |
| `get_collection_info` | Configuración + estadísticas (tamaño de vector, métrica, nº de puntos) |
| `count_points` | Cuenta los puntos de una colección |
| `create_collection` | Crea una colección (tamaño de vector + métrica de distancia) |
| `delete_collection` | Borra una colección (¡irreversible!) |
| `list_points` | Inspecciona puntos (id + payload) sin búsqueda vectorial |
| `get_point` | Recupera un punto por su id |
| `search_points` | Búsqueda por similitud a partir de un vector de consulta |

> 🔌 **Conexión:** `vector_store.py` lee la variable de entorno `QDRANT_URL` (la define
> `docker-compose.yml` como `http://qdrant:6333`) y, si no existe, usa `http://localhost:6333`
> para desarrollo local fuera de Docker.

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

> ℹ️ Usamos `ollama` y `qdrant` (no `localhost`) porque, dentro de la red de Docker, cada servicio
> se referencia por **el nombre del servicio**. La URL de Qdrant (`QDRANT_URL`) ya viene definida en
> `docker-compose.yml`, así que no hace falta tocarla.

### 2. Levanta los servicios

```bash
docker compose up --build
```

Esto:
- Construye la imagen del agente desde el `Dockerfile`.
- Arranca `ollama`, `adk`, `qdrant` y `webui`.

### 3. Descarga el modelo en Ollama

La primera vez, el modelo no existe todavía. Descárgalo:

```bash
docker compose exec ollama ollama pull qwen3:0.6b
```

### 4. Abre las interfaces

- **Interfaz de desarrollo de ADK** (para probar el agente): <http://localhost:8000>
- **Dashboard de Qdrant** (ver colecciones y puntos): <http://localhost:6333/dashboard>
- **Open WebUI** (chat directo con Ollama): <http://localhost:3013>

> 🧪 **Prueba rápida:** en la interfaz de ADK, pídele al agente *"¿qué colecciones hay en la base de
> datos vectorial?"*. Verás cómo **razona**, **llama a la herramienta** `list_collections` y responde
> con el resultado. (Al principio la base estará vacía: crea una con `create_collection`.)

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

**Qué se recarga y qué no:**

| Cambias... | ¿Se aplica al instante? |
|------------|--------------------------|
| `jarvis/agent.py`, `tools/`, `instructions.py`, `SOULS.md` | ✅ Sí — ADK recarga el código del agente. |
| `jarvis/context/MEMORY.md` | ✅ Sí — se relee en cada turno (es la instrucción dinámica). |
| Dependencias en `pyproject.toml` | ❌ No — reconstruye: `docker compose build adk`. |

> 📌 Nota: aunque `SOULS.md` va en la instrucción *estática* (cacheable), `--reload_agents` reinicia
> el agente al detectar cambios de código, así que en la práctica también verás reflejados sus cambios.

---

## 🧪 Ejercicios propuestos

Para afianzar lo aprendido, intenta:

1. **Cambia la personalidad** del agente editando `jarvis/context/SOULS.md`
   (ej.: que responda como un pirata 🏴‍☠️).
2. **Añade un recuerdo** en `jarvis/context/MEMORY.md` (ej.: tu nombre y tu idioma preferido) y
   comprueba que el agente lo usa **sin reiniciar**.
3. **Crea una nueva herramienta** en `jarvis/tools/misc.py` (ej.: una que devuelva la hora actual)
   y añádela a la lista `tools=[...]` del agente. Observa cómo el modelo decide usarla.
4. **Usa las herramientas de Qdrant desde el chat**: pide al agente crear una colección, listar las
   colecciones y luego borrarla. Verifícalo en el dashboard de Qdrant.
5. **Prueba otro modelo** de Ollama cambiando el string en `LiteLlm(model="...")`
   (recuerda hacer `ollama pull` del nuevo modelo).
6. **Ajusta el planificador**: sube o baja el `thinking_budget` y observa cómo cambia el
   razonamiento del agente.
7. **Escribe un docstring deliberadamente malo** en una herramienta de `tools/qdrant.py` y comprueba
   cómo afecta a la capacidad del modelo de usarla correctamente.

---

## 📖 Glosario

- **Token:** unidad mínima de texto que procesa un LLM (≈ una sílaba o palabra corta).
- **System prompt:** instrucción inicial que fija el comportamiento del agente.
- **InstructionProvider:** función que ADK llama en cada turno para generar la instrucción dinámica.
- **Embedding:** vector de números que representa un texto/imagen; textos parecidos → vectores cercanos.
- **Colección (Qdrant):** conjunto de vectores (con su *payload*) sobre el que se hacen búsquedas.
- **Payload:** metadatos asociados a un vector (ej.: el texto original, una etiqueta, una URL).
- **Métrica de distancia:** cómo se mide la "cercanía" entre vectores (Cosine, Dot, Euclid, Manhattan).
- **Bind mount:** volumen de Docker que enlaza una carpeta del host con una del contenedor.
- **Build:** proceso de construir una imagen de Docker a partir de un `Dockerfile`.
- **uv:** gestor de paquetes y entornos de Python, rápido, usado para instalar las dependencias.

---

### 📝 Notas finales

Este proyecto es un **esqueleto educativo**: deliberadamente sencillo para que puedas leerlo
entero y entender cada pieza. Ya tienes lo esencial —modelo local, personalidad y memoria en
markdown, y una base de datos vectorial con sus herramientas—; a partir de aquí, las posibilidades
(RAG completo con *embeddings*, múltiples agentes, herramientas externas...) son enormes.

¡Feliz aprendizaje! 🚀
