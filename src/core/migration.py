
from alembic.config import Config

from alembic import command


def get_alembic_config(db_url: str | None = None) -> Config:
    alembic_cfg = Config("alembic.ini")
    if db_url:
        alembic_cfg.set_main_option("sqlalchemy.url", db_url)
    return alembic_cfg


def run_migrations(db_url: str | None = None) -> None:
    alembic_cfg = get_alembic_config(db_url)
    command.upgrade(alembic_cfg, "head")


def create_migration(message: str) -> None:
    alembic_cfg = get_alembic_config()
    command.revision(alembic_cfg, autogenerate=True, message=message)
