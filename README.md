# Industrial Operations LLM Copilot (Tool-Calling & Context Engineering)

A Python-based LLM agent built with the **Google GenAI SDK (`gemini-2.5-flash`)** that connects natural-language queries to a live **SQLite** production database using automated **Function/Tool Calling** and **Context Engineering**.

## Key LLM Engineering Features
- **Tool Integration:** Exposes live SQLite query functions (`query_production_line`, `list_critical_lines`) as callable tools for the LLM.
- **Context Engineering:** Enforces deterministic system instructions (`temperature=0.1`) to prevent hallucinated metrics and ground answers strictly in database state.
- **Structured Verification:** Includes Pydantic schemas for deterministic output validation.

## Quickstart
```bash
pip install google-genai pydantic
export GEMINI_API_KEY="your_api_key"
python agent.py
```
