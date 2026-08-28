import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config

from app import db


def table_names(database_path: Path) -> set[str]:
    with sqlite3.connect(database_path) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    return {row[0] for row in rows}


def test_alembic_upgrade_and_downgrade_round_trip(
    tmp_path: Path,
    monkeypatch,
) -> None:
    database_path = tmp_path / "migration_test.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    alembic_config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    monkeypatch.setattr(db, "DATABASE_URL", database_url)

    command.upgrade(alembic_config, "head")

    upgraded_tables = table_names(database_path)
    assert "influencers" in upgraded_tables
    assert "influencer_platforms" in upgraded_tables
    assert "influencer_crops" in upgraded_tables
    assert "campaigns" in upgraded_tables
    assert "campaign_target_regions" in upgraded_tables
    assert "collaborations" in upgraded_tables

    command.downgrade(alembic_config, "base")

    downgraded_tables = table_names(database_path)
    assert "influencers" not in downgraded_tables
    assert "influencer_platforms" not in downgraded_tables
    assert "influencer_crops" not in downgraded_tables
    assert "campaigns" not in downgraded_tables
    assert "collaborations" not in downgraded_tables
