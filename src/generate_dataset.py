"""Generate and filter SQL dataset samples."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from .red_team import get_red_team_cases
from .sql_environment import SQLEnvironment
from .verifier import verify_sql


def normalize_sql(sql: str) -> str:
    return " ".join(sql.strip().rstrip(";").lower().split())


def generate_dataset(seed_count: int = 60) -> dict:
    kept: list[dict] = []
    rejected: list[dict] = []
    seen_kept: set[str] = set()
    pass_count = 0
    fail_count = 0
    red_team_counts: Counter[str] = Counter()
    v1_pass_count = 0
    v2_pass_count = 0
    v2_fail_count = 0

    for seed in range(seed_count):
        env = SQLEnvironment()
        task = env.reset(seed=seed)

        candidates = [
            {
                "sql": task.expected_sql,
                "source": "reference",
                "reason": None,
            }
        ]
        candidates.extend(
            {
                "sql": case["sql"],
                "source": "red_team",
                "reason": case["name"],
            }
            for case in get_red_team_cases(task)
        )

        for candidate in candidates:
            result = env.step(candidate["sql"])
            status = result["status"]

            assert env.connection is not None
            v1_result = verify_sql(
                env.connection,
                candidate["sql"],
                task,
                version="v1",
            )
            v2_result = verify_sql(
                env.connection,
                candidate["sql"],
                task,
                version="v2",
            )
            v1_pass_count += v1_result["status"] == "PASS"
            v2_pass_count += v2_result["status"] == "PASS"
            v2_fail_count += v2_result["status"] == "FAIL"
            if status == "PASS":
                pass_count += 1
                key = (task.prompt + "\n" + normalize_sql(candidate["sql"]))
                if key not in seen_kept:
                    seen_kept.add(key)
                    kept.append(
                        {
                            "seed": seed,
                            "task": task.prompt,
                            "sql": candidate["sql"],
                            "status": "PASS",
                            "reason": "result matches reference SQL",
                            "source": candidate["source"],
                        }
                    )
            else:
                fail_count += 1
                rejected.append(
                    {
                        "seed": seed,
                        "task": task.prompt,
                        "sql": candidate["sql"],
                        "status": "FAIL",
                        "reason": result["reason"],
                        "source": candidate["source"],
                        "red_team_case": candidate["reason"],
                    }
                )
                if candidate["reason"]:
                    red_team_counts[candidate["reason"]] += 1

        env.close()

    return {
        "config": {
            "method": "seeded templates",
            "seed_count": seed_count,
            "runs_per_task": "1 PASS reference + available red-team cases",
            "note": (
                "No model is sampled: the PASS candidate is the reference SQL "
                "and red-team candidates are hand-written mutations, so the "
                "PASS/FAIL split is fixed by construction."
            ),
            "verifier_version": "v2",
        },
        "counts": {
            "tasks": seed_count,
            "candidate_runs": pass_count + fail_count,
            "pass": pass_count,
            "fail": fail_count,
            "kept_before_deduplicate": pass_count,
            "kept_after_deduplicate": len(kept),
            "duplicates_removed": pass_count - len(kept),
            "rejected": len(rejected),
            "rerun_after_v2": {
                "v1_pass": v1_pass_count,
                "v2_pass": v2_pass_count,
                "v2_fail": v2_fail_count,
            },
        },
        "kept": kept,
        "rejected": rejected,
        "red_team_counts": dict(sorted(red_team_counts.items())),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=60)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/sql_dataset.json"),
    )
    args = parser.parse_args()

    dataset = generate_dataset(args.seeds)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(dataset, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(dataset["counts"], ensure_ascii=False, indent=2))
    print(json.dumps(dataset["red_team_counts"], ensure_ascii=False, indent=2))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
