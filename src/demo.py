from .sql_environment import SQLEnvironment
from .red_team import get_red_team_cases
from .generate_dataset import generate_dataset


def main() -> None:
    env = SQLEnvironment()
    task = env.reset(seed=7)
    print(f"seed={task.seed}")
    print(task.prompt)
    print("candidate:", env.step(task.expected_sql))
    print("empty:", env.step(""))
    print("write:", env.step("DELETE FROM orders"))
    print("multiple:", env.step("SELECT 1; SELECT 2"))
    print("logic omit-filter:",
          env.step("SELECT COUNT(*) AS customer_count FROM customers"))
    print("logic wrong-value:",
          env.step("SELECT COUNT(*) AS customer_count FROM customers WHERE city = 'Unknown'"))
    for case in get_red_team_cases(task):
        print(f"red-team {case['name']}:", env.step(case["sql"]))
    env.close()


if __name__ == "__main__":
    main()
