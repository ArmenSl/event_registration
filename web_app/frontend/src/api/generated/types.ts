// The records and request bodies of the backend API, generated from the domain model
// "Class_Diagram" with the backend (its api_contract.json and API.md say the same).
// Regenerating rewrites this file: put your own types elsewhere.
//
// A relation is written and read under different keys: a create/update body WRITES the
// association end with ids (`<Class>Create`), a record READ back carries the foreign-key
// column `<end>_id` of the side that holds it (`<Class>`). A name this file derives that is
// already a class or enumeration of the model gets a number (`TaskCreate2`).

export type CheckedInEnum = "YES" | "NO";
export type TicketType = "STANDARD" | "STUDENT" | "SPEAKER" | "VIP";
/** Attributes of one Registration link, sent when two records are linked. */
export interface RegistrationLinkAttributes {
  registrationDate: string;
  checkedIn: CheckedInEnum;
  notes?: string | null;
  ticketType: TicketType;
}

/** One Registration link in a create body: the linked record's id and the link's attributes. */
export interface RegistrationLink extends RegistrationLinkAttributes {
  target: number;
}

/** Attendee as every read returns it. */
export interface Attendee {
  id: number;
  createdAt: string;
  email: string;
  name: string;
  organisationName: string | null;
  organisation_id: number | null;
}

/** The body that creates or updates Attendee (PUT replaces every field). */
export interface AttendeeCreate {
  email: string;
  name: string;
  organisationName?: string | null;
  attendeeEvent?: (number | RegistrationLink)[] | null;
  organisation?: number | null;
}

/** Attendee with its related records (GET /attendee/?detailed=true). */
export interface AttendeeDetailed extends Attendee {
  organisation: Organisation | null;
  attendeeEvent_links: Registration[];
  attendeeEvent: Event[];
}

/** Filters of GET /attendee/search/: text matches a substring, any other value exactly. */
export interface AttendeeSearch {
  email?: string;
  name?: string;
  organisationName?: string;
}

/** Event as every read returns it. */
export interface Event {
  id: number;
  capacity: number;
  createdAt: string;
  date: string;
  title: string;
  venueNote: string | null;
  organiser_id: number;
  venue_id: number;
}

/** The body that creates or updates Event (PUT replaces every field). */
export interface EventCreate {
  capacity: number;
  date: string;
  title: string;
  venueNote?: string | null;
  attendees?: (number | RegistrationLink)[] | null;
  organiser: number;
  venue: number;
}

/** Event with its related records (GET /event/?detailed=true). */
export interface EventDetailed extends Event {
  organiser: Organiser | null;
  venue: Venue | null;
  attendees_links: Registration[];
  attendees: Attendee[];
}

/** Filters of GET /event/search/: text matches a substring, any other value exactly. */
export interface EventSearch {
  capacity?: number;
  title?: string;
  venueNote?: string;
}

/** Organisation as every read returns it. */
export interface Organisation {
  id: number;
  address: string | null;
  contactEmail: string | null;
  name: string;
}

/** The body that creates or updates Organisation (PUT replaces every field). */
export interface OrganisationCreate {
  address?: string | null;
  contactEmail?: string | null;
  name: string;
  attendees?: number[] | null;
}

/** Organisation with its related records (GET /organisation/?detailed=true). */
export interface OrganisationDetailed extends Organisation {
  attendees: Attendee[];
}

/** Filters of GET /organisation/search/: text matches a substring, any other value exactly. */
export interface OrganisationSearch {
  address?: string;
  contactEmail?: string;
  name?: string;
}

/** Organiser as every read returns it. */
export interface Organiser {
  id: number;
  createdAt: string;
  email: string;
  name: string;
  phone: string | null;
}

/** The body that creates or updates Organiser (PUT replaces every field). */
export interface OrganiserCreate {
  email: string;
  name: string;
  phone?: string | null;
  events?: number[] | null;
}

/** Organiser with its related records (GET /organiser/?detailed=true). */
export interface OrganiserDetailed extends Organiser {
  events: Event[];
}

/** Filters of GET /organiser/search/: text matches a substring, any other value exactly. */
export interface OrganiserSearch {
  email?: string;
  name?: string;
  phone?: string;
}

/** Registration as every read returns it. */
export interface Registration {
  attendeeEvent_id: number;
  attendees_id: number;
  checkedIn: CheckedInEnum;
  notes: string | null;
  registrationDate: string;
  ticketType: TicketType;
}

/** The body that creates or updates Registration (PUT replaces every field). */
export interface RegistrationCreate {
  checkedIn: CheckedInEnum;
  notes?: string | null;
  registrationDate: string;
  ticketType: TicketType;
  attendeeEvent: number;
  attendees: number;
}

/** Filters of GET /registration/search/: text matches a substring, any other value exactly. */
export interface RegistrationSearch {
  notes?: string;
}

/** Venue as every read returns it. */
export interface Venue {
  id: number;
  address: string;
  capacity: number | null;
  contactPhone: string | null;
  name: string;
  notes: string | null;
}

/** The body that creates or updates Venue (PUT replaces every field). */
export interface VenueCreate {
  address: string;
  capacity?: number | null;
  contactPhone?: string | null;
  name: string;
  notes?: string | null;
  events?: number[] | null;
}

/** Venue with its related records (GET /venue/?detailed=true). */
export interface VenueDetailed extends Venue {
  events: Event[];
}

/** Filters of GET /venue/search/: text matches a substring, any other value exactly. */
export interface VenueSearch {
  address?: string;
  capacity?: number;
  contactPhone?: string;
  name?: string;
  notes?: string;
}
