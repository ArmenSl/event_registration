import React from "react";
import { useNavigate } from "react-router-dom";
import { TableBlock } from "../components/runtime/TableBlock";

const Organiser: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-organiser" style={{
                "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
                "minHeight": "100vh",
                "background": "#f8fafc",
                "color": "#0f172a"
              }}>
    <nav id="container_nav_7" className="assistant-nav-header" style={{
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
      <p id="text_7" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="Component_7" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link_43" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_44" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="link_45" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants" {...{"data-navigate-to": "participants"}}>{"Participants"}</a>
        <a id="link_46" style={{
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
    <main id="container_main_7" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section_14" className="app-head">
        <h1 id="h1_7">{"Organiser directory"}</h1>
        <p id="p_8">{"Manage the people responsible for coordinating events and participant records."}</p>
        <div id="container_div_26" className="app-links">
          <a id="a_15" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard">{"Return to dashboard"}</a>
          <a id="a_16" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events">{"View events"}</a>
        </div>
      </section>
      <section id="container_section_15" className="app-shell">
        <h2 id="h2_5" className="ds-heading">{"Organisers"}</h2>
        <div id="container_div_27" className="app-panel app-table">
          <div id="container_div_28" className="ds-table-wrap">
            <TableBlock id="table-organiser-organiser" className="table-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "300px", "borderRadius": "12px"}} title="Organiser directory" options={{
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
                    "label": "Phone",
                    "column_type": "field",
                    "field": "phone",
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
                    "field": "phone",
                    "label": "phone",
                    "type": "str",
                    "required": false,
                    "defaultValue": null,
                    "nullable": true
                  }
                ]
              }} dataBinding={{"entity": "Organiser", "endpoint": "/organiser/", "row_key_fields": ["id"]}} />
          </div>
        </div>
      </section>
    </main>    </div>
  );
};

export default Organiser;
