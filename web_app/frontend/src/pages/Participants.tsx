import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Participants: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-participants" style={{
                "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
                "minHeight": "100vh",
                "background": "#f8fafc",
                "color": "#0f172a"
              }}>
    <nav id="container_nav_3" className="assistant-nav-header" style={{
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
      <p id="text_3" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="Component_3" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_15" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_16" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="link_17" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(37, 99, 235, 0.1)",
            "color": "#2563eb",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants" {...{"data-navigate-to": "participants"}}>{"Participants"}</a>
        <a id="link_18" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations" {...{"data-navigate-to": "registrations"}}>{"Registrations"}</a>
      </div>
    </nav>
    <main id="container_main_3" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_6" className="app-head">
        <h1 id="h1_3">{"Participants"}</h1>
        <p id="p_3">{"Keep contact details and organisation names together. Select a row to make changes."}</p>
        <div id="container_div_14" className="app-links">
          <a id="a_9" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations">{"View registrations"}</a>
          <a id="a_10" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organisations"); }} href="/organisations">{"Organisation directory"}</a>
        </div>
      </section>
      <section id="container_section_7" className="app-shell">
        <div id="container_div_15" className="app-panel app-table">
          <div id="container_div_16" className="ds-table-wrap">
            <TableBlock id="table-participant-participants" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Participant directory" options={{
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
                    "label": "Organisation",
                    "column_type": "field",
                    "field": "organisation",
                    "type": "str",
                    "required": false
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

export default Participants;
