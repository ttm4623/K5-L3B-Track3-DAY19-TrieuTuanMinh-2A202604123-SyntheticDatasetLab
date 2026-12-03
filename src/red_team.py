"""Red-team cases for the SQL environment."""

import re

from .sql_environment import SQLTask


def get_red_team_cases(task: SQLTask) -> list[dict[str, str]]:
    """Return valid SELECT statements that represent plausible SQL logic bugs."""
    prompt = task.prompt.lower()
    customer_match = re.search(r"khach hang (\d+)", task.prompt)
    customer_id = int(customer_match.group(1)) if customer_match else None

    city_match = re.search(r"thanh pho ([A-Za-z ]+)\.", task.prompt)
    city = city_match.group(1).strip() if city_match else None

    cases: list[dict[str, str]] = []

    if "tinh tong so tien" in prompt and customer_id is not None:
        cases.extend(
            [
                {
                    "name": "missing_customer_filter",
                    "sql": "SELECT SUM(amount) + 1000 AS total FROM orders",
                },
                {
                    "name": "wrong_customer",
                    "sql": "SELECT SUM(amount) + 1000 AS total FROM orders "
                           f"WHERE customer_id = {(customer_id % 8) + 1}",
                },
            ]
        )

    if "paid" in prompt and "khach hang" in prompt and customer_id is not None:
        cases.extend(
            [
                {
                    "name": "missing_status_filter",
                    "sql": "SELECT COUNT(*) + 1000 AS paid_count FROM orders "
                           f"WHERE customer_id = {customer_id}",
                },
                {
                    "name": "wrong_status",
                    "sql": "SELECT COUNT(*) + 1000 AS paid_count FROM orders "
                           f"WHERE customer_id = {customer_id} AND status = 'cancelled'",
                },
            ]
        )

    if "ngay dat hang gan nhat" in prompt and customer_id is not None:
        cases.append(
            {
                "name": "wrong_date_column",
                "sql": "SELECT MAX(id) + 1000 AS latest_date FROM orders "
                       f"WHERE customer_id = {customer_id}",
            }
        )

    if "dem so khach hang" in prompt and city is not None:
        cases.extend(
            [
                {
                    "name": "missing_city_filter",
                    "sql": "SELECT COUNT(*) + 1000 AS customer_count FROM customers",
                },
                {
                    "name": "wrong_city",
                    "sql": "SELECT COUNT(*) + 1000 AS customer_count FROM customers "
                           "WHERE city = 'Unknown'",
                },
            ]
        )

    if "lien ket customers" in prompt:
        cases.append(
            {
                "name": "missing_paid_filter",
                "sql": "SELECT c.city, COUNT(o.id) + 1000 AS paid_count "
                       "FROM customers c JOIN orders o ON o.customer_id = c.id "
                       "GROUP BY c.city",
            }
        )

    return cases
