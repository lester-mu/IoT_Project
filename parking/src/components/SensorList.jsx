import React, { useEffect, useState } from "react";
import { getSensores, limpiarSensor } from "../api";
import "./styles/SensorList.css";

export default function SensorList() {
  const [data, setData] = useState([]);
  const [error, setError] = useState("");

  // Cargar sensores desde la API
  async function cargar() {
    try {
      const res = await getSensores();

      // Manejar error por token o respuesta inesperada
      if (!Array.isArray(res)) {
        console.warn("Respuesta no válida:", res);
        if (res.detail && res.detail.includes("Token")) {
          localStorage.removeItem("token");
          window.location.href = "/";
          return;
        }
        setError("Error al obtener sensores.");
        return;
      }

      setError("");
      setData(res);
    } catch (err) {
      console.error("Error cargando sensores:", err);
      setError("No se pudo conectar con el servidor.");
    }
  }

  // Liberar sensor (COBRO → LIBRE)
  async function handleLimpiar(id) {
    try {
      await limpiarSensor(id);
      await cargar();
    } catch (err) {
      console.error("Error al limpiar sensor:", err);
    }
  }

  // Actualizar cada 3 segundos
  useEffect(() => {
    cargar();
    const t = setInterval(cargar, 3000);
    return () => clearInterval(t);
  }, []);

  // Colores por estado — incluye ERROR
  const color = (st) =>
    st === "LIBRE"
      ? "#4CAF50" // verde
      : st === "OCUPADO"
      ? "#E53935" // rojo
      : st === "COBRO"
      ? "#FFD54F" // amarillo
      : st === "RESERVADO"
      ? "#1E90FF" // azul
      : st === "ERROR"
      ? "#9C27B0" // púrpura
      : "#BDBDBD"; // gris

  // Contenido
  return (
    <div className="sensor-dashboard">
      <h2 className="titulo">Sensores</h2>

      {error && (
        <p style={{ color: "red", textAlign: "center", marginBottom: "1rem" }}>
          {error}
        </p>
      )}

      <div className="sensor-grid">
        {Array.isArray(data) &&
          data.map((s) => (
            <div
              key={s.id_sensor}
              className="sensor-card"
              style={{ background: color(s.estado) }}
            >
              <div className="sensor-info">
                <h3>{s.nombre}</h3>
                <p className="estado">{s.estado}</p>

                {/* Mostrar monto si está en COBRO */}
                {s.estado === "COBRO" && (
                  <p className="monto">Total: C${s.monto}</p>
                )}

                {/* Mostrar aviso si está en ERROR */}
                {s.estado === "ERROR" && (
                  <p className="monto" style={{ color: "white" }}>
                    ⚠️ Sensor sin comunicación
                  </p>
                )}

                <p className="ultima">
                  Última: {s.ultima_medicion?.split("T")[0]}{" "}
                  {s.ultima_medicion?.split("T")[1]?.slice(0, 8)}
                </p>
              </div>

              {/* Botón de liberar */}
              {s.estado === "COBRO" && (
                <button onClick={() => handleLimpiar(s.id_sensor)}>
                  Liberar
                </button>
              )}
            </div>
          ))}
      </div>
    </div>
  );
}
