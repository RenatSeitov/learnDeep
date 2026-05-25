"""Eval runner template — финальная реализация в Phase 0 W3.

Это скелет с интерфейсом и точками расширения. AI/Prompt Agent дополняет его
конкретными scorers и провайдером LLM в первом тикете Phase 1.

Запуск:
    $ uv run python evals/runner.py --task explain_concept --version v3
    $ uv run python evals/runner.py --task all --baseline previous

Требования:
    - Eval-наборы лежат в prompts/<task>/eval_set.jsonl
    - Промпты в prompts/<task>/vN.md с YAML front-matter
    - Результаты публикуются в stdout + JSON отчёт в evals/results/
"""

from __future__ import annotations

import argparse
import asyncio
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
RESULTS_DIR = Path(__file__).parent / "results"


@dataclass
class EvalExample:
    """Один пример из eval_set.jsonl."""

    id: str
    description: str
    input: dict[str, Any]
    context: dict[str, Any]
    expected: dict[str, Any]


@dataclass
class EvalResult:
    """Результат одного запуска промпта на примере."""

    example_id: str
    output: str
    passed: bool
    scores: dict[str, float] = field(default_factory=dict)
    failures: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    cost_usd: float = 0.0


@dataclass
class AggregateResult:
    """Агрегированный результат прогона по всем примерам задачи."""

    task: str
    version: str
    total: int
    passed: int
    accuracy: float
    grounding_score: float
    hallucination_rate: float
    citation_coverage: float
    avg_latency_ms: float
    total_cost_usd: float
    failures: list[dict[str, Any]] = field(default_factory=list)


def load_eval_set(task: str) -> list[EvalExample]:
    """Загружает eval_set.jsonl для задачи."""
    path = PROMPTS_DIR / task / "eval_set.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"Eval set not found: {path}")

    examples = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            data = json.loads(line)
            examples.append(EvalExample(**data))
    return examples


def load_prompt(task: str, version: str) -> dict[str, Any]:
    """Загружает промпт-файл и парсит front-matter + body."""
    path = PROMPTS_DIR / task / f"{version}.md"
    if not path.exists():
        raise FileNotFoundError(f"Prompt not found: {path}")
    # TODO: распарсить YAML front-matter + markdown body
    raise NotImplementedError("Implement YAML+MD parser in Phase 0 W3")


async def run_prompt_on_example(
    prompt: dict[str, Any],
    example: EvalExample,
) -> EvalResult:
    """Запускает один LLM-вызов и проверяет результат.

    Реализация в Phase 0 W3:
        - Подставляет example.input + example.context в template
        - Вызывает LLM через ai/providers/router
        - Проверяет result против example.expected (см. scorers ниже)
        - Возвращает EvalResult
    """
    raise NotImplementedError("Implement in Phase 0 W3")


# === Scorers — проверки выходных характеристик ответа ===


def check_contains_phrases(output: str, expected: dict[str, Any]) -> tuple[bool, list[str]]:
    """Проверяет что output содержит требуемые фразы."""
    phrases = expected.get("contains_phrases", [])
    missing = [p for p in phrases if p.lower() not in output.lower()]
    return (not missing, [f"missing phrase: {p}" for p in missing])


def check_must_not_contain(output: str, expected: dict[str, Any]) -> tuple[bool, list[str]]:
    """Проверяет что output НЕ содержит запрещённые фразы."""
    forbidden = expected.get("must_not_contain", [])
    found = [p for p in forbidden if p.lower() in output.lower()]
    return (not found, [f"forbidden phrase present: {p}" for p in found])


async def check_grounding(
    output: str,
    context_chunks: list[dict[str, Any]],
    min_score: float,
) -> tuple[bool, float]:
    """Проверяет grounding score через embedding similarity.

    Реализация:
        embed(output) vs concat(embed(chunks))
        score = cosine_similarity
        passed = score >= min_score
    """
    raise NotImplementedError("Implement embedding-based grounding check in Phase 0 W3")


def check_citation_coverage(output: str, expected: dict[str, Any]) -> tuple[bool, float]:
    """Проверяет, что фактические claims имеют citation.

    Парсит маркеры цитат (например, [стр. 47]) и считает coverage.
    """
    raise NotImplementedError("Implement in Phase 0 W3")


def check_must_cite_pages(output: str, expected: dict[str, Any]) -> tuple[bool, list[str]]:
    """Проверяет, что указаны конкретные страницы."""
    required_pages = expected.get("must_cite_pages", [])
    failures = []
    for page in required_pages:
        markers = [f"стр. {page}", f"page {page}", f"стр.{page}"]
        if not any(m in output for m in markers):
            failures.append(f"missing citation for page {page}")
    return (not failures, failures)


# === Aggregation ===


def aggregate(results: list[EvalResult], task: str, version: str) -> AggregateResult:
    """Считает агрегированные метрики."""
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    accuracy = passed / total if total else 0.0

    grounding_scores = [r.scores.get("grounding_score", 0.0) for r in results]
    avg_grounding = sum(grounding_scores) / len(grounding_scores) if grounding_scores else 0.0

    hallucinations = sum(1 for r in results if not r.scores.get("grounded", True))
    hallucination_rate = hallucinations / total if total else 0.0

    citation_scores = [r.scores.get("citation_coverage", 0.0) for r in results]
    citation_coverage = sum(citation_scores) / len(citation_scores) if citation_scores else 0.0

    latencies = [r.latency_ms for r in results]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0

    total_cost = sum(r.cost_usd for r in results)

    failures = [
        {"id": r.example_id, "reasons": r.failures}
        for r in results
        if not r.passed
    ]

    return AggregateResult(
        task=task,
        version=version,
        total=total,
        passed=passed,
        accuracy=accuracy,
        grounding_score=avg_grounding,
        hallucination_rate=hallucination_rate,
        citation_coverage=citation_coverage,
        avg_latency_ms=avg_latency,
        total_cost_usd=total_cost,
        failures=failures,
    )


def compare_with_baseline(
    current: AggregateResult,
    baseline: AggregateResult | None,
    regression_threshold: float = 0.05,
) -> tuple[bool, str]:
    """Сравнивает текущий результат с baseline.

    Returns:
        (passed, message) — passed=False если регрессия > threshold
    """
    if baseline is None:
        return True, f"{current.task} {current.version}: {current.accuracy:.2f} (no baseline)"

    delta = current.accuracy - baseline.accuracy
    if delta < -regression_threshold:
        return False, (
            f"{current.task} {current.version}: {current.accuracy:.2f} "
            f"(baseline {baseline.accuracy:.2f}, {delta:+.2f}) — REGRESSION"
        )
    return True, (
        f"{current.task} {current.version}: {current.accuracy:.2f} "
        f"(baseline {baseline.accuracy:.2f}, {delta:+.2f})"
    )


# === CLI ===


async def main() -> int:
    parser = argparse.ArgumentParser(description="LearDeep eval runner")
    parser.add_argument("--task", required=True, help="Task name or 'all'")
    parser.add_argument("--version", default="latest", help="Prompt version")
    parser.add_argument("--baseline", default=None, help="Baseline version for comparison")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    # TODO Phase 0 W3:
    # 1. Resolve --task all → итерация по всем подпапкам в prompts/
    # 2. Resolve --version latest → найти максимальный vN.md
    # 3. Загрузить prompt + eval set
    # 4. Запустить run_prompt_on_example на каждом примере (с asyncio.gather, ограничив concurrency)
    # 5. Aggregate
    # 6. Сохранить JSON в RESULTS_DIR
    # 7. Compare with baseline
    # 8. Exit code: 0 если passed, 1 если REGRESSION

    raise NotImplementedError("Implement full runner in Phase 0 W3")


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    raise SystemExit(exit_code)
