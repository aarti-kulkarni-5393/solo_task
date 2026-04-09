"""Direct REST API helpers for test setup and teardown.

Bypasses the UI to seed/clean data quickly, keeping tests fast and isolated.
"""

import requests

API_BASE = "http://localhost:4000"


def api_create_employee(name: str, email: str, position: str) -> dict:
    """Create an employee via the backend API and return the created record."""
    response = requests.post(
        f"{API_BASE}/employees",
        json={"name": name, "email": email, "position": position},
        timeout=5,
    )
    response.raise_for_status()
    return response.json()


def api_delete_employee(employee_id: int) -> None:
    """Delete an employee by ID via the backend API."""
    response = requests.delete(
        f"{API_BASE}/employees/{employee_id}",
        timeout=5,
    )
    response.raise_for_status()


def api_get_all_employees() -> list[dict]:
    """Fetch all employees from the backend API."""
    response = requests.get(f"{API_BASE}/employees", timeout=5)
    response.raise_for_status()
    return response.json()


def api_cleanup_all_employees() -> None:
    """Delete every employee in the database. Use in teardown."""
    for emp in api_get_all_employees():
        api_delete_employee(emp["id"])
