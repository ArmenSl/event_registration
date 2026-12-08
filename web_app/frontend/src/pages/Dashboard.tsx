import React from "react";
import { useNavigate } from "react-router-dom";
import { ChartBlock } from "../components/runtime/ChartBlock";
import { MetricCardBlock } from "../components/runtime/MetricCardBlock";

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div id="page-dashboard" style={{
    "fontFamily": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
    "minHeight": "100vh",
    "background": "#f8fafc",
    "color": "#0f172a"
  }}>
    <nav id="container_nav" className="assistant-nav-header" style={{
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
      <p id="text" style={{"fontSize": "1.25rem", "fontWeight": "700", "letterSpacing": "-0.01em", "color": "#0f172a"}}>{"Gatherdesk"}</p>
      <div id="Component" style={{"display": "flex", "alignItems": "center", "gap": "4px"}}>
        <a id="link" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "600",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "rgba(37, 99, 235, 0.1)",
            "color": "#2563eb",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/dashboard"); }} href="/dashboard" {...{"data-navigate-to": "dashboard"}}>{"Dashboard"}</a>
        <a id="link_2" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events" {...{"data-navigate-to": "events"}}>{"Events"}</a>
        <a id="link_3" style={{
            "padding": "8px 16px",
            "fontSize": "0.9rem",
            "fontWeight": "500",
            "textDecoration": "none",
            "transition": "all 0.2s",
            "background": "transparent",
            "color": "#64748b",
            "borderRadius": "8px"
          }} onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants" {...{"data-navigate-to": "participants"}}>{"Participants"}</a>
        <a id="link_4" style={{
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
    <main id="container_main" className="assistant-main" style={{"padding": "24px 16px", "margin": "0 auto", "maxWidth": "1200px"}}>
      <section id="container_section" className="app-head">
        <h1 id="h1">{"Event operations, in one place"}</h1>
        <p id="p">{"Review your event portfolio and move between registrations, participants and venue records."}</p>
        <div id="container_div" className="app-links">
          <a id="a" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/events"); }} href="/events">{"Manage events"}</a>
          <a id="a_2" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/registrations"); }} href="/registrations">{"Review registrations"}</a>
          <a id="a_3" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/participants"); }} href="/participants">{"View participants"}</a>
          <a id="a_4" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/venues"); }} href="/venues">{"Venues"}</a>
          <a id="a_5" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organisations"); }} href="/organisations">{"Organisations"}</a>
          <a id="a_6" onClick={(e) => { if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); navigate("/organiser"); }} href="/organiser">{"Organiser"}</a>
        </div>
      </section>
      <section id="container_section_2" className="ds-section">
        <div id="container_div_2" className="ds-grid-3">
          <div id="container_div_3" className="app-shell">
            <h2 id="h2" className="ds-heading">{"At a glance"}</h2>
            <div id="container_div_4" className="app-grid">
              <div id="container_div_5" className="app-panel">
                <MetricCardBlock id="metric_card" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                    "metricTitle": "Total events",
                    "format": "number",
                    "valueColor": "#2c3e50",
                    "valueSize": 32,
                    "showTrend": false,
                    "positiveColor": "#27ae60",
                    "negativeColor": "#e74c3c",
                    "value": 0
                  }} dataBinding={{"entity": "Event", "endpoint": "/event/", "row_key_fields": ["id"], "aggregation": "count"}} />
              </div>
            </div>
          </div>
          <div id="container_div_6" className="app-shell">
            <h2 id="h2_2" className="ds-heading">{"Attendance records"}</h2>
            <div id="container_div_7" className="app-panel">
              <MetricCardBlock id="metric_card_2" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Total registrations",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{"entity": "Registration", "endpoint": "/registration/", "row_key_fields": ["attendeeEvent_id", "attendees_id"], "aggregation": "count"}} />
            </div>
          </div>
          <div id="container_div_8" className="app-shell">
            <h2 id="h2_3" className="ds-heading">{"Check-in snapshot"}</h2>
            <div id="container_div_9" className="app-panel">
              <MetricCardBlock id="metric_card_3" className="metric-card-component" styles={{"width": "100%", "margin": "8px 0", "minHeight": "140px"}} metric={{
                  "metricTitle": "Checked-in registrations",
                  "format": "number",
                  "valueColor": "#2c3e50",
                  "valueSize": 32,
                  "showTrend": false,
                  "positiveColor": "#27ae60",
                  "negativeColor": "#e74c3c",
                  "value": 0
                }} dataBinding={{
                  "entity": "Registration",
                  "endpoint": "/registration/",
                  "row_key_fields": [
                    "attendeeEvent_id",
                    "attendees_id"
                  ],
                  "filter_expression": "checkedIn == YES",
                  "aggregation": "count"
                }} />
            </div>
          </div>
        </div>
      </section>
      <section id="container_section_3" className="app-shell">
        <h2 id="h2_4" className="ds-heading">{"Event capacity comparison"}</h2>
        <div id="container_div_10" className="app-panel">
          <ChartBlock id="Capacity_by_event" className="bar-chart-component" styles={{"width": "100%", "margin": "12px 0", "minHeight": "400px", "borderRadius": "12px"}} chartType="bar-chart" title="Capacity by event" color="#3498db" chart={{
              "barWidth": 30,
              "orientation": "vertical",
              "showGrid": true,
              "showLegend": true,
              "showTooltip": true,
              "stacked": false,
              "animate": true,
              "legendPosition": "top",
              "gridColor": "#e0e0e0",
              "barGap": 4
            }} series={[
              {
                "name": "Capacity",
                "label": "Capacity",
                "color": "#3498db",
                "dataSource": "event",
                "endpoint": "/event/",
                "labelField": "title",
                "dataField": "capacity",
                "aggregation": "sum"
              }
            ]} />
        </div>
      </section>
    </main>    </div>
  );
};

export default Dashboard;
