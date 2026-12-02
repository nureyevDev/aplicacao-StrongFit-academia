import sqlite3
from pathlib import Path

import pytest


CAMINHO_SCHEMA = (
    Path(__file__)
    .resolve()
    .parent
    .parent
    / "strongfit"
    / "schema.sql"
)


@pytest.fixture
def conexao():
    banco = sqlite3.connect(
        ":memory:"
    )

    banco.row_factory = sqlite3.Row

    banco.execute(
        "PRAGMA foreign_keys = ON"
    )

    esquema = CAMINHO_SCHEMA.read_text(
        encoding="utf-8"
    )

    banco.executescript(esquema)

    yield banco

    banco.close()