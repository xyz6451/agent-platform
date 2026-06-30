from pathlib import Path
from app.tools.base import BaseTool


class FileTool(BaseTool):
    name = "file_ops"
    description = "Read, write, or list files in the workspace. Supports txt, csv, json, md, py files."
    parameters = {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": ["read", "write", "list"]},
            "path": {"type": "string", "description": "File path relative to workspace"},
            "content": {"type": "string", "description": "Content to write (required for write action)"},
        },
        "required": ["action", "path"],
    }

    def __init__(self, workspace_dir: str = "./workspace"):
        self.workspace = Path(workspace_dir).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, path: str) -> Path:
        target = (self.workspace / path).resolve()
        if not str(target).startswith(str(self.workspace)):
            raise ValueError("Path traversal detected — access denied")
        return target

    async def execute(self, action: str, path: str, content: str = "") -> str:
        target = self._resolve_path(path)
        match action:
            case "read":
                if not target.exists():
                    return f"Error: File not found: {path}"
                if target.stat().st_size > 1024 * 1024:
                    return "Error: File too large (>1MB)"
                return target.read_text(encoding="utf-8", errors="replace")
            case "write":
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
                return f"File written: {path} ({len(content)} bytes)"
            case "list":
                if not target.exists():
                    return f"Error: Path not found: {path}"
                if target.is_file():
                    return f"{path} ({target.stat().st_size} bytes)"
                items = []
                for item in sorted(target.iterdir()):
                    suffix = "/" if item.is_dir() else ""
                    items.append(f"  {item.name}{suffix}")
                return f"Contents of {path}:\n" + "\n".join(items)
            case _:
                return f"Error: Unknown action '{action}'"
