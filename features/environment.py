"""
Behave environment configuration.

This file contains hooks that run before and after scenarios,
providing setup and teardown functionality.
"""


def before_scenario(context, scenario):
    """Initialize context before each scenario."""
    context.test_data = {}
    context.bdd_stuff = None

    if {"api", "mysql"} & set(scenario.tags):
        import mysql.connector

        from tests.integration.conftest import MYSQL_API_ROOT

        try:
            probe = mysql.connector.connect(
                host=MYSQL_API_ROOT,
                port=47335,
                database="mindsdb",
                user="mindsdb",
                connection_timeout=3,
            )
            probe.close()
        except mysql.connector.Error as exc:
            scenario.skip(f"MindsDB MySQL API is not running ({MYSQL_API_ROOT}:47335): {exc}")


def after_scenario(context, scenario):
    """Cleanup after each scenario."""
    if hasattr(context, "mysql_connection") and context.mysql_connection:
        try:
            context.mysql_connection.close()
        except Exception:
            pass
