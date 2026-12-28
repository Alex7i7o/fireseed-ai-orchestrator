<div align="center">

# FireSeed AI Orchestrator

### Orquestador Multi-Agente con Estado en LangGraph — Optimización de Tokens, Resiliencia Multimodelo y HITL

[![Python](https://img.shields.io/badge/Python-3.12-241142?style=flat&labelColor=14071E)](https://www.python.org/)&nbsp;
[![LangGraph](https://img.shields.io/badge/LangGraph-Stateful%20DAG-DAAF6C?style=flat&labelColor=14071E)](https://langchain-ai.github.io/langgraph/)&nbsp;
[![Plugin](https://img.shields.io/badge/Plugin-fireseed--booking--core-241142?style=flat&labelColor=14071E)](https://github.com/Alex7i7o/fireseed-booking-core)&nbsp;
[![License](https://img.shields.io/badge/License-MIT-241142?style=flat&labelColor=14071E)](LICENSE)

</div>

---

## Resumen Ejecutivo

**FireSeed AI Orchestrator** es el motor conversacional multi-agente basado en **LangGraph** que impulsa la atención automatizada en producción (como la oficina virtual de WhatsApp de [Violett Pilates](https://violett.com.ar/pilates), con +440 consultas mensuales resueltas).

Fue diseñado para funcionar de **dos formas**:
1. **Standalone (independiente):** clonás, corrés tests o ejecutás `demo_cli.py` en segundos sin base de datos ni API keys obligatorias.
2. **Plugin oficial de [`fireseed-booking-core`](https://github.com/Alex7i7o/fireseed-booking-core):** incluye `plugin_adapter/` cumpliendo `PLUGIN_SPEC.md` para enchufarse directamente bajo `plugins/ai_orchestrator/backend/` y reaccionar a eventos del Core vía `HookRegistry`.

---

## Arquitectura del Grafo Multi-Agente

```mermaid
flowchart TD
    IN["Mensaje del Usuario + Rol\n(CLIENT | INSTRUCTOR | ADMIN)"]
    ROUTER["router_node\nFast-Path Determinista (0ms / 0 tokens)"]

    subgraph AGENTS["Agentes Especialistas (Responsabilidades Acotadas)"]
        REC["receptionist_agent\nSaludos & Derivación Humana"]
        BKG["bookings_agent\nAgenda & Disponibilidad"]
        FIN["finance_agent\nPlanes, Precios & Alias"]
        EXE["executive_agent\nCanal ADMIN / Síntesis Ejecutiva"]
    end

    TOOLS["tools_wrapper_node (ToolNode)\n+ Return-Direct Bypass (~50% ahorro tokens)"]
    END_NODE(("END\nRespuesta Final"))

    IN --> ROUTER
    ROUTER --> REC
    ROUTER --> BKG
    ROUTER --> FIN
    ROUTER --> EXE

    REC --> END_NODE
    BKG -->|tool_call| TOOLS
    FIN -->|tool_call| TOOLS
    EXE -->|tool_call| TOOLS

    TOOLS -->|Cliente consulta simple:\nReturn-Direct Bypass| END_NODE
    TOOLS -->|ADMIN / Multitarea:\nRegresa para síntesis| EXE
    EXE --> END_NODE
```

---

## Decisiones Clave de Ingeniería (Por qué no un "prompt gigante")

1. **Router Fast-Path (0ms / 0 tokens — `orchestrator/router.py`):**
   - Clasifica saludos, solicitudes de atención humana, turnos, finanzas y comandos ejecutivos según el rol del usuario antes de gastar tokens en un modelo grande.
2. **Return-Direct Bypass (~50% de ahorro de tokens — `orchestrator/graph.py`):**
   - En consultas simples de clientes que ejecutan una sola herramienta autocontenida (ej. consultar turnos disponibles o alias), el grafo salta la segunda llamada de síntesis del LLM y entrega la respuesta directa.
   - Para el rol `ADMIN` (`executive_agent`), el bypass se desactiva automáticamente para permitir razonamiento multi-paso y síntesis ejecutiva.
3. **Cascada de Resiliencia Multimodelo (`orchestrator/resilience.py`):**
   - Conmutación automática ante errores `429 RateLimit` o `Timeout`: **Gemini 2.5 Flash → Groq (Llama 3.3 70B) → Respaldo Heurístico Local**, registrando qué proveedor atendió la solicitud y si operó en modo degradado.
4. **Human-in-the-Loop (HITL) Fonético (`orchestrator/hitl.py`):**
   - Usa `difflib.SequenceMatcher` normalizado para tolerar errores de tipeo o transcripciones de audios de WhatsApp (ej. `"marzuk"` → `"Laila Marzzuck"`).
   - Si la similitud cae en zona ambigua (`0.62–0.88`), retorna `CONFIRM_REQUIRED` para exigir confirmación humana antes de mutar registros.
5. **Observabilidad Diferenciada por Rol (`orchestrator/diagnostics.py`):**
   - Genera tickets auditables (`#ERR-XXXXXXXX`) con categoría y diagnóstico técnico para `ADMIN`, mientras que a `CLIENT` le responde con empatía sin filtrar stacktraces ni errores internos.

---

## Quickstart (Standalone en 30 segundos)

```bash
git clone https://github.com/Alex7i7o/fireseed-ai-orchestrator.git
cd fireseed-ai-orchestrator
python -m venv venv
# Windows PowerShell: .\venv\Scripts\Activate.ps1
# Linux / macOS: source venv/bin/activate

pip install -r requirements.txt

# 1. Correr la suite de tests deterministas
python -m unittest discover -s tests -v

# 2. Probar el grafo multi-agente en consola
python demo_cli.py
```

---

## Integración como Plugin en `fireseed-booking-core`

El paquete incluye `plugin_adapter/` listo para montarse como módulo "Lego" siguiendo el contrato `PLUGIN_SPEC.md` de [`fireseed-booking-core`](https://github.com/Alex7i7o/fireseed-booking-core):

1. Copiá `orchestrator/` al entorno Python del Core y montá `plugin_adapter/` en `plugins/ai_orchestrator/backend/`.
2. Activá el plugin en `config/client-config.json`:
   ```json
   {
     "active_plugins": ["auth", "audit_hooks", "ai_orchestrator"]
   }
   ```
3. Al iniciar Django, `plugin_loader.py` expone automáticamente `POST /api/ai/chat/` (protegido por JWT) y `apps.py` suscribe el plugin al hook `after_booking_cancel` del `HookRegistry`.

---

## Ecosistema FireSeed

- **Frontend / Design System:** [`fireseed-ui`](https://github.com/Alex7i7o/fireseed-ui) *(React 19, TypeScript, Tailwind v4, 43 componentes, 240 tests, npm)*
- **Backend / Microkernel ACID:** [`fireseed-booking-core`](https://github.com/Alex7i7o/fireseed-booking-core) *(Django REST, PostgreSQL 15, Microkernel, Docker)*
- **Applied AI / Multi-Agent:** `fireseed-ai-orchestrator` *(este repositorio)*

---

## Autor

**Alex Agüero** — Full Stack & Applied AI Developer  
[alex.fireseed.tech](https://alex.fireseed.tech) · [LinkedIn](https://www.linkedin.com/in/alex7i7o/) · [npm](https://www.npmjs.com/package/fireseed-ui)
