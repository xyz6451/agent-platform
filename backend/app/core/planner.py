from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PlanStep:
    description: str
    tool_name: str | None = None
    tool_args: dict | None = None


class Planner(ABC):
    """Abstract planner interface — extension point for Plan-and-Execute architecture.

    MVP: NoOpPlanner passes the task through unchanged.
    Future: LLMPlanner breaks the task into a list of PlanSteps before execution.
    """

    @abstractmethod
    async def plan(self, task: str, context: list[dict]) -> list[PlanStep]:
        ...


class NoOpPlanner(Planner):
    """MVP planner — no planning, just pass the task through."""

    async def plan(self, task: str, context: list[dict]) -> list[PlanStep]:
        return [PlanStep(description=task)]
