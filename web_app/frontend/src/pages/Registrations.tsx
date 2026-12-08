import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Registrations: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-registrations" style={{
                "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
                "minHeight": "100vh",
                "background": "#f8fafc",
                "color": "#0f172a"
              }}>
    <nav id="container_nav_4" className="assistant-nav-header" style={{
        "padding": "0 32px",
        "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
        "position": "sticky",
        "top": "0",
        "zIndex": 50,
        "display": "flex",
        "background": "#ffffff",
        "borderBottom": "1px solid #e2e8f0",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
        "justifyContent": "space-between",
        "alignItems": "center",
        "minHeight": "64px"
      }}>
      <p id="text_4" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="Component_4" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_22" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_23" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="link_24" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants" {...{"data-navigate-to": "participants"}}>{"Participants"}</a>
        <a id="link_25" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(37, 99, 235, 0.1)",
            "color": "#2563eb",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations" {...{"data-navigate-to": "registrations"}}>{"Registrations"}</a>
      </div>
    </nav>
    <main id="container_main_4" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_8" className="app-head">
        <h1 id="h1_4">{"Registrations"}</h1>
        <p id="p_4">{"Review registration dates, ticket types and check-in status. Select a row to edit its status or notes."}</p>
        <div id="container_div_17" className="app-links">
          <a id="a_11" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants">{"Participant directory"}</a>
          <a id="a_12" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events">{"Event directory"}</a>
        </div>
      </section>
      <section id="container_section_9" className="app-shell">
        <div id="container_div_18" className="app-panel app-table">
          <div id="container_div_19" className="ds-table-wrap">
            <TableBlock id="table-registration-registrations" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Registration ledger" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "columns": [
                  {
                    "label": "Registration date",
                    "column_type": "field",
                    "field": "registrationDate",
                    "type": "datetime",
                    "required": true
                  },
                  {
                    "label": "Checked in",
                    "column_type": "field",
                    "field": "checkedIn",
                    "type": "enum",
                    "options": [
                      "YES",
                      "NO"
                    ],
                    "required": true
                  },
                  {
                    "label": "Ticket Type",
                    "column_type": "field",
                    "field": "ticketType",
                    "type": "enum",
                    "options": [
                      "STANDARD",
                      "STUDENT",
                      "SPEAKER",
                      "VIP"
                    ],
                    "required": true
                  },
                  {
                    "label": "Participant",
                    "column_type": "lookup",
                    "path": "attendees",
                    "field": "attendees",
                    "lookup_field": "name",
                    "entity": "Participant",
                    "type": "str"
                  },
                  {
                    "label": "Event",
                    "column_type": "lookup",
                    "path": "attendeeEvent",
                    "field": "attendeeEvent",
                    "lookup_field": "title",
                    "entity": "Event",
                    "type": "str"
                  },
                  {
                    "label": "Notes",
                    "column_type": "field",
                    "field": "notes",
                    "type": "str",
                    "required": true
                  }
                ],
                "formColumns": [
                  {
                    "column_type": "field",
                    "field": "registrationDate",
                    "label": "registrationDate",
                    "type": "datetime",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "checkedIn",
                    "label": "checkedIn",
                    "type": "enum",
                    "required": true,
                    "defaultValue": null,
                    "options": [
                      "YES",
                      "NO"
                    ],
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "ticketType",
                    "label": "ticketType",
                    "type": "enum",
                    "required": true,
                    "defaultValue": null,
                    "options": [
                      "STANDARD",
                      "STUDENT",
                      "SPEAKER",
                      "VIP"
                    ],
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "notes",
                    "label": "notes",
                    "type": "str",
                    "required": false,
                    "defaultValue": null,
                    "nullable": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "attendees",
                    "field": "attendees",
                    "lookup_field": "email",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Participant",
                    "type": "str",
                    "required": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "attendeeEvent",
                    "field": "attendeeEvent",
                    "lookup_field": "title",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Event",
                    "type": "str",
                    "required": true
                  }
                ]
              }} dataBinding={{"entity": "Registration", "endpoint": "/registration/", "row_key_fields": ["attendeeEvent_id", "attendees_id"]}} />
          </div>
          <p id="p_5" className="app-note">{"Each registration links one participant to one event. Choose both when creating a registration; to move a registration to another participant or event, delete it and create a new one."}</p>
        </div>
      </section>
    </main>    </div>
  );
};

export default Registrations;
