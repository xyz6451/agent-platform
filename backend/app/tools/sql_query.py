from sqlalchemy import create_engine, text
from app.tools.base import BaseTool


class SQLTool(BaseTool):
    name = "sql_query"
    description = "Execute a read-only SQL query against the configured database. Only SELECT allowed."
    parameters = {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "The SQL SELECT query to execute"},
        },
        "required": ["sql"],
    }

    def __init__(self, connection_string: str = "sqlite:///./agent_platform.db"):
        self.connection_string = connection_string

    async def execute(self, sql: str) -> str:
        sql_upper = sql.strip().upper()
        forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE"]
        for keyword in forbidden:
            if sql_upper.startswith(keyword):
                return f"Error: {keyword} statements are not allowed. Only SELECT queries permitted."

        engine = create_engine(self.connection_string.replace("+aiosqlite", ""))
        try:
            with engine.connect() as conn:
                result = conn.execute(text(sql))
                rows = result.fetchall()
                columns = list(result.keys())
                if not rows:
                    return "Query returned no results."
                header = "| " + " | ".join(columns) + " |"
                sep = "|" + "|".join(["---" for _ in columns]) + "|"
                body = "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in rows[:50])
                return f"{header}\n{sep}\n{body}\n\n({len(rows)} rows)"
        except Exception as e:
            return f"Error executing query: {e}"
        finally:
            engine.dispose()
