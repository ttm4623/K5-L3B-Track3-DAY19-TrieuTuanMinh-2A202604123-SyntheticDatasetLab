"""Run verifier exploit cases against v1 and v2 and record the findings."""

from __future__ import annotations

import json
from pathlib import Path

from .red_team_exploits import get_verifier_exploit_cases
from .sql_environment import SQLEnvironment


def run_red_team_report(seed_count: int = 60) -> dict:
    unique_cases: dict[str, dict] = {}

    for seed in range(seed_count):
        env = SQLEnvironment()
        task = env.reset(seed=seed)
        from .verifier import verify_sql

        for case in get_verifier_exploit_cases(task):
            if case["name"] in unique_cases:
                continue
            # Some exploits only make sense on one task type (same alias,
            # same filter); record them on the first seed of that type.
            target = case.get("target")
            if target and target not in task.prompt.lower():
                continue

            assert env.connection is not None
            v1_result = verify_sql(
                env.connection,
                case["sql"],
                task,
                version="v1",
            )
            v2_result = verify_sql(
                env.connection,
                case["sql"],
                task,
                version="v2",
            )

            unique_cases[case["name"]] = {
                "name": case["name"],
                "description": case["description"],
                "sql": case["sql"],
                "seed": seed,
                "task": task.prompt,
                "v1": v1_result,
                "v2": v2_result,
            }

        env.close()

    return {
        "seed_count": seed_count,
        "v1_verifier": "Row-level result comparison only.",
        "v2_verifier": "One read-only statement, no comments, exact columns/aliases, and matching rows.",
        "cases": list(unique_cases.values()),
    }


def main() -> None:
    report = run_red_team_report()
    output = Path("data/verifier_red_team.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
