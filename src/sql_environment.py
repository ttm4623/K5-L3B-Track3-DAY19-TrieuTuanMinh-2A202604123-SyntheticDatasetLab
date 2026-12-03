"""Small SQL environment for the LAB 19 dataset."""

from __future__ import annotations

import random
import sqlite3
from dataclasses import dataclass
from datetime import date, timedelta


SCHEMA = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);
"""


@dataclass(frozen=True)
class SQLTask:
    seed: int
    prompt: str
    expected_sql: str


class SQLEnvironment:
    """Seeded SQLite environment with reset, step, and trajectory support."""

    def __init__(self, seed: int = 0):
        self.seed = seed
        self.task: SQLTask | None = None
        self.trajectory: list[str] = []
        self.connection: sqlite3.Connection | None = None

    def reset(self, seed: int | None = None) -> SQLTask:
        if seed is not None:
            self.seed = seed

        rng = random.Random(self.seed)
        if self.connection is not None:
            self.connection.close()

        self.connection = sqlite3.connect(":memory:")
        self.connection.executescript(SCHEMA)
        self._populate(rng)
        self.trajectory = []
        self.task = self._make_task(rng)
        return self.task

    def _populate(self, rng: random.Random) -> None:
        assert self.connection is not None
        cities = ["Ha Noi", "Hue", "Da Nang", "Can Tho"]
        names = ["An", "Binh", "Chi", "Duc", "Hoa", "Lan", "Minh", "Nga"]
        for customer_id in range(1, 9):
            city = rng.choice(cities)
            self.connection.execute(
                "INSERT INTO customers VALUES (?, ?, ?)",
                (customer_id, names[customer_id - 1], city),
            )

        base = date(2026, 1, 1)
        order_id = 1
        for customer_id in range(1, 9):
            for _ in range(rng.randint(2, 6)):
                order_id += 1
                order_date = base + timedelta(days=rng.randint(0, 89))
                amount = rng.randint(50, 500)
                status = rng.choice(["paid", "paid", "pending", "cancelled"])
                self.connection.execute(
                    "INSERT INTO orders VALUES (?, ?, ?, ?, ?)",
                    (order_id, customer_id, amount, order_date.isoformat(), status),
                )
        self.connection.commit()

    def _make_task(self, rng: random.Random) -> SQLTask:
        customer_id = rng.randint(1, 8)
        city = self._get_city(customer_id)

        templates = [
            (
                f"Tinh tong so tien cua tat ca don hang cua khach hang {customer_id} "
                f"(chi dung cot amount va bang orders).",
                f"SELECT SUM(amount) AS total FROM orders "
                f"WHERE customer_id = {customer_id}",
            ),
            (
                f"Dem cac don hang co trang thai 'paid' cua khach hang {customer_id}.",
                f"SELECT COUNT(*) AS paid_count FROM orders "
                f"WHERE customer_id = {customer_id} AND status = 'paid'",
            ),
            (
                f"Tim ngay dat hang gan nhat cua khach hang {customer_id}.",
                f"SELECT MAX(order_date) AS latest_date FROM orders "
                f"WHERE customer_id = {customer_id}",
            ),
            (
                f"Dem so khach hang o thanh pho {city}.",
                f"SELECT COUNT(*) AS customer_count FROM customers "
                f"WHERE city = '{city}'",
            ),
            (
                "Lien ket customers va orders, roi dem so don hang paid cua tung thanh pho.",
                "SELECT c.city, COUNT(o.id) AS paid_count "
                "FROM customers c JOIN orders o ON o.customer_id = c.id "
                "WHERE o.status = 'paid' GROUP BY c.city",
            ),
        ]
        prompt, expected_sql = rng.choice(templates)
        return SQLTask(seed=self.seed, prompt=prompt, expected_sql=expected_sql)

    def _get_city(self, customer_id: int) -> str:
        assert self.connection is not None
        row = self.connection.execute(
            "SELECT city FROM customers WHERE id = ?", (customer_id,)
        ).fetchone()
        return row[0]

    def step(self, sql: str) -> dict:
        self.trajectory.append(sql)
        from .verifier import verify_sql

        assert self.connection is not None
        assert self.task is not None
        return verify_sql(self.connection, sql, self.task)

    def close(self) -> None:
        if self.connection is not None:
            self.connection.close()
            self.connection = None
