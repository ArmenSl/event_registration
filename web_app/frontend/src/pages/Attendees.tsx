import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Attendees: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-attendees" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#f8fafc",
              "color": "#0f172a"
            }}>
    <nav id="i8874k" className="assistant-nav-header" style={{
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
      <p id="irn8qh" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="i9lsh7" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="i6vovw" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="il1u5l" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="i1ywdl" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(37, 99, 235, 0.1)",
            "color": "#2563eb",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/attendees"); }} href="/attendees" {...{"data-navigate-to": "attendees"}}>{"Attendees"}</a>
        <a id="idss3b" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations" {...{"data-navigate-to": "registrations"}}>{"Registrations"}</a>
        <a id="iwno32" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/venues"); }} href="/venues" {...{"data-navigate-to": "venues"}}>{"Venues"}</a>
        <a id="iz9mgf" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organisations"); }} href="/organisations" {...{"data-navigate-to": "organisations"}}>{"Organisations"}</a>
        <a id="ifkd0z" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organiser"); }} href="/organiser" {...{"data-navigate-to": "organiser"}}>{"Organiser"}</a>
      </div>
    </nav>
    <main id="iy95vz" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_6" className="app-head">
        <h1 id="h1_3">{"Attendees"}</h1>
        <p id="p_3">{"Keep contact details and organisation names together. Select a row to make changes."}</p>
        <div id="Component_14" className="app-links">
          <a id="a_9" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations">{"View registrations"}</a>
          <a id="a_10" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organisations"); }} href="/organisations">{"Organisation directory"}</a>
        </div>
      </section>
      <section id="container_section_7" className="app-shell">
        <div id="Component_15" className="app-panel app-table">
          <div id="Component_16" className="ds-table-wrap">
            <TableBlock id="table-attendee-attendees" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Attendee directory" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "columns": [
                  {
                    "label": "Name",
                    "column_type": "field",
                    "field": "name",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Email",
                    "column_type": "field",
                    "field": "email",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Organisation name",
                    "column_type": "field",
                    "field": "organisation",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Created at",
                    "column_type": "field",
                    "field": "createdAt",
                    "type": "datetime",
                    "required": true
                  }
                ],
                "formColumns": [
                  {
                    "column_type": "field",
                    "field": "name",
                    "label": "name",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "email",
                    "label": "email",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "organisation",
                    "label": "organisation",
                    "type": "str",
                    "required": false,
                    "defaultValue": null,
                    "nullable": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "attendeeEvent",
                    "field": "attendeeEvent",
                    "lookup_field": "title",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Event",
                    "type": "list",
                    "required": false,
                    "association_class": {
                      "entity": "Registration",
                      "fields": [
                        {
                          "name": "registrationDate",
                          "type": "datetime",
                          "required": true
                        },
                        {
                          "name": "checkedIn",
                          "type": "enum",
                          "options": [
                            "YES",
                            "NO"
                          ],
                          "required": true
                        },
                        {
                          "name": "notes",
                          "type": "str",
                          "required": false
                        },
                        {
                          "name": "ticketType",
                          "type": "enum",
                          "options": [
                            "STANDARD",
                            "STUDENT",
                            "SPEAKER",
                            "VIP"
                          ],
                          "required": true
                        }
                      ]
                    }
                  }
                ]
              }} dataBinding={{"entity": "Participant", "endpoint": "/participant/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
    </main>    </div>
  );
};

export default Attendees;
