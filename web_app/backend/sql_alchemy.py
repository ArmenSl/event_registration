import enum
import os
# Both spellings are bound on purpose. Generated code uses the trailing-
# underscore aliases so a modelled class named List, Optional or DateTime
# cannot shadow them. The PLAIN names are imported too because this file is
# routinely edited afterwards by an LLM, which writes ordinary Python and has
# no reason to know about the aliasing convention; without the plain names
# such edits fail to import:
#
#     Mapped_[Optional[int]]        undefined name 'Optional'
#     mapped_column(DateTime())     undefined name 'DateTime'
#
# so every aliased name below is bound both ways.
from typing import List, Optional, List as List_, Optional as Optional_
from sqlalchemy import (
    create_engine, Enum, UniqueConstraint as _UniqueConstraint, event as _sa_event,
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, Interval,
    PickleType, String, Table, Text, Time,
    Column as Column_, ForeignKey as ForeignKey_, Table as Table_,
    Text as Text_, Boolean as Boolean_, String as String_, Date as Date_,
    Time as Time_, DateTime as DateTime_, Float as Float_, Integer as Integer_,
    Interval as Interval_, PickleType as PickleType_,
)
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, Mapped as Mapped_, mapped_column,
    relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date, timedelta as dt_timedelta
from uuid import uuid4 as _uuid4


def _new_str_id() -> str:
    """Server-side surrogate for string primary keys named ``id``.

    A string PK has no autoincrement; without a default every INSERT dies
    on NOT NULL (the id is in nobody's hands: create schemas rightly
    exclude the server-owned ``id``, so the server must mint it).
    """
    return _uuid4().hex


def _configure_sqlite_engine(engine):
    """Enforce declared foreign keys on every SQLite connection."""
    if engine.dialect.name == "sqlite":
        @_sa_event.listens_for(engine, "connect")
        def _enable_foreign_keys(connection, _record):
            previous_autocommit = getattr(connection, "autocommit", None)
            if previous_autocommit is not None:
                connection.autocommit = True
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()
                if previous_autocommit is not None:
                    connection.autocommit = previous_autocommit


class Base(DeclarativeBase):
    pass

# Definitions of Enumerations
class CheckedInEnum(enum.Enum):
    YES = "YES"
    NO = "NO"

class TicketType(enum.Enum):
    STANDARD = "STANDARD"
    STUDENT = "STUDENT"
    SPEAKER = "SPEAKER"
    VIP = "VIP"


# Tables definition for many-to-many relationships

# Tables definition
class Venue(Base):
    __tablename__ = "venue"
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    address: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    capacity: Mapped_[Optional_[int]] = mapped_column(Integer_, nullable=True)
    contactPhone: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    notes: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)

class Organiser(Base):
    __tablename__ = "organiser"
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    email: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    phone: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    createdAt: Mapped_[dt_datetime] = mapped_column(DateTime_, default=dt_datetime.now)

class Organisation(Base):
    __tablename__ = "organisation"
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    address: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    contactEmail: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)

class Event(Base):
    __tablename__ = "event"
    id: Mapped_[int] = mapped_column(primary_key=True)
    title: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    date: Mapped_[dt_datetime] = mapped_column(DateTime_)
    capacity: Mapped_[int] = mapped_column(Integer_)
    venueNote: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    createdAt: Mapped_[dt_datetime] = mapped_column(DateTime_, default=dt_datetime.now)
    # Per the specification, an event's venue is a plain required text field
    # ("events (title, date, venue, capacity)"), not a link to a Venue record.
    venue: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    organiser_id: Mapped_[Optional_[int]] = mapped_column(ForeignKey_("organiser.id"), nullable=True)

class Participant(Base):
    __tablename__ = "participant"
    id: Mapped_[int] = mapped_column(primary_key=True)
    name: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    email: Mapped_[str] = mapped_column(Text_().with_variant(String_(4000), "oracle"))
    # Per the specification, an attendee's organisation is a plain optional
    # text field ("attendees (name, email, organisation)"). Renamed from the
    # model's organisationName; the Organisation entity link is no longer used.
    organisation: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    createdAt: Mapped_[dt_datetime] = mapped_column(DateTime_, default=dt_datetime.now)

class Registration(Base):
    __tablename__ = "registration"
    attendeeEvent_id: Mapped_[int] = mapped_column(ForeignKey_("event.id"), primary_key=True)
    attendees_id: Mapped_[int] = mapped_column(ForeignKey_("participant.id"), primary_key=True)
    registrationDate: Mapped_[dt_datetime] = mapped_column(DateTime_, default=dt_datetime.now)
    checkedIn: Mapped_[CheckedInEnum] = mapped_column(Enum(CheckedInEnum), default=CheckedInEnum.NO)
    notes: Mapped_[Optional_[str]] = mapped_column(Text_().with_variant(String_(4000), "oracle"), nullable=True)
    ticketType: Mapped_[TicketType] = mapped_column(Enum(TicketType), default=TicketType.STANDARD)


#--- Relationships of the organiser table
Organiser.events: Mapped_[List_["Event"]] = relationship("Event", back_populates="organiser", foreign_keys=[Event.organiser_id])

Event.organiser: Mapped_[Optional_["Organiser"]] = relationship("Organiser", back_populates="events", uselist=False, foreign_keys=[Event.organiser_id])
#--- Relationships for association class Registration
Registration.attendeeEvent: Mapped_["Event"] = relationship("Event", back_populates="registrations")
Event.registrations: Mapped_[List_["Registration"]] = relationship("Registration", back_populates="attendeeEvent", cascade="all, delete-orphan")
Registration.attendees: Mapped_["Participant"] = relationship("Participant", back_populates="registrations")
Participant.registrations: Mapped_[List_["Registration"]] = relationship("Registration", back_populates="attendees", cascade="all, delete-orphan")
Participant.attendeeEvent: Mapped_[List_["Event"]] = relationship("Event", secondary=Registration.__table__, viewonly=True)
Event.attendees: Mapped_[List_["Participant"]] = relationship("Participant", secondary=Registration.__table__, viewonly=True)

# Database connection (override the default with the DATABASE_URL environment variable)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")  # SQLite connection
engine = create_engine(DATABASE_URL)
_configure_sqlite_engine(engine)

if __name__ == "__main__":
    # Create tables in the database only when this module is executed directly,
    # so importing it never touches the database as a side effect.
    if DATABASE_URL.startswith("sqlite"):
        os.makedirs("data", exist_ok=True)  # folder for the default SQLite database
    Base.metadata.create_all(engine, checkfirst=True)