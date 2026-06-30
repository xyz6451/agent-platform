import json
from urllib.parse import urlparse
import httpx
from app.tools.base import BaseTool


class APITool(BaseTool):
    name = "api_caller"
    description = "Call an external API endpoint. Use for fetching data from configured services."
    parameters = {
        "type": "object",
        "properties": {
            "method": {"type": "string", "enum": ["GET", "POST", "PUT", "DELETE"]},
            "url": {"type": "string", "description": "The full API URL to call"},
            "headers": {"type": "object", "description": "Optional HTTP headers", "default": {}},
            "body": {"type": "object", "description": "Optional JSON request body"},
        },
        "required": ["method", "url"],
    }

    def __init__(self, allowed_domains: list[str] | None = None):
        self._allowed = allowed_domains
        self._client = httpx.AsyncClient(timeout=30)

    async def execute(self, method: str, url: str, headers: dict | None = None, body: dict | None = None) -> str:
        if self._allowed:
            domain = urlparse(url).netloc
            if domain not in self._allowed:
                return f"Error: Domain '{domain}' is not in the allowed list."

        try:
            resp = await self._client.request(
                method=method, url=url, headers=headers or {}, json=body,
            )
            resp.raise_for_status()
            content_type = resp.headers.get("content-type", "")
            if "json" in content_type:
                return json.dumps(resp.json(), indent=2, ensure_ascii=False)
            return resp.text[:4000]
        except httpx.HTTPStatusError as e:
            return f"HTTP {e.response.status_code}: {e.response.text[:500]}"
        except Exception as e:
            return f"Error: {e}"
