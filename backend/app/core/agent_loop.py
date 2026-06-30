from dataclasses import dataclass
from typing import AsyncIterator
import json

from app.core.llm_gateway import LLMProvider
from app.core.tool_registry import ToolRegistry, ToolResult
from app.core.planner import Planner, NoOpPlanner


@dataclass
class Step:
    type: str  # thinking | calling_tool | observation | final_answer | error
    content: str | None = None
    tool_name: str | None = None
    tool_args: dict | None = None
    tool_result: ToolResult | None = None


class ReActLoop:
    def __init__(
        self,
        llm: LLMProvider,
        registry: ToolRegistry,
        planner: Planner | None = None,
        max_iterations: int = 15,
    ):
        self.llm = llm
        self.registry = registry
        self.planner = planner or NoOpPlanner()
        self.max_iterations = max_iterations

    async def run(
        self,
        task: str,
        system_prompt: str,
        context: list[dict] | None = None,
    ) -> AsyncIterator[Step]:
        """Execute the ReAct loop, yielding steps as they happen."""
        messages = [{"role": "system", "content": system_prompt}]
        if context:
            messages.extend(context)
        messages.append({"role": "user", "content": task})

        tools = self.registry.to_schemas() if self.registry.list_tools() else None
        consecutive_tool_calls = 0

        for iteration in range(self.max_iterations):
            # Force final answer if near limit or too many consecutive tool calls
            remaining = self.max_iterations - iteration - 1
            if remaining <= 2:
                messages.append({
                    "role": "user",
                    "content": (
                        f"You have {remaining} search attempt(s) remaining. "
                        "Stop searching and provide your best answer now based on what you've found. "
                        "If you couldn't find the exact answer, explain what you did find and note "
                        "that the information may not be available yet."
                    ),
                })
            elif consecutive_tool_calls >= 4:
                messages.append({
                    "role": "user",
                    "content": (
                        "You've done several searches. Now stop and provide an answer based on "
                        "what you found. If the information isn't available, say so clearly."
                    ),
                })

            response = await self.llm.chat(messages, tools=tools)

            if response.has_tool_calls():
                consecutive_tool_calls += 1
                for tc in response.tool_calls:
                    yield Step(
                        type="calling_tool",
                        tool_name=tc.name,
                        tool_args=tc.args,
                    )

                    result = await self.registry.execute(tc.name, tc.args)

                    yield Step(
                        type="observation",
                        content=result.to_message(),
                        tool_result=result,
                    )

                    messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [{
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": json.dumps(tc.args, ensure_ascii=False)},
                        }],
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result.to_message(),
                    })
            else:
                yield Step(type="final_answer", content=response.text)
                return

        yield Step(
            type="final_answer",
            content="我已尝试多次搜索，但未能找到确切答案。可能是该信息尚未发布，或搜索源暂时不可用。建议你直接查看相关官方网站获取最新信息。"
        )
