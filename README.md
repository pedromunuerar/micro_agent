# micro_agent

[English](#english) | [Español](#español)

---

## English

**micro_agent** is a very lightweight coding agent written in Python with no external dependencies. It uses a local LLM (Ollama or llama.cpp) to implement what you ask for inside your git repository. It is designed for small models, such as `qwen2.5-coder:7b`, so the whole design is built around keeping the context as small as possible.

### Requirements

- Python 3
- A git repository with at least one commit, on the `main` branch
- A local LLM server:
  - [Ollama](https://ollama.com) at `http://localhost:11434` (default), or
  - [llama.cpp](https://github.com/ggerganov/llama.cpp) server at `http://localhost:8080`

Configure the provider, URLs and model in [config.py](config.py).

### Usage

From the root of the repository you want to work on:

```bash
python /path/to/micro_agent/main.py
```

The agent asks for the objective and guides you through the process.

### How it works

1. **Sandbox branch**: creates the `agent-sandbox-session` branch so `main` is never touched directly.
2. **Phase 1, planning** ([agent_planner.py](agent_planner.py)):
   - The LLM receives the project tree and can only *read*: `read_file` and `list_dir_contents`.
   - It iterates up to 10 times and finishes with `finish_planning`, which writes a `plan.md` checklist (`- [ ] Step 1...`).
   - You can review or edit `plan.md` before continuing.
3. **Phase 2, execution** ([agent_executor.py](agent_executor.py)):
   - Takes the first unchecked step from `plan.md`, and the LLM solves it using `read_file`, `patch_file` (search and replace) or `write_file`.
   - When the LLM calls `finish_step`, the step is marked `[x]` and **one commit per step** is created.
   - Then the context is **flushed**: each step starts from scratch, with only the project tree and the step text. Each step has a maximum of 8 attempts.
4. **Wrap-up**: asks whether to merge into `main`, discard everything (rollback), or stay on the branch for review. If something fails or you press Ctrl+C, it offers or performs a rollback.

### Key ideas

- **Ultra-light context**: no conversation history is kept. Each LLM call only includes the objective and the last observation (the result of the last tool), so it fits in small models with short context windows.
- **JSON-based tools**: the LLM responds only with `{"tool": ..., "arguments": ...}`. It does not rely on native *function calling*, so it works with any model. Temperature is set to 0.1 for stable output.
- **Git as a safety net**: everything happens on a separate branch, with one commit per step, so it is easy to review or undo.
- **Plan and execute separately**: first it thinks without touching anything, then it executes atomic tasks one by one.

### Modules

| File | Role |
|---|---|
| [main.py](main.py) | Orchestrates the full flow and interacts with the user |
| [config.py](config.py) | LLM provider, URLs, model and `FILE_LIMIT` (with more than 15 files, the tree only shows folders) |
| [llm_client.py](llm_client.py) | Ollama and llama.cpp (ChatML format) clients behind a common interface |
| [agent_planner.py](agent_planner.py) | Planning loop, writes `plan.md` |
| [agent_executor.py](agent_executor.py) | Step-by-step execution loop, with commits |
| [system_tools.py](system_tools.py) | Read, write and patch files, and generate the project tree |
| [git_manager.py](git_manager.py) | Create branch, commit, merge and rollback |

### Known limitations

- The target branch name `main` is hardcoded.
- At startup it runs `git stash` without warning and never restores it, so uncommitted changes stay in the stash.
- File paths are not validated, so the LLM could write outside the project.
- If the LLM server is down, the error text is treated as a model response. The agent then uses up all its attempts without clearly showing what went wrong.

---

## Español

**micro_agent** es un agente de programación muy ligero, escrito en Python sin dependencias externas. Usa un LLM local (Ollama o llama.cpp) para implementar en tu repositorio git lo que le pidas. Está pensado para modelos pequeños, como `qwen2.5-coder:7b`, y por eso todo el diseño gira en torno a mantener el contexto mínimo.

### Requisitos

- Python 3
- Un repositorio git con al menos un commit, en la rama `main`
- Un servidor LLM local:
  - [Ollama](https://ollama.com) en `http://localhost:11434` (por defecto), o
  - servidor de [llama.cpp](https://github.com/ggerganov/llama.cpp) en `http://localhost:8080`

El proveedor, las URLs y el modelo se configuran en [config.py](config.py).

### Uso

Desde la raíz del repositorio en el que quieres trabajar:

```bash
python /ruta/a/micro_agent/main.py
```

El agente pregunta el objetivo y te guía durante el proceso.

### Cómo funciona

1. **Rama de pruebas**: crea la rama `agent-sandbox-session` para no tocar `main` directamente.
2. **Fase 1, planificación** ([agent_planner.py](agent_planner.py)):
   - El LLM recibe el árbol del proyecto y solo puede *leer*: `read_file` y `list_dir_contents`.
   - Itera hasta 10 veces y termina con `finish_planning`, que escribe un `plan.md` con una checklist (`- [ ] Paso 1...`).
   - Puedes revisar o editar `plan.md` antes de seguir.
3. **Fase 2, ejecución** ([agent_executor.py](agent_executor.py)):
   - Toma el primer paso sin marcar de `plan.md` y el LLM lo resuelve con `read_file`, `patch_file` (buscar y reemplazar) o `write_file`.
   - Cuando el LLM llama a `finish_step`, el paso se marca `[x]` y se hace **un commit por paso**.
   - Después **borra el contexto** ("context flush"): cada paso empieza de cero, solo con el árbol del proyecto y el texto del paso. Cada paso tiene un máximo de 8 intentos.
4. **Cierre**: pregunta si quieres hacer merge a `main`, descartarlo todo (rollback) o quedarte en la rama para revisar. Si algo falla o pulsas Ctrl+C, ofrece o hace rollback.

### Ideas clave

- **Contexto ultraligero**: no guarda historial de conversación. En cada llamada al LLM solo van el objetivo y la última observación (el resultado de la última herramienta), así cabe en modelos pequeños con poca ventana de contexto.
- **Herramientas por JSON**: el LLM responde solo con `{"tool": ..., "arguments": ...}`. No usa *function calling* nativo, así que funciona con cualquier modelo. Usa temperatura 0.1 para que la salida sea estable.
- **Git como red de seguridad**: todo pasa en una rama aparte, con un commit por paso, así que es fácil revisar o deshacer.
- **Planificar y ejecutar por separado**: primero piensa sin tocar nada y luego ejecuta tareas atómicas, una a una.

### Módulos

| Archivo | Rol |
|---|---|
| [main.py](main.py) | Orquesta el flujo completo e interactúa con el usuario |
| [config.py](config.py) | Proveedor LLM, URLs, modelo y `FILE_LIMIT` (si hay más de 15 archivos, el árbol solo muestra carpetas) |
| [llm_client.py](llm_client.py) | Clientes de Ollama y llama.cpp (formato ChatML) detrás de una interfaz común |
| [agent_planner.py](agent_planner.py) | Bucle de planificación, escribe `plan.md` |
| [agent_executor.py](agent_executor.py) | Bucle de ejecución paso a paso, con commits |
| [system_tools.py](system_tools.py) | Leer, escribir y parchear archivos, y generar el árbol |
| [git_manager.py](git_manager.py) | Crear la rama, commit, merge y rollback |

### Limitaciones conocidas

- El nombre de la rama de destino `main` está fijo en el código.
- Al empezar hace `git stash` sin avisar y nunca lo recupera, así que los cambios sin commitear se quedan en el stash.
- Las rutas de los archivos no se validan, así que el LLM podría escribir fuera del proyecto.
- Si el servidor del LLM está caído, el texto del error se trata como si fuera una respuesta del modelo. El agente gasta así todos sus intentos y no se ve claramente qué ha fallado.
