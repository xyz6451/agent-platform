import ast
import asyncio
import os
import tempfile
from app.tools.base import BaseTool


class PythonREPLTool(BaseTool):
    name = "python_repl"
    description = "Execute Python code in an isolated sandbox and return stdout/stderr. Use for calculations and data analysis."
    parameters = {
        "type": "object",
        "properties": {
            "code": {"type": "string", "description": "Python code to execute"},
            "timeout": {"type": "integer", "description": "Max execution seconds", "default": 30},
        },
        "required": ["code"],
    }

    def _wrap_code(self, code: str) -> str:
        """Wrap code so that the last expression's value is automatically printed."""
        try:
            tree = ast.parse(code)
            if not tree.body:
                return code
            last = tree.body[-1]
            if isinstance(last, ast.Expr):
                # Replace last expression with a print of its value
                lines = code.split("\n")
                start_line = last.lineno - 1
                end_line = last.end_lineno - 1 if last.end_lineno else start_line
                original_lines = lines[start_line:end_line + 1]
                # Get the indentation of the first line of the expression
                indent = len(original_lines[0]) - len(original_lines[0].lstrip())
                expr_text = "\n".join(original_lines)
                # Add print wrapper
                wrapped = f"_expr_result = ({expr_text})\n{' ' * indent}print(repr(_expr_result))"
                lines[start_line:end_line + 1] = [wrapped]
                return "\n".join(lines)
        except SyntaxError:
            pass
        return code

    async def execute(self, code: str, timeout: int = 30) -> str:
        wrapped_code = self._wrap_code(code)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(wrapped_code)
            tmp_path = f.name

        try:
            proc = await asyncio.create_subprocess_exec(
                "python", tmp_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={**os.environ, "PYTHONPATH": ""},
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)

            result = []
            if stdout:
                result.append(stdout.decode("utf-8", errors="replace")[:4000])
            if stderr:
                result.append(f"[stderr]\n{stderr.decode('utf-8', errors='replace')[:2000]}")
            return "\n".join(result) if result else "(no output)"
        except asyncio.TimeoutError:
            return f"Error: Execution timed out after {timeout}s"
        except Exception as e:
            return f"Error: {e}"
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
