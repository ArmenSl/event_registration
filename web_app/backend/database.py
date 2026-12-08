import os
import logging
import re
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sql_alchemy import Base, _configure_sqlite_engine

logger = logging.getLogger(__name__)

############################################
#
#   Initialize the database
#
############################################

def init_db():
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")
    # check_same_thread is a SQLite-only argument; do not pass it to other drivers
    connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}
    if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
        # Folder for the default local SQLite database; other DBMS need no local directory
        os.makedirs("data", exist_ok=True)
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args=connect_args,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    _configure_sqlite_engine(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    _migrate_plain_fields(engine)
    return SessionLocal


def _migrate_plain_fields(engine):
    """Bring an existing SQLite database up to the current schema.

    create_all never alters existing tables. The specification turned
    Event.venue into a plain required text column and Attendee.organisation
    (formerly organisationName) into a plain optional text column, so older
    databases get the new columns here instead of failing on insert.
    """
    if engine.dialect.name != "sqlite":
        return
    from sqlalchemy import inspect as sa_inspect, text as sa_text
    insp = sa_inspect(engine)
    with engine.begin() as conn:
        if "event" in insp.get_table_names():
            event_cols = {c["name"] for c in insp.get_columns("event")}
            if "venue" not in event_cols:
                conn.execute(sa_text("ALTER TABLE event ADD COLUMN venue TEXT NOT NULL DEFAULT ''"))
                if "venue_id" in event_cols:
                    conn.execute(sa_text(
                        "UPDATE event SET venue = COALESCE((SELECT name FROM venue WHERE venue.id = event.venue_id), '')"
                    ))
            if "organiser_id" in event_cols:
                # The organiser link is now optional: rebuild the table only when
                # its column still carries the old NOT NULL constraint.
                organiser_col = next(c for c in insp.get_columns("event") if c["name"] == "organiser_id")
                if not organiser_col.get("nullable", True):
                    conn.execute(sa_text("PRAGMA foreign_keys=OFF"))
                    conn.execute(sa_text(
                        "CREATE TABLE event_migrated ("
                        "id INTEGER NOT NULL PRIMARY KEY, "
                        "title TEXT NOT NULL, "
                        "date DATETIME NOT NULL, "
                        "capacity INTEGER NOT NULL, "
                        "venueNote TEXT, "
                        "createdAt DATETIME, "
                        "venue TEXT NOT NULL DEFAULT '', "
                        "organiser_id INTEGER REFERENCES organiser(id))"
                    ))
                    conn.execute(sa_text(
                        "INSERT INTO event_migrated (id, title, date, capacity, venueNote, createdAt, venue, organiser_id) "
                        "SELECT id, title, date, capacity, venueNote, createdAt, venue, organiser_id FROM event"
                    ))
                    conn.execute(sa_text("DROP TABLE event"))
                    conn.execute(sa_text("ALTER TABLE event_migrated RENAME TO event"))
                    conn.execute(sa_text("PRAGMA foreign_keys=ON"))
        if "attendee" in insp.get_table_names():
            attendee_cols = {c["name"] for c in insp.get_columns("attendee")}
            if "organisation" not in attendee_cols:
                conn.execute(sa_text("ALTER TABLE attendee ADD COLUMN organisation TEXT"))
                if "organisationName" in attendee_cols:
                    conn.execute(sa_text("UPDATE attendee SET organisation = organisationName"))

# Initialize database session
SessionLocal = init_db()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as exc:
        db.rollback()
        # A 4xx answer is the client's mistake, not a failure of the server.
        client_error = isinstance(exc, RequestValidationError) or (
            isinstance(exc, HTTPException) and exc.status_code < 500)
        if not client_error:
            logger.error("Database session rollback due to exception")
        raise
    finally:
        db.close()


def integrity_error_detail(exc) -> str:
    """What a constraint violation tells the client.

    A duplicate value or a broken reference gets a sentence, naming the class
    and field when the driver names them. Any other violation keeps the first
    line of the driver's text, which classifies it ("NOT NULL constraint
    failed: book.title"). PostgreSQL's DETAIL line and those after it can
    carry the values of the rejected row, in any language.
    """
    driver_text = str(getattr(exc, "orig", exc))
    lowered = driver_text.lower()
    if any(phrase in lowered for phrase in ("unique constraint", "duplicate key", "duplicate entry")):
        class_names = {mapper.local_table.name: mapper.class_.__name__ for mapper in Base.registry.mappers}
        fields = [
            (class_names.get(table.name, table.name), column.name)
            for table in Base.metadata.tables.values()
            for column in table.columns
            if re.search(rf"(?<![\w.]){re.escape(table.name)}\.{re.escape(column.name)}(?!\w)", driver_text)
            or f'"{table.name}_{column.name}_key"' in driver_text
        ]
        if len(fields) == 1:
            return f"{fields[0][0]} with this {fields[0][1]} already exists"
        return "A record with the same values already exists"
    if "foreign key constraint" in lowered:
        return "The record refers to a record that does not exist, or another record still refers to it"
    return re.split(r"\n|\s*DETAIL:", driver_text, maxsplit=1)[0]
