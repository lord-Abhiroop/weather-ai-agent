# Groq AI Tool Use with Pydantic

A production-ready sandbox demonstrating how to leverage **Pydantic (v2)** to auto-generate strict JSON Schema tool definitions for LLMs, eliminating manual dictionary drafting.

The project utilizes the `openai` Python SDK wrapper redirected to **Groq's high-speed cloud architecture** to perform real-time parameter extraction, routing structured coordinates into a local live weather API.

## 🚀 Key Architectural Concepts Covered
- **Zero-Value Frameworks:** Built cleanly with native Python logic to understand the raw data loop behind LLM tool calls.
- **Pydantic Schema Serialization:** Leverages `model_json_schema()` to guarantee strict typing data adherence (`additionalProperties: false`).
- **Dynamic Routing:** Intercepts API payloads using Python condition gates to manually map parsed values directly to native functions.

## 🛠️ Stack & Dependencies
- Managed seamlessly via **`uv`** package manager.
- `openai` (pointed to `api.groq.com`)
- `pydantic`
- `python-dotenv`
- `requests`

## 🏃 How to Run
1. Clone the repository.
2. Set up your environment variables:
   ```env
   GROQ_API_KEY=your_groq_api_key_here