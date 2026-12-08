import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Events: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-events" style={{
              "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
              "minHeight": "100vh",
              "background": "#f8fafc",
              "color": "#0f172a"
            }}>
    <nav id="container_nav_2" className="assistant-nav-header" style={{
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
      <p id="text_2" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="Component_2" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_8" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_9" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(37, 99, 235, 0.1)",
            "color": "#2563eb",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="link_10" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants" {...{"data-navigate-to": "participants"}}>{"Participants"}</a>
        <a id="link_11" style={{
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
    <main id="container_main_2" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_4" className="app-head">
        <h1 id="h1_2">{"Events"}</h1>
        <p id="p_2">{"Manage schedules, capacity and venue instructions. Select a row in the table to edit or delete it."}</p>
        <div id="container_div_11" className="app-links">
          <a id="a_7" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations">{"Registration records"}</a>
          <a id="a_8" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/venues"); }} href="/venues">{"Venue directory"}</a>
        </div>
      </section>
      <section id="container_section_5" className="app-shell">
        <div id="container_div_12" className="app-panel app-table">
          <div id="container_div_13" className="ds-table-wrap">
            <TableBlock id="table-event-events" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Event directory" options={{
                "showHeader": true,
                "stripedRows": false,
                "showPagination": true,
                "rowsPerPage": 5,
                "actionButtons": true,
                "columns": [
                  {
                    "label": "Title",
                    "column_type": "field",
                    "field": "title",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Date",
                    "column_type": "field",
                    "field": "date",
                    "type": "datetime",
                    "required": true
                  },
                  {
                    "label": "Capacity",
                    "column_type": "field",
                    "field": "capacity",
                    "type": "int",
                    "required": true
                  },
                  {
                    "label": "Venue",
                    "column_type": "field",
                    "field": "venue",
                    "type": "str",
                    "required": true
                  },
                  {
                    "label": "Venue note",
                    "column_type": "field",
                    "field": "venueNote",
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
                    "field": "title",
                    "label": "title",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "date",
                    "label": "date",
                    "type": "datetime",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "capacity",
                    "label": "capacity",
                    "type": "int",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "venue",
                    "label": "venue",
                    "type": "str",
                    "required": true,
                    "defaultValue": null,
                    "nullable": false
                  },
                  {
                    "column_type": "field",
                    "field": "venueNote",
                    "label": "venueNote",
                    "type": "str",
                    "required": false,
                    "defaultValue": null,
                    "nullable": true
                  },
                  {
                    "column_type": "lookup",
                    "path": "organiser",
                    "field": "organiser",
                    "lookup_field": "email",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Organiser",
                    "type": "str",
                    "required": false
                  },
                  {
                    "column_type": "lookup",
                    "path": "attendees",
                    "field": "attendees",
                    "lookup_field": "email",
                    "target_field": "id",
                    "target_type": "int",
                    "entity": "Participant",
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
              }} dataBinding={{"entity": "Event", "endpoint": "/event/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
    </main>    </div>
  );
};

export default Events;
