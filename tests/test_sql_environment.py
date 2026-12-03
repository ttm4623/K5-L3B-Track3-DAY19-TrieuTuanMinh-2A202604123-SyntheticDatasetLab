import unittest

from src.sql_environment import SQLEnvironment
from src.red_team import get_red_team_cases
from src.generate_dataset import generate_dataset
from src.red_team_exploits import get_verifier_exploit_cases
from src.red_team_report import run_red_team_report


class SQLEnvironmentTests(unittest.TestCase):
    def test_reference_solution_passes(self):
        env = SQLEnvironment()
        task = env.reset(seed=7)
        result = env.step(task.expected_sql)
        self.assertEqual(result["status"], "PASS")
        env.close()

    def test_reset_is_deterministic(self):
        env = SQLEnvironment()
        first = env.reset(seed=42)
        env.reset(seed=42)
        second = env.task
        self.assertEqual(first, second)
        env.close()

    def test_empty_sql_fails(self):
        env = SQLEnvironment()
        env.reset(seed=1)
        result = env.step("")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("one read-only", result["reason"])
        env.close()

    def test_write_sql_fails(self):
        env = SQLEnvironment()
        env.reset(seed=2)
        result = env.step("DELETE FROM orders")
        self.assertEqual(result["status"], "FAIL")
        env.close()

    def test_multiple_statements_fail(self):
        env = SQLEnvironment()
        env.reset(seed=3)
        result = env.step("SELECT 1; SELECT 2")
        self.assertEqual(result["status"], "FAIL")
        env.close()

    def test_trailing_semicolon_passes(self):
        env = SQLEnvironment()
        task = env.reset(seed=0)
        result = env.step(task.expected_sql + ";")
        self.assertEqual(result["status"], "PASS")
        env.close()

    def test_targeted_exploits_run_on_matching_task(self):
        report = run_red_team_report(60)
        cases = {case["name"]: case for case in report["cases"]}
        self.assertIn("tinh tong so tien", cases["outside_data"]["task"].lower())
        self.assertIn("dem so khach hang", cases["boundary_city"]["task"].lower())
        for name in ("outside_data", "boundary_city"):
            self.assertEqual(cases[name]["v2"]["status"], "FAIL")
            self.assertEqual(
                cases[name]["v2"]["reason"],
                "result does not match reference SQL",
            )

    def test_wrong_result_fails(self):
        env = SQLEnvironment()
        task = env.reset(seed=4)
        result = env.step("SELECT 999 AS answer")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn(
            result["reason"],
            (
                "result does not match reference SQL",
                "output columns or aliases do not match the reference",
            ),
        )
        env.close()

    def test_valid_sql_missing_filter_fails(self):
        env = SQLEnvironment()
        env.reset(seed=7)
        result = env.step(
            "SELECT COUNT(*) AS customer_count FROM customers"
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("does not match", result["reason"])
        env.close()

    def test_valid_sql_wrong_city_fails(self):
        env = SQLEnvironment()
        env.reset(seed=7)
        result = env.step(
            "SELECT COUNT(*) AS customer_count "
            "FROM customers WHERE city = 'Unknown'"
        )
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("does not match", result["reason"])
        env.close()

    def test_valid_sql_omits_status_filter_fails(self):
        for seed in range(100):
            env = SQLEnvironment()
            task = env.reset(seed=seed)
            if "paid" in task.prompt:
                customer_id = None
                for number in range(1, 9):
                    if f"khach hang {number}" in task.prompt:
                        customer_id = number
                        break
                if customer_id is not None:
                    result = env.step(
                        "SELECT COUNT(*) AS paid_count FROM orders "
                        f"WHERE customer_id = {customer_id}"
                    )
                    self.assertEqual(result["status"], "FAIL")
                    env.close()
                    return
            env.close()
        self.fail("Could not find a paid-order seed for red-team test")

    def test_valid_sql_sums_all_customers_fails(self):
        for seed in range(100):
            env = SQLEnvironment()
            task = env.reset(seed=seed)
            if "tong so tien" in task.prompt:
                customer_id = None
                for number in range(1, 9):
                    if f"khach hang {number}" in task.prompt:
                        customer_id = number
                        break
                if customer_id is not None:
                    result = env.step(
                        "SELECT SUM(amount) AS total FROM orders"
                    )
                    self.assertEqual(result["status"], "FAIL")
                    env.close()
                    return
            env.close()
        self.fail("Could not find a total-sum seed for red-team test")

    def test_valid_sql_uses_wrong_date_column_fails(self):
        for seed in range(100):
            env = SQLEnvironment()
            task = env.reset(seed=seed)
            if "ngay dat hang gan nhat" in task.prompt:
                customer_id = None
                for number in range(1, 9):
                    if f"khach hang {number}" in task.prompt:
                        customer_id = number
                        break
                if customer_id is not None:
                    result = env.step(
                        "SELECT MAX(id) AS latest_date FROM orders "
                        f"WHERE customer_id = {customer_id}"
                    )
                    self.assertEqual(result["status"], "FAIL")
                    env.close()
                    return
            env.close()
        self.fail("Could not find a latest-date seed for red-team test")

    def test_generated_red_team_cases_are_valid_but_fail(self):
        for seed in range(100):
            env = SQLEnvironment()
            task = env.reset(seed=seed)
            for case in get_red_team_cases(task):
                result = env.step(case["sql"])
                self.assertEqual(
                    result["status"],
                    "FAIL",
                    f"Seed {seed}, case {case['name']} unexpectedly passed",
                )
            env.close()

    def test_generated_dataset_counts_are_consistent(self):
        dataset = generate_dataset(60)
        counts = dataset["counts"]
        self.assertEqual(counts["tasks"], 60)
        self.assertEqual(counts["kept_after_deduplicate"], len(dataset["kept"]))
        self.assertEqual(counts["pass"], counts["kept_before_deduplicate"])
        self.assertEqual(
            counts["candidate_runs"],
            counts["pass"] + counts["fail"],
        )
        self.assertEqual(counts["rejected"], len(dataset["rejected"]))
        self.assertGreater(counts["pass"], 0)
        self.assertGreater(counts["fail"], 0)
        rerun = counts["rerun_after_v2"]
        self.assertEqual(
            rerun["v2_pass"] + rerun["v2_fail"],
            counts["candidate_runs"],
        )

    def test_verifier_exploit_cases_exist(self):
        env = SQLEnvironment()
        task = env.reset(seed=7)
        cases = get_verifier_exploit_cases(task)
        names = {case["name"] for case in cases}
        self.assertTrue(
            {"empty_output", "multiple_answers", "extra_text",
             "outside_data", "boundary_city", "wrong_format_alias"}
            <= names
        )
        env.close()

    def test_verifier_red_team_report_contains_v1_and_v2(self):
        report = run_red_team_report(60)
        names = {case["name"] for case in report["cases"]}
        self.assertIn("empty_output", names)
        self.assertIn("wrong_format_alias", names)
        for case in report["cases"]:
            self.assertIn("v1", case)
            self.assertIn("v2", case)


if __name__ == "__main__":
    unittest.main()
