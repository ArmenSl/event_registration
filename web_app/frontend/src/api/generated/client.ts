// The typed client of the backend API, generated from the domain model "Class_Diagram".
// The backend generated with every HTTP method (as the web app generator does) serves exactly these
// routes; its api_contract.json and API.md describe them. Regenerating rewrites this file: put your
// own calls elsewhere.
//
// Every function returns the plain value: a record, an array of records, a count. The
// backend's wrappers (`{"task": ..., "tag_ids": [...]}`, `{"tags_count": ..., "tags": [...]}`,
// `{"params": {...}}`) never reach the caller. Every failure is thrown as one ApiError.
// Requests go through axios, so the app's axios defaults and interceptors apply to them.
//
// The names this file fixes start with "api"/"Api"/"API" and never end in "Api"; the objects
// generated per class end in "Api" (`taskApi`), so no class name can collide with them.
import axios from "axios";
import type * as T from "./types";

/** The backend's address (VITE_API_URL, without a trailing slash): the one place it is defined. */
export const API_BASE_URL: string = String(import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/+$/, "");

/** GET /<class>/paginated/. */
export interface ApiPage<Item> {
  total: number;
  skip: number;
  limit: number;
  data: Item[];
}

/** POST /<class>/bulk/. */
export interface ApiBulkCreateResult<Id> {
  created_count: number;
  created_ids: Id[];
  message: string;
}

/** DELETE /<class>/bulk/. */
export interface ApiBulkDeleteResult<Id> {
  deleted_count: number;
  not_found: Id[];
  message: string;
}

/** What a method route returns: its result and anything it printed. */
export interface ApiMethodResult<Result> {
  result: Result;
  output: string | null;
}

/**
 * A failed request. `status` is the HTTP status (0 when the backend was not reached),
 * `message` what to show the user, `fields` the message per invalid body field (422),
 * `body` the response body as the backend sent it.
 */
export class ApiError extends Error {
  status: number;
  fields: Record<string, string>;
  body: unknown;

  constructor(status: number, message: string, fields: Record<string, string> = {}, body: unknown = null) {
    super(message);
    Object.setPrototypeOf(this, ApiError.prototype);
    this.name = "ApiError";
    this.status = status;
    this.fields = fields;
    this.body = body;
  }
}

const apiDescribe = (value: unknown): string => (typeof value === "string" ? value : JSON.stringify(value));

/** Every error body the backend sends: {error, message, detail}, FastAPI's 422 {detail: [...]}, plain text. */
const apiErrorFromResponse = (status: number, body: unknown): ApiError => {
  const data = (body && typeof body === "object" ? body : {}) as Record<string, any>;
  const detail = data.detail;
  if (Array.isArray(detail)) {
    const fields: Record<string, string> = {};
    const parts = detail.map((item: any) => {
      const field = Array.isArray(item?.loc) && item.loc.length ? String(item.loc[item.loc.length - 1]) : "field";
      fields[field] = String(item?.msg ?? "invalid");
      return `${field}: ${fields[field]}`;
    });
    return new ApiError(status, parts.join("; "), fields, body);
  }
  if (detail !== undefined && detail !== null && detail !== "") {
    const message = typeof detail === "object" && typeof detail.message === "string" ? detail.message : apiDescribe(detail);
    return new ApiError(status, message, {}, body);
  }
  if (typeof data.message === "string" && data.message) return new ApiError(status, data.message, {}, body);
  if (typeof body === "string" && body) return new ApiError(status, body, {}, body);
  return new ApiError(status, `Request failed with status ${status}`, {}, body);
};

/** A path joined to API_BASE_URL (an http(s) URL is kept as it is), with its query parameters. */
export const apiUrl = (path: string, query?: object): string => {
  const joined = /^https?:\/\//i.test(path) ? path : API_BASE_URL + (path.startsWith("/") ? path : `/${path}`);
  const params = Object.entries(query || {})
    .filter(([, value]) => value !== undefined && value !== null && value !== "")
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`);
  if (!params.length) return joined;
  return joined + (joined.includes("?") ? "&" : "?") + params.join("&");
};

/** One request to the backend: the response body, or an ApiError. */
export async function apiRequest<R>(method: string, path: string, options: { query?: object; body?: unknown } = {}): Promise<R> {
  try {
    const response = await axios.request<R>({ method, url: apiUrl(path, options.query), data: options.body });
    return response.data;
  } catch (err) {
    if (!axios.isAxiosError(err)) throw err;
    if (err.response) throw apiErrorFromResponse(err.response.status, err.response.data);
    throw new ApiError(0, "Network error. Please try again.", {}, err);
  }
}

const apiSegment = (value: string | number): string => encodeURIComponent(String(value));

/** The Event routes (/event/). */
export const eventApi = {
  /** GET /event/ */
  list: (): Promise<T.Event[]> => apiRequest<T.Event[]>("GET", "/event/"),
  /** GET /event/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.EventDetailed[]> =>
    apiRequest<T.EventDetailed[]>("GET", "/event/", { query: { detailed: true } }),
  /** GET /event/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/event/count/")).count,
  /** GET /event/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Event>> =>
    apiRequest<ApiPage<T.Event>>("GET", "/event/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /event/search/ */
  search: (filters: T.EventSearch): Promise<T.Event[]> =>
    apiRequest<T.Event[]>("GET", "/event/search/", { query: filters }),
  /** GET /event/{event_id}/ */
  get: async (event_id: number): Promise<T.Event> =>
    (await apiRequest<{ event: T.Event }>("GET", `/event/${apiSegment(event_id)}/`)).event,
  /** POST /event/ */
  create: async (body: T.EventCreate): Promise<T.Event> =>
    (await apiRequest<{ event: T.Event }>("POST", `/event/`, { body })).event,
  /** POST /event/bulk/ */
  bulkCreate: (items: T.EventCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/event/bulk/", { body: items }),
  /** PUT /event/{event_id}/: replaces every field. */
  update: async (event_id: number, body: T.EventCreate): Promise<T.Event> =>
    (await apiRequest<{ event: T.Event }>("PUT", `/event/${apiSegment(event_id)}/`, { body })).event,
  /** DELETE /event/{event_id}/: returns the deleted record. */
  delete: (event_id: number): Promise<T.Event> =>
    apiRequest<T.Event>("DELETE", `/event/${apiSegment(event_id)}/`),
  /** DELETE /event/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/event/bulk/", { body: ids }),
  relations: {
    attendees: {
      /** GET /event/{event_id}/attendees/: the related Participant records. */
      list: async (event_id: number): Promise<T.Participant[]> =>
        (await apiRequest<{ attendees: T.Participant[] }>("GET", `/event/${apiSegment(event_id)}/attendees/`)).attendees,
      /** GET /event/{event_id}/attendees/: the Registration link rows. */
      links: async (event_id: number): Promise<T.Registration[]> =>
        (await apiRequest<{ attendees_links: T.Registration[] }>("GET", `/event/${apiSegment(event_id)}/attendees/`)).attendees_links,
      /** POST /event/{event_id}/attendees/{participant_id}/ */
      add: async (event_id: number, participant_id: number, attributes?: T.RegistrationLinkAttributes): Promise<void> => {
        await apiRequest("POST", `/event/${apiSegment(event_id)}/attendees/${apiSegment(participant_id)}/`, { body: attributes });
      },
      /** DELETE /event/{event_id}/attendees/{participant_id}/ */
      remove: async (event_id: number, participant_id: number): Promise<void> => {
        await apiRequest("DELETE", `/event/${apiSegment(event_id)}/attendees/${apiSegment(participant_id)}/`);
      },
    },
  },
};

/** The Organisation routes (/organisation/). */
export const organisationApi = {
  /** GET /organisation/ */
  list: (): Promise<T.Organisation[]> => apiRequest<T.Organisation[]>("GET", "/organisation/"),
  /** GET /organisation/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.OrganisationDetailed[]> =>
    apiRequest<T.OrganisationDetailed[]>("GET", "/organisation/", { query: { detailed: true } }),
  /** GET /organisation/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/organisation/count/")).count,
  /** GET /organisation/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Organisation>> =>
    apiRequest<ApiPage<T.Organisation>>("GET", "/organisation/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /organisation/search/ */
  search: (filters: T.OrganisationSearch): Promise<T.Organisation[]> =>
    apiRequest<T.Organisation[]>("GET", "/organisation/search/", { query: filters }),
  /** GET /organisation/{organisation_id}/ */
  get: async (organisation_id: number): Promise<T.Organisation> =>
    (await apiRequest<{ organisation: T.Organisation }>("GET", `/organisation/${apiSegment(organisation_id)}/`)).organisation,
  /** POST /organisation/ */
  create: async (body: T.OrganisationCreate): Promise<T.Organisation> =>
    (await apiRequest<{ organisation: T.Organisation }>("POST", `/organisation/`, { body })).organisation,
  /** POST /organisation/bulk/ */
  bulkCreate: (items: T.OrganisationCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/organisation/bulk/", { body: items }),
  /** PUT /organisation/{organisation_id}/: replaces every field. */
  update: async (organisation_id: number, body: T.OrganisationCreate): Promise<T.Organisation> =>
    (await apiRequest<{ organisation: T.Organisation }>("PUT", `/organisation/${apiSegment(organisation_id)}/`, { body })).organisation,
  /** DELETE /organisation/{organisation_id}/: returns the deleted record. */
  delete: (organisation_id: number): Promise<T.Organisation> =>
    apiRequest<T.Organisation>("DELETE", `/organisation/${apiSegment(organisation_id)}/`),
  /** DELETE /organisation/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/organisation/bulk/", { body: ids }),
  relations: {
    attendees: {
      /** GET /organisation/{organisation_id}/attendees/: the related Participant records. */
      list: async (organisation_id: number): Promise<T.Participant[]> =>
        (await apiRequest<{ attendees: T.Participant[] }>("GET", `/organisation/${apiSegment(organisation_id)}/attendees/`)).attendees,
    },
  },
};

/** The Organiser routes (/organiser/). */
export const organiserApi = {
  /** GET /organiser/ */
  list: (): Promise<T.Organiser[]> => apiRequest<T.Organiser[]>("GET", "/organiser/"),
  /** GET /organiser/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.OrganiserDetailed[]> =>
    apiRequest<T.OrganiserDetailed[]>("GET", "/organiser/", { query: { detailed: true } }),
  /** GET /organiser/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/organiser/count/")).count,
  /** GET /organiser/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Organiser>> =>
    apiRequest<ApiPage<T.Organiser>>("GET", "/organiser/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /organiser/search/ */
  search: (filters: T.OrganiserSearch): Promise<T.Organiser[]> =>
    apiRequest<T.Organiser[]>("GET", "/organiser/search/", { query: filters }),
  /** GET /organiser/{organiser_id}/ */
  get: async (organiser_id: number): Promise<T.Organiser> =>
    (await apiRequest<{ organiser: T.Organiser }>("GET", `/organiser/${apiSegment(organiser_id)}/`)).organiser,
  /** POST /organiser/ */
  create: async (body: T.OrganiserCreate): Promise<T.Organiser> =>
    (await apiRequest<{ organiser: T.Organiser }>("POST", `/organiser/`, { body })).organiser,
  /** POST /organiser/bulk/ */
  bulkCreate: (items: T.OrganiserCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/organiser/bulk/", { body: items }),
  /** PUT /organiser/{organiser_id}/: replaces every field. */
  update: async (organiser_id: number, body: T.OrganiserCreate): Promise<T.Organiser> =>
    (await apiRequest<{ organiser: T.Organiser }>("PUT", `/organiser/${apiSegment(organiser_id)}/`, { body })).organiser,
  /** DELETE /organiser/{organiser_id}/: returns the deleted record. */
  delete: (organiser_id: number): Promise<T.Organiser> =>
    apiRequest<T.Organiser>("DELETE", `/organiser/${apiSegment(organiser_id)}/`),
  /** DELETE /organiser/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/organiser/bulk/", { body: ids }),
  relations: {
    events: {
      /** GET /organiser/{organiser_id}/events/: the related Event records. */
      list: async (organiser_id: number): Promise<T.Event[]> =>
        (await apiRequest<{ events: T.Event[] }>("GET", `/organiser/${apiSegment(organiser_id)}/events/`)).events,
    },
  },
};

/** The Participant routes (/participant/). */
export const participantApi = {
  /** GET /participant/ */
  list: (): Promise<T.Participant[]> => apiRequest<T.Participant[]>("GET", "/participant/"),
  /** GET /participant/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.ParticipantDetailed[]> =>
    apiRequest<T.ParticipantDetailed[]>("GET", "/participant/", { query: { detailed: true } }),
  /** GET /participant/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/participant/count/")).count,
  /** GET /participant/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Participant>> =>
    apiRequest<ApiPage<T.Participant>>("GET", "/participant/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /participant/search/ */
  search: (filters: T.ParticipantSearch): Promise<T.Participant[]> =>
    apiRequest<T.Participant[]>("GET", "/participant/search/", { query: filters }),
  /** GET /participant/{participant_id}/ */
  get: async (participant_id: number): Promise<T.Participant> =>
    (await apiRequest<{ participant: T.Participant }>("GET", `/participant/${apiSegment(participant_id)}/`)).participant,
  /** POST /participant/ */
  create: async (body: T.ParticipantCreate): Promise<T.Participant> =>
    (await apiRequest<{ participant: T.Participant }>("POST", `/participant/`, { body })).participant,
  /** POST /participant/bulk/ */
  bulkCreate: (items: T.ParticipantCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/participant/bulk/", { body: items }),
  /** PUT /participant/{participant_id}/: replaces every field. */
  update: async (participant_id: number, body: T.ParticipantCreate): Promise<T.Participant> =>
    (await apiRequest<{ participant: T.Participant }>("PUT", `/participant/${apiSegment(participant_id)}/`, { body })).participant,
  /** DELETE /participant/{participant_id}/: returns the deleted record. */
  delete: (participant_id: number): Promise<T.Participant> =>
    apiRequest<T.Participant>("DELETE", `/participant/${apiSegment(participant_id)}/`),
  /** DELETE /participant/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/participant/bulk/", { body: ids }),
  relations: {
    attendeeEvent: {
      /** GET /participant/{participant_id}/attendeeEvent/: the related Event records. */
      list: async (participant_id: number): Promise<T.Event[]> =>
        (await apiRequest<{ attendeeEvent: T.Event[] }>("GET", `/participant/${apiSegment(participant_id)}/attendeeEvent/`)).attendeeEvent,
      /** GET /participant/{participant_id}/attendeeEvent/: the Registration link rows. */
      links: async (participant_id: number): Promise<T.Registration[]> =>
        (await apiRequest<{ attendeeEvent_links: T.Registration[] }>("GET", `/participant/${apiSegment(participant_id)}/attendeeEvent/`)).attendeeEvent_links,
      /** POST /participant/{participant_id}/attendeeEvent/{event_id}/ */
      add: async (participant_id: number, event_id: number, attributes?: T.RegistrationLinkAttributes): Promise<void> => {
        await apiRequest("POST", `/participant/${apiSegment(participant_id)}/attendeeEvent/${apiSegment(event_id)}/`, { body: attributes });
      },
      /** DELETE /participant/{participant_id}/attendeeEvent/{event_id}/ */
      remove: async (participant_id: number, event_id: number): Promise<void> => {
        await apiRequest("DELETE", `/participant/${apiSegment(participant_id)}/attendeeEvent/${apiSegment(event_id)}/`);
      },
    },
  },
};

/** The Registration routes (/registration/). */
export const registrationApi = {
  /** GET /registration/ */
  list: (): Promise<T.Registration[]> => apiRequest<T.Registration[]>("GET", "/registration/"),
  /** GET /registration/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/registration/count/")).count,
  /** GET /registration/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Registration>> =>
    apiRequest<ApiPage<T.Registration>>("GET", "/registration/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /registration/search/ */
  search: (filters: T.RegistrationSearch): Promise<T.Registration[]> =>
    apiRequest<T.Registration[]>("GET", "/registration/search/", { query: filters }),
  /** GET /registration/{attendeeEvent_id}/{attendees_id}/ */
  get: async (attendeeEvent_id: number, attendees_id: number): Promise<T.Registration> =>
    apiRequest<T.Registration>("GET", `/registration/${apiSegment(attendeeEvent_id)}/${apiSegment(attendees_id)}/`),
  /** POST /registration/ */
  create: async (body: T.RegistrationCreate): Promise<T.Registration> =>
    apiRequest<T.Registration>("POST", `/registration/`, { body }),
  /** PUT /registration/{attendeeEvent_id}/{attendees_id}/: replaces every field. */
  update: async (attendeeEvent_id: number, attendees_id: number, body: T.RegistrationCreate): Promise<T.Registration> =>
    apiRequest<T.Registration>("PUT", `/registration/${apiSegment(attendeeEvent_id)}/${apiSegment(attendees_id)}/`, { body }),
  /** DELETE /registration/{attendeeEvent_id}/{attendees_id}/: returns the deleted record. */
  delete: (attendeeEvent_id: number, attendees_id: number): Promise<T.Registration> =>
    apiRequest<T.Registration>("DELETE", `/registration/${apiSegment(attendeeEvent_id)}/${apiSegment(attendees_id)}/`),
};

/** The Venue routes (/venue/). */
export const venueApi = {
  /** GET /venue/ */
  list: (): Promise<T.Venue[]> => apiRequest<T.Venue[]>("GET", "/venue/"),
  /** GET /venue/?detailed=true: each record with its related records. */
  listDetailed: (): Promise<T.VenueDetailed[]> =>
    apiRequest<T.VenueDetailed[]>("GET", "/venue/", { query: { detailed: true } }),
  /** GET /venue/count/ */
  count: async (): Promise<number> => (await apiRequest<{ count: number }>("GET", "/venue/count/")).count,
  /** GET /venue/paginated/: `limit` records from `skip` on (defaults 0 and 100). */
  page: (query: { skip?: number; limit?: number } = {}): Promise<ApiPage<T.Venue>> =>
    apiRequest<ApiPage<T.Venue>>("GET", "/venue/paginated/", { query: { skip: query.skip, limit: query.limit } }),
  /** GET /venue/search/ */
  search: (filters: T.VenueSearch): Promise<T.Venue[]> =>
    apiRequest<T.Venue[]>("GET", "/venue/search/", { query: filters }),
  /** GET /venue/{venue_id}/ */
  get: async (venue_id: number): Promise<T.Venue> =>
    (await apiRequest<{ venue: T.Venue }>("GET", `/venue/${apiSegment(venue_id)}/`)).venue,
  /** POST /venue/ */
  create: async (body: T.VenueCreate): Promise<T.Venue> =>
    (await apiRequest<{ venue: T.Venue }>("POST", `/venue/`, { body })).venue,
  /** POST /venue/bulk/ */
  bulkCreate: (items: T.VenueCreate[]): Promise<ApiBulkCreateResult<number>> =>
    apiRequest<ApiBulkCreateResult<number>>("POST", "/venue/bulk/", { body: items }),
  /** PUT /venue/{venue_id}/: replaces every field. */
  update: async (venue_id: number, body: T.VenueCreate): Promise<T.Venue> =>
    (await apiRequest<{ venue: T.Venue }>("PUT", `/venue/${apiSegment(venue_id)}/`, { body })).venue,
  /** DELETE /venue/{venue_id}/: returns the deleted record. */
  delete: (venue_id: number): Promise<T.Venue> =>
    apiRequest<T.Venue>("DELETE", `/venue/${apiSegment(venue_id)}/`),
  /** DELETE /venue/bulk/ */
  bulkDelete: (ids: number[]): Promise<ApiBulkDeleteResult<number>> =>
    apiRequest<ApiBulkDeleteResult<number>>("DELETE", "/venue/bulk/", { body: ids }),
  relations: {
    events: {
      /** GET /venue/{venue_id}/events/: the related Event records. */
      list: async (venue_id: number): Promise<T.Event[]> =>
        (await apiRequest<{ events: T.Event[] }>("GET", `/venue/${apiSegment(venue_id)}/events/`)).events,
    },
  },
};

/** The routes every generated backend has. */
export const apiSystem = {
  /** GET / */
  root: (): Promise<{ name: string; version: string; status: string }> => apiRequest("GET", "/"),
  /** GET /health */
  health: (): Promise<{ status: string; timestamp: string; database: string }> => apiRequest("GET", "/health"),
  /** GET /statistics: `<class>_count` per class and `total_entities`. */
  statistics: (): Promise<Record<string, number>> => apiRequest("GET", "/statistics"),
};