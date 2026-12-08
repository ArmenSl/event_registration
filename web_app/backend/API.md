# Class_Diagram API

Generated from the domain model, like `api_contract.json` (the same facts, machine-readable) and the
frontend's typed client `src/api/generated/client.ts`. Regenerating the backend rewrites this file.

- Base URL: `VITE_API_URL` (default `http://localhost:8000`). Paths end with `/` except `/health` and `/statistics`.
- A relation is WRITTEN by its end name holding ids (`project: 3`, `tags: [1, 2]`) and READ back as a
  foreign-key column (`project_id`) on the record that holds it; lists of related records come from the
  relation routes or `?detailed=true`.
- Errors: a route's own error is `{"error": str, "message": str | object, "detail": str | object}` (show `detail`);
  request validation (422) is `{"detail": [{"loc": [..., field], "msg": str, "type": str}]}`;
  an unexpected failure is a plain-text 500 `Internal Server Error`.

## Enumerations

- `CheckedInEnum`: "YES" | "NO"
- `TicketType`: "STANDARD" | "STUDENT" | "SPEAKER" | "VIP"

## Event

- Primary key `id` (int); path parameter `event_id` (int).
- Record (what reads return): `id` int, `capacity` int, `createdAt` datetime, `date` datetime, `title` str, `venueNote` str | null, `organiser_id` int, `venue_id` int
- `EventCreate` (POST and PUT body; PUT replaces every field): `capacity` (int, required), `date` (datetime, required), `title` (str, required), `venueNote` (str, optional, nullable), `attendees` (int or Registration link[], optional, nullable), `organiser` (int, required), `venue` (int, required)
- `?detailed=true` adds: `organiser` Organiser | null, `venue` Venue | null, `attendees_links` Registration[], `attendees` Participant[]

- `GET /event/`; query `detailed` bool = false -> `Event[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /event/count/` -> `{"count": int}`
- `GET /event/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Event[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /event/search/`; query `capacity` int, `title` str (substring match), `venueNote` str (substring match) -> `Event[]` (a JSON array)
- `GET /event/{event_id}/` -> `{"event": Event, "attendees_ids": int[]}` (the record is under `"event"`)
- `POST /event/`; body `EventCreate` -> `{"event": Event, "attendees_ids": int[]}` (the record is under `"event"`)
- `POST /event/bulk/`; body `EventCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /event/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /event/{event_id}/`; body `EventCreate` -> `{"event": Event, "attendees_ids": int[]}` (the record is under `"event"`)
- `DELETE /event/{event_id}/` -> `Event` record
- `POST /event/{event_id}/attendees/{participant_id}/`; body (optional) `registrationDate` (datetime, required), `checkedIn` ("YES" | "NO", required), `notes` (str, optional, nullable), `ticketType` ("STANDARD" | "STUDENT" | "SPEAKER" | "VIP", required) -> `{"message": str}`
- `DELETE /event/{event_id}/attendees/{participant_id}/` -> `{"message": str}`
- `GET /event/{event_id}/attendees/` -> `{"event_id": id, "attendees_count": int, "attendees": Participant[], "attendees_links": Registration[]}`

## Organisation

- Primary key `id` (int); path parameter `organisation_id` (int).
- Record (what reads return): `id` int, `address` str | null, `contactEmail` str | null, `name` str
- `OrganisationCreate` (POST and PUT body; PUT replaces every field): `address` (str, optional, nullable), `contactEmail` (str, optional, nullable), `name` (str, required), `attendees` (int[], optional, nullable)
- `?detailed=true` adds: `attendees` Participant[]

- `GET /organisation/`; query `detailed` bool = false -> `Organisation[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /organisation/count/` -> `{"count": int}`
- `GET /organisation/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Organisation[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /organisation/search/`; query `address` str (substring match), `contactEmail` str (substring match), `name` str (substring match) -> `Organisation[]` (a JSON array)
- `GET /organisation/{organisation_id}/` -> `{"organisation": Organisation, "attendees_ids": int[]}` (the record is under `"organisation"`)
- `POST /organisation/`; body `OrganisationCreate` -> `{"organisation": Organisation, "attendees_ids": int[]}` (the record is under `"organisation"`)
- `POST /organisation/bulk/`; body `OrganisationCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /organisation/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /organisation/{organisation_id}/`; body `OrganisationCreate` -> `{"organisation": Organisation, "attendees_ids": int[]}` (the record is under `"organisation"`)
- `DELETE /organisation/{organisation_id}/` -> `Organisation` record
- `GET /organisation/{organisation_id}/attendees/` -> `{"organisation_id": id, "attendees_count": int, "attendees": Participant[]}`

## Organiser

- Primary key `id` (int); path parameter `organiser_id` (int).
- Record (what reads return): `id` int, `createdAt` datetime, `email` str, `name` str, `phone` str | null
- `OrganiserCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `phone` (str, optional, nullable), `events` (int[], optional, nullable)
- `?detailed=true` adds: `events` Event[]

- `GET /organiser/`; query `detailed` bool = false -> `Organiser[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /organiser/count/` -> `{"count": int}`
- `GET /organiser/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Organiser[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /organiser/search/`; query `email` str (substring match), `name` str (substring match), `phone` str (substring match) -> `Organiser[]` (a JSON array)
- `GET /organiser/{organiser_id}/` -> `{"organiser": Organiser, "events_ids": int[]}` (the record is under `"organiser"`)
- `POST /organiser/`; body `OrganiserCreate` -> `{"organiser": Organiser, "events_ids": int[]}` (the record is under `"organiser"`)
- `POST /organiser/bulk/`; body `OrganiserCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /organiser/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /organiser/{organiser_id}/`; body `OrganiserCreate` -> `{"organiser": Organiser, "events_ids": int[]}` (the record is under `"organiser"`)
- `DELETE /organiser/{organiser_id}/` -> `Organiser` record
- `GET /organiser/{organiser_id}/events/` -> `{"organiser_id": id, "events_count": int, "events": Event[]}`

## Participant

- Primary key `id` (int); path parameter `participant_id` (int).
- Record (what reads return): `id` int, `createdAt` datetime, `email` str, `name` str, `organisationName` str | null, `organisation_id` int | null
- `ParticipantCreate` (POST and PUT body; PUT replaces every field): `email` (str, required), `name` (str, required), `organisationName` (str, optional, nullable), `attendeeEvent` (int or Registration link[], optional, nullable), `organisation` (int, optional, nullable)
- `?detailed=true` adds: `organisation` Organisation | null, `attendeeEvent_links` Registration[], `attendeeEvent` Event[]

- `GET /participant/`; query `detailed` bool = false -> `Participant[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /participant/count/` -> `{"count": int}`
- `GET /participant/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Participant[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /participant/search/`; query `email` str (substring match), `name` str (substring match), `organisationName` str (substring match) -> `Participant[]` (a JSON array)
- `GET /participant/{participant_id}/` -> `{"participant": Participant, "attendeeEvent_ids": int[]}` (the record is under `"participant"`)
- `POST /participant/`; body `ParticipantCreate` -> `{"participant": Participant, "attendeeEvent_ids": int[]}` (the record is under `"participant"`)
- `POST /participant/bulk/`; body `ParticipantCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /participant/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /participant/{participant_id}/`; body `ParticipantCreate` -> `{"participant": Participant, "attendeeEvent_ids": int[]}` (the record is under `"participant"`)
- `DELETE /participant/{participant_id}/` -> `Participant` record
- `POST /participant/{participant_id}/attendeeEvent/{event_id}/`; body (optional) `registrationDate` (datetime, required), `checkedIn` ("YES" | "NO", required), `notes` (str, optional, nullable), `ticketType` ("STANDARD" | "STUDENT" | "SPEAKER" | "VIP", required) -> `{"message": str}`
- `DELETE /participant/{participant_id}/attendeeEvent/{event_id}/` -> `{"message": str}`
- `GET /participant/{participant_id}/attendeeEvent/` -> `{"participant_id": id, "attendeeEvent_count": int, "attendeeEvent": Event[], "attendeeEvent_links": Registration[]}`

## Registration

- Primary key `id` (int); path parameter `attendeeEvent_id` (int), `attendees_id` (int). Association class: addressed by both ends.
- Record (what reads return): `attendeeEvent_id` int, `attendees_id` int, `checkedIn` "YES" | "NO", `notes` str | null, `registrationDate` datetime, `ticketType` "STANDARD" | "STUDENT" | "SPEAKER" | "VIP"
- `RegistrationCreate` (POST and PUT body; PUT replaces every field): `checkedIn` ("YES" | "NO", required), `notes` (str, optional, nullable), `registrationDate` (datetime, required), `ticketType` ("STANDARD" | "STUDENT" | "SPEAKER" | "VIP", required), `attendeeEvent` (int, required), `attendees` (int, required)

- `GET /registration/` -> `Registration[]` (a JSON array)
- `GET /registration/count/` -> `{"count": int}`
- `GET /registration/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Registration[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /registration/search/`; query `notes` str (substring match) -> `Registration[]` (a JSON array)
- `GET /registration/{attendeeEvent_id}/{attendees_id}/` -> `Registration` record
- `POST /registration/`; body `RegistrationCreate` -> `Registration` record
- `PUT /registration/{attendeeEvent_id}/{attendees_id}/`; body `RegistrationCreate` -> `Registration` record
- `DELETE /registration/{attendeeEvent_id}/{attendees_id}/` -> `Registration` record

## Venue

- Primary key `id` (int); path parameter `venue_id` (int).
- Record (what reads return): `id` int, `address` str, `capacity` int | null, `contactPhone` str | null, `name` str, `notes` str | null
- `VenueCreate` (POST and PUT body; PUT replaces every field): `address` (str, required), `capacity` (int, optional, nullable), `contactPhone` (str, optional, nullable), `name` (str, required), `notes` (str, optional, nullable), `events` (int[], optional, nullable)
- `?detailed=true` adds: `events` Event[]

- `GET /venue/`; query `detailed` bool = false -> `Venue[]` (a JSON array); with `?detailed=true` each record also carries its relations (see the class)
- `GET /venue/count/` -> `{"count": int}`
- `GET /venue/paginated/`; query `skip` int = 0, `limit` int = 100, `detailed` bool = false -> `{"total": int, "skip": int, "limit": int, "data": Venue[]}`; with `detailed=true` and relations each item of `data` is shaped like GET by id
- `GET /venue/search/`; query `address` str (substring match), `capacity` int, `contactPhone` str (substring match), `name` str (substring match), `notes` str (substring match) -> `Venue[]` (a JSON array)
- `GET /venue/{venue_id}/` -> `{"venue": Venue, "events_ids": int[]}` (the record is under `"venue"`)
- `POST /venue/`; body `VenueCreate` -> `{"venue": Venue, "events_ids": int[]}` (the record is under `"venue"`)
- `POST /venue/bulk/`; body `VenueCreate[]` (a JSON array) -> `{"created_count": int, "created_ids": int[], "message": str}`
- `DELETE /venue/bulk/`; body `int[]` (a JSON array of ids) -> `{"deleted_count": int, "not_found": int[], "message": str}`
- `PUT /venue/{venue_id}/`; body `VenueCreate` -> `{"venue": Venue, "events_ids": int[]}` (the record is under `"venue"`)
- `DELETE /venue/{venue_id}/` -> `Venue` record
- `GET /venue/{venue_id}/events/` -> `{"venue_id": id, "events_count": int, "events": Event[]}`

## System

- `GET /` -> `{"name": str, "version": str, "status": str}`
- `GET /health` -> `{"status": str, "timestamp": str, "database": str}`
- `GET /statistics` -> `{"<class>_count": int, ..., "total_entities": int}`
