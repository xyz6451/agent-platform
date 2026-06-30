import re
import httpx
from app.tools.base import BaseTool


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web via Bing and return result titles + snippets. Use for finding current information, news, or facts."
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The search query"},
            "num_results": {"type": "integer", "description": "Number of results (1-10)", "default": 5},
        },
        "required": ["query"],
    }

    SEARCH_URLS = [
        ("https://cn.bing.com/search", "BingCN"),
        ("https://www.bing.com/search", "Bing"),
        ("https://html.duckduckgo.com/html/", "DuckDuckGo"),
    ]

    def __init__(self):
        self._client = httpx.AsyncClient(timeout=30, follow_redirects=True)

    async def execute(self, query: str, num_results: int = 5) -> str:
        for url, name in self.SEARCH_URLS:
            try:
                results = await self._try_search(url, query, num_results)
                if results:
                    return "\n".join(results)
            except Exception:
                continue
        return "No results found. All search engines unavailable."

    async def _try_search(self, base_url: str, query: str, num_results: int) -> list[str] | None:
        resp = await self._client.get(
            base_url,
            params={"q": query},
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            },
        )
        if resp.status_code != 200:
            return None

        # Detect and fix encoding from HTML meta tag
        text = resp.text
        meta_charset = re.search(r'<meta[^>]+charset[= ]+["\']?([^"\'>\s]+)', text, re.IGNORECASE)
        if meta_charset:
            detected = meta_charset.group(1).lower()
            if detected != "utf-8":
                try:
                    text = resp.content.decode(detected)
                except Exception:
                    pass  # Fall back to resp.text

        # Try Bing-style result extraction
        results = self._parse_bing(text, num_results)
        if results:
            return results

        # Try DuckDuckGo-style result extraction
        results = self._parse_ddg(text, num_results)
        if results:
            return results

        return None

    def _parse_bing(self, html: str, num_results: int) -> list[str]:
        """Extract Bing search results."""
        results = []
        # Bing puts results in <li class="b_algo"> blocks
        blocks = re.findall(r'<li class="b_algo"[^>]*>(.*?)</li>', html, re.DOTALL)
        for i, block in enumerate(blocks[:num_results]):
            # Extract title and URL from h2 > a
            h2_match = re.search(r'<h2[^>]*><a\s[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>', block, re.DOTALL)
            if h2_match:
                url = h2_match.group(1)
                title = re.sub(r'<[^>]+>', '', h2_match.group(2)).strip()
            else:
                continue

            # Extract snippet from b_caption div or p tag
            snippet = ""
            cap_match = re.search(r'<div class="b_caption"[^>]*>(.*?)</div>', block, re.DOTALL)
            if cap_match:
                snippet = re.sub(r'<[^>]+>', ' ', cap_match.group(1)).strip()
                snippet = re.sub(r'\s+', ' ', snippet)
            else:
                p_match = re.search(r'<p[^>]*>(.*?)</p>', block, re.DOTALL)
                if p_match:
                    snippet = re.sub(r'<[^>]+>', ' ', p_match.group(1)).strip()
                    snippet = re.sub(r'\s+', ' ', snippet)

            results.append(f"{i + 1}. {title}\n   {snippet[:200]}\n   {url}")
        return results if results else []

    def _parse_ddg(self, html: str, num_results: int) -> list[str]:
        """Extract DuckDuckGo search results."""
        results = []
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL)
        for i, s in enumerate(snippets[:num_results]):
            clean = re.sub(r'<[^>]+>', '', s).strip()
            if clean:
                results.append(f"{i + 1}. {clean}")
        return results


class WebFetchTool(BaseTool):
    name = "web_fetch"
    description = "Fetch and extract text content from a specific URL. Use after web_search to read full article text."
    parameters = {
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "The URL to fetch"},
        },
        "required": ["url"],
    }

    def __init__(self):
        self._client = httpx.AsyncClient(timeout=30, follow_redirects=True)

    async def execute(self, url: str) -> str:
        try:
            resp = await self._client.get(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
            )
            resp.raise_for_status()

            html = resp.text

            # Remove script, style, nav, header, footer
            for tag in ["script", "style", "nav", "header", "footer", "aside"]:
                html = re.sub(rf'<{tag}[^>]*>.*?</{tag}>', '', html, flags=re.DOTALL | re.IGNORECASE)

            # Extract text from body
            body = re.search(r'<body[^>]*>(.*?)</body>', html, re.DOTALL | re.IGNORECASE)
            text = body.group(1) if body else html
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()

            # Truncate to 4000 chars
            return text[:4000] if len(text) > 4000 else text
        except httpx.HTTPStatusError as e:
            return f"HTTP {e.response.status_code}: Failed to fetch {url}"
        except Exception as e:
            return f"Error fetching {url}: {e}"
