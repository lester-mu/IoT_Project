import React, { useEffect, useState } from "react";
import { getClientes, getSensores, addAsignacion, getAsignaciones } from "../api";
import "./styles/AsignacionesList.css";

export default function AsignacionesList() {
  const [clientes, setClientes] = useState([]);
  const [sensores, setSensores] = useState([]);
  const [asigs, setAsigs] = useState([]);
  const [form, setForm] = useState({ id_cliente: "", id_sensor: "" });

  async function cargar() {
    const [c, s, a] = await Promise.all([getClientes(), getSensores(), getAsignaciones()]);
    setClientes(c);
    setSensores(s);
    setAsigs(a);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    await addAsignacion(form);
    setForm({ id_cliente: "", id_sensor: "" });
    await cargar();
  }

  useEffect(() => {
    cargar();
  }, []);

  return (
    <div className="asignaciones-container">
      <h2>Asignaciones</h2>
      <form onSubmit={handleSubmit} className="asignacion-form">
        <select
          value={form.id_cliente}
          required
          onChange={(e) => setForm({ ...form, id_cliente: e.target.value })}
        >
          <option value="">Seleccionar cliente</option>
          {clientes.map((c) => (
            <option key={c.id_cliente} value={c.id_cliente}>
              {c.nombre}
            </option>
          ))}
        </select>

        <select
          value={form.id_sensor}
          required
          onChange={(e) => setForm({ ...form, id_sensor: e.target.value })}
        >
          <option value="">Seleccionar sensor</option>
          {sensores
            .filter((s) => s.estado === "LIBRE")
            .map((s) => (
              <option key={s.id_sensor} value={s.id_sensor}>
                {s.nombre}
              </option>
            ))}
        </select>

        <button>Asignar</button>
      </form>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>ID Cliente</th>
            <th>ID Sensor</th>
            <th>Fecha</th>
          </tr>
        </thead>
        <tbody>
          {asigs.map((a) => (
            <tr key={a.id_asignacion}>
              <td>{a.id_asignacion}</td>
              <td>{a.id_cliente}</td>
              <td>{a.id_sensor}</td>
              <td>
                {a.fecha_inicio
                 ? a.fecha_inicio.split("T")[0] +
                  " " +
                   a.fecha_inicio.split("T")[1].slice(0, 8)
                : ""}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
