"""Deterministic diversity-first recommendations for a fixed review budget."""

from dataclasses import asdict

from .generator import similarity
from .models import TestCase
from .mutations import mutation_score


def recommend(cases: list[TestCase], budget: int) -> dict:
    """Prefer uncovered clauses, then novel grid labels and lexical distance."""
    if type(budget) is not int or not 1 <= budget <= len(cases):
        raise ValueError("budget must be between one and the number of cases")
    if len({case.id for case in cases}) != len(cases):
        raise ValueError("case IDs must be unique")
    remaining = sorted(cases, key=lambda case: case.id)
    baseline = mutation_score(remaining)
    selected: list[TestCase] = []
    covered: set[str] = set()
    labels: set[tuple[str, str]] = set()

    def tags(case):
        return {(field, getattr(case, field)) for field in ("persona", "intent", "difficulty")}

    def rank(case):
        return (case.requirement_id not in covered, len(tags(case) - labels),
                -max((similarity(case, prior) for prior in selected), default=0))

    for _ in range(budget):
        choice = max(remaining, key=rank)
        remaining.remove(choice)
        selected.append(choice)
        covered.add(choice.requirement_id)
        labels.update(tags(choice))
    reduced = mutation_score(selected)
    return {
        "budget": budget,
        "full_count": len(cases),
        "selected_ids": [case.id for case in selected],
        "uncovered_requirements": sorted({case.requirement_id for case in cases} - covered),
        "full_mutations": asdict(baseline),
        "selected_mutations": asdict(reduced),
        "preserves_fixture_kills": baseline.survivors == reduced.survivors,
    }
