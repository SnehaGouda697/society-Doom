"""Copy the local SQLite database into an empty PostgreSQL database."""

from sqlalchemy import create_engine, func, inspect, insert, select, text

from backend.database import DATABASE_PATH, Base, create_tables, engine
from backend import models  # noqa: F401


def migrate_sqlite_to_postgres() -> None:
    if engine.dialect.name != "postgresql":
        raise RuntimeError("Set DATABASE_URL to a PostgreSQL connection before migrating.")
    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(f"SQLite source database not found: {DATABASE_PATH}")

    source_engine = create_engine(f"sqlite:///{DATABASE_PATH.as_posix()}")
    try:
        source_tables = set(inspect(source_engine).get_table_names())
        expected_tables = {table.name for table in Base.metadata.sorted_tables}
        missing_tables = expected_tables - source_tables
        if missing_tables:
            raise RuntimeError(
                "SQLite source is missing expected tables: " + ", ".join(sorted(missing_tables))
            )

        create_tables()
        with source_engine.connect() as source_connection, engine.begin() as target_connection:
            for table in Base.metadata.sorted_tables:
                row_count = target_connection.scalar(
                    select(func.count()).select_from(table)
                )
                if row_count:
                    raise RuntimeError(
                        f"PostgreSQL table {table.name!r} is not empty; refusing to copy data."
                    )

            for table in Base.metadata.sorted_tables:
                rows = source_connection.execute(select(table)).mappings().all()
                if rows:
                    target_connection.execute(insert(table), [dict(row) for row in rows])

            for table in Base.metadata.sorted_tables:
                if "id" not in table.c or not table.c.id.primary_key:
                    continue
                maximum_id = target_connection.scalar(select(func.max(table.c.id)))
                if maximum_id is None:
                    continue

                sequence_name = target_connection.scalar(
                    text("SELECT pg_get_serial_sequence(:table_name, 'id')"),
                    {"table_name": table.name},
                )
                if sequence_name:
                    target_connection.execute(
                        text("SELECT setval(CAST(:sequence_name AS regclass), :maximum_id, true)"),
                        {"sequence_name": sequence_name, "maximum_id": maximum_id},
                    )

        print(f"Copied SQLite data from {DATABASE_PATH} to the configured PostgreSQL database.")
    finally:
        source_engine.dispose()


if __name__ == "__main__":
    migrate_sqlite_to_postgres()
