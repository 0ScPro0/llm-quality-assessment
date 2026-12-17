"""Tests verifying that Alembic created the schema in the Docker database."""

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text

EXPECTED_TABLES = {
    "users",
    "tickets",
    "analyses",
    "messages",
    "ticket_status_histories",
    "analysis_criterions",
}


def test_connected_to_container_database(db_connection):
    database = db_connection.execute(text("SELECT current_database()")).scalar_one()
    assert database == "qa_llm"


def test_expected_tables_exist(db_connection):
    tables = set(
        db_connection.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
            )
        ).scalars()
    )
    assert EXPECTED_TABLES <= tables


def test_applied_revision_matches_head(db_connection):
    backend_dir = Path(__file__).resolve().parents[1]
    config = Config(str(backend_dir / "alembic.ini"))
    head = ScriptDirectory.from_config(config).get_current_head()

    applied = set(
        db_connection.execute(text("SELECT version_num FROM alembic_version")).scalars()
    )
    assert applied == {head}
