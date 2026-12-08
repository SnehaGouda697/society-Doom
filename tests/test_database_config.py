import os
import unittest
from unittest.mock import patch

from backend.database import DATABASE_PATH, get_database_url


class DatabaseUrlTests(unittest.TestCase):
    def test_defaults_to_local_sqlite_database(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(get_database_url(), f"sqlite:///{DATABASE_PATH.as_posix()}")

    def test_converts_postgres_url_for_psycopg_driver(self):
        with patch.dict(os.environ, {"DATABASE_URL": "postgres://user:pass@host/db"}):
            self.assertEqual(
                get_database_url(),
                "postgresql+psycopg://user:pass@host/db",
            )

    def test_converts_postgresql_url_for_psycopg_driver(self):
        with patch.dict(os.environ, {"DATABASE_URL": "postgresql://user:pass@host/db"}):
            self.assertEqual(
                get_database_url(),
                "postgresql+psycopg://user:pass@host/db",
            )

    def test_preserves_other_database_urls(self):
        configured_url = "sqlite:///custom.db"
        with patch.dict(os.environ, {"DATABASE_URL": configured_url}):
            self.assertEqual(get_database_url(), configured_url)


if __name__ == "__main__":
    unittest.main()
