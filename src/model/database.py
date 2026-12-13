import psycopg
from psycopg.rows import dict_row
from src.config import DbConfig


class DatabaseConnection:
    def __init__(self, config: DbConfig):
        self._config = config

    def get_connection(self) -> psycopg.Connection:
        return psycopg.connect(self._config.conninfo(), row_factory=dict_row)
