from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, BeforeValidator, field_validator


############################################
# Enumerations are defined here
############################################

class CheckedInEnum(Enum):
    YES = "YES"
    NO = "NO"

class TicketType(Enum):
    STANDARD = "STANDARD"
    STUDENT = "STUDENT"
    SPEAKER = "SPEAKER"
    VIP = "VIP"

############################################
# Association-class link payloads
############################################

class RegistrationLinkCreate(BaseModel):
    target: int  # primary key of the linked entity
    registrationDate: Optional[datetime] = None
    checkedIn: Optional[CheckedInEnum] = None
    notes: Optional[str] = None
    ticketType: Optional[TicketType] = None

############################################
# Classes are defined here
############################################
class VenueCreate(BaseModel):
    address: str
    capacity: Optional[int] = None
    contactPhone: Optional[str] = None
    name: str
    notes: Optional[str] = None

    @field_validator('address', 'name')
    @classmethod
    def validate_Venue_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class RegistrationCreate(BaseModel):
    checkedIn: Optional[CheckedInEnum] = None
    notes: Optional[str] = None
    registrationDate: Optional[datetime] = None
    ticketType: Optional[TicketType] = None
    attendeeEvent: int  # association end -> Event primary key
    attendees: int  # association end -> Participant primary key

    @field_validator('checkedIn', 'ticketType')
    @classmethod
    def validate_enum_member(cls, v):
        """R12/R13: only genuine CheckedInEnum / TicketType members survive.

        A JSON body always carries strings, so without this check the enums
        above would accept any string; the router then rejects anything that
        is not one of the model's literals with 422.
        """
        if v is not None and not isinstance(v, Enum):
            raise ValueError("must be one of the model's enum literals")
        return v


class OrganiserCreate(BaseModel):
    email: str
    name: str
    phone: Optional[str] = None

    @field_validator('email', 'name')
    @classmethod
    def validate_Organiser_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class OrganisationCreate(BaseModel):
    address: Optional[str] = None
    contactEmail: Optional[str] = None
    name: str

    @field_validator('name')
    @classmethod
    def validate_Organisation_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class EventCreate(BaseModel):
    capacity: int
    date: datetime
    title: str
    venueNote: Optional[str] = None
    attendees: Optional[List[Union["RegistrationLinkCreate", int]]] = None  # via association class (optional)
    organiser: Optional[int] = None  # optional Organiser record; events can be managed directly
    venue: str  # plain required text, per the specification

    @field_validator('title', 'venue')
    @classmethod
    def validate_Event_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


class ParticipantCreate(BaseModel):
    email: str
    name: str
    organisation: Optional[str] = None  # plain optional text, per the specification
    attendeeEvent: Optional[List[Union["RegistrationLinkCreate", int]]] = None  # via association class (optional)

    @field_validator('email', 'name')
    @classmethod
    def validate_Participant_text_not_blank(cls, v):
        """A required text attribute must not be empty or only whitespace."""
        if not v.strip():
            raise ValueError("must not be empty")
        return v


