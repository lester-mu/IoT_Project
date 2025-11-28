import React from "react";
import { Link, useLocation } from "react-router-dom";
import "./styles/Sidebar.css";

export default function DashboardSidebar({ onLogout }) {
  const location = useLocation();
  const active = (path) => (location.pathname === path ? "active" : "");

  return (
    <div className="sidebar">
      <h2 className="sidebar-title">Panel de Control</h2>
      <nav>
        <Link to="/dashboard/sensores" className={active("/dashboard/sensores")}>
          Sensores
        </Link>
        <Link to="/dashboard/clientes" className={active("/dashboard/clientes")}>
          Clientes
        </Link>
        <Link
          to="/dashboard/asignaciones"
          className={active("/dashboard/asignaciones")}
        >
          Asignaciones
        </Link>
      </nav>

      <button className="btn-logout" onClick={onLogout}>
        Cerrar sesión
      </button>
    </div>
  );
}
