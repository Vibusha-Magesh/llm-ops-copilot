import os
import sqlite3
from google import genai
from google.genai import types
from pydantic import BaseModel

# 1. Setup sample operational SQLite database
def init_db():
    conn = sqlite3.connect("production_logs.db")
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS line_metrics")
    cur.execute("""
        CREATE TABLE line_metrics (
            line_id TEXT,
            shift TEXT,
            units_produced INTEGER,
            defect_count INTEGER,
            status TEXT
        )
    """)
    sample_data = [
        ("SMT-Line-1", "Morning", 1200, 14, "OPTIMAL"),
        ("SMT-Line-2", "Morning", 950, 68, "WARNING"),
        ("THD-Line-1", "Evening", 800, 9, "OPTIMAL"),
        ("THD-Line-2", "Evening", 620, 52, "CRITICAL"),
    ]
    cur.executemany("INSERT INTO line_metrics VALUES (?, ?, ?, ?, ?)", sample_data)
    conn.commit()
    conn.close()

# 2. Define Python Tools for LLM Function Calling
def query_production_line(line_id: str) -> dict:
    """Fetches production count, defects, and status for a specific manufacturing line."""
    conn = sqlite3.connect("production_logs.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM line_metrics WHERE line_id = ?", (line_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"error": f"No records found for {line_id}"}
    defect_rate = round((row[3] / row[2]) * 100, 2)
    return {
        "line_id": row[0],
        "shift": row[1],
        "units_produced": row[2],
        "defect_count": row[3],
        "defect_rate_percent": defect_rate,
        "status": row[4],
    }

def list_critical_lines() -> list[dict]:
    """Returns all manufacturing lines currently in WARNING or CRITICAL status."""
    conn = sqlite3.connect("production_logs.db")
    cur = conn.cursor()
    cur.execute("SELECT line_id, defect_count, status FROM line_metrics WHERE status != 'OPTIMAL'")
    rows = cur.fetchall()
    conn.close()
    return [{"line_id": r[0], "defects": r[1], "status": r[2]} for r in rows]

# 3. Structured Output Schema for Evaluation & Reliability
class OpsReport(BaseModel):
    summary: str
    flagged_lines: list[str]
    recommended_action: str

# 4. Run Agent with Context Engineering & Automatic Tool Execution
def run_ops_copilot(user_prompt: str):
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    system_instruction = (
        "You are an Industrial Operations AI Copilot. "
        "Always verify live factory metrics using the provided database tools before answering. "
        "Never guess numbers. Provide concise, actionable engineering recommendations."
    )

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[query_production_line, list_critical_lines],
            temperature=0.1,
        ),
    )
    response = chat.send_message(user_prompt)
    return response.text

if __name__ == "__main__":
    init_db()
    query = "Check which lines have warnings or critical alerts, then inspect SMT-Line-2 and THD-Line-2 in detail."
    print("User Query:", query)
    print("\nAI Copilot Response:\n", run_ops_copilot(query))
