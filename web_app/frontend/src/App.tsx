import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { TableProvider } from "./contexts/TableContext";
import Dashboard from "./pages/Dashboard";
import Events from "./pages/Events";
import Participants from "./pages/Participants";
import Registrations from "./pages/Registrations";
import Venues from "./pages/Venues";
import Organisations from "./pages/Organisations";
import Organiser from "./pages/Organiser";
import Attendees from "./pages/Attendees";

function App() {
  return (
    <TableProvider>
      <div className="app-container">
        <main className="app-main">
          <Routes>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/events" element={<Events />} />
            <Route path="/participants" element={<Participants />} />
            <Route path="/registrations" element={<Registrations />} />
            <Route path="/venues" element={<Venues />} />
            <Route path="/organisations" element={<Organisations />} />
            <Route path="/organiser" element={<Organiser />} />
            <Route path="/attendees" element={<Attendees />} />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </main>
        <footer style={{ padding: "12px 16px", textAlign: "center", fontSize: "12px", opacity: 0.7 }}>
          <a href="https://github.com/BESSER-PEARL/BESSER" target="_blank" rel="noopener noreferrer" style={{ color: "inherit" }}>
            Built with BESSER
          </a>
        </footer>
      </div>
    </TableProvider>
  );
}
export default App;
