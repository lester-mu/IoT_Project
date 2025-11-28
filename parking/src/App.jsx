import React, { useState } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Login from "./components/Login";
import DashboardSidebar from "./components/DashboardSidebar";
import SensorList from "./components/SensorList";
import ClientesList from "./components/ClientesList";
import AsignacionesList from "./components/AsignacionesList";

import "./components/styles/Dashboard.css";

export default function App() {
  const [autenticado, setAutenticado] = useState(
    !!localStorage.getItem("token")
  );

  function handleLogout() {
    localStorage.removeItem("token");
    setAutenticado(false);
  }

  if (!autenticado) return <Login onLogin={() => setAutenticado(true)} />;

  return (
    <Router>
      <div className="dashboard-layout">
        <DashboardSidebar onLogout={handleLogout} />
        <div className="dashboard-content">
          <Routes>
            <Route path="/dashboard/sensores" element={<SensorList />} />
            <Route path="/dashboard/clientes" element={<ClientesList />} />
            <Route
              path="/dashboard/asignaciones"
              element={<AsignacionesList />}
            />
            <Route path="*" element={<Navigate to="/dashboard/sensores" />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}
