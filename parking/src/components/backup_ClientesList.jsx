import React, { useState, useEffect } from "react";
import { getClientes, addCliente } from "../api";
import "./styles/ClientesList.css";

export default function ClientesList() {
  const [clientes, setClientes] = useState([]);
  const [form, setForm] = useState({
    nombre: "",
    documento: "",
    telefono: "",
    placa: "",
  });

  async function cargarClientes() {
    const data = await getClientes();
    setClientes(data);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    await addCliente(form);
    setForm({ nombre: "", documento: "", telefono: "", placa: "" });
    await cargarClientes();
  }

  useEffect(() => {
    cargarClientes();
  }, []);

  return (
    <div className="clientes-container">
      <h2>Clientes</h2>
      <form onSubmit={handleSubmit} className="cliente-form">
        <input
          placeholder="Nombre*"
          value={form.nombre}
          required
          onChange={(e) => setForm({ ...form, nombre: e.target.value })}
        />
        <input
          placeholder="Documento*"
          value={form.documento}
          required
          onChange={(e) => setForm({ ...form, documento: e.target.value })}
        />
        <input
          placeholder="Teléfono"
          value={form.telefono}
          onChange={(e) => setForm({ ...form, telefono: e.target.value })}
        />
        <input
          placeholder="Placa"
          value={form.placa}
          onChange={(e) => setForm({ ...form, placa: e.target.value })}
        />
        <button>Registrar</button>
      </form>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Nombre</th>
            <th>Documento</th>
            <th>Teléfono</th>
            <th>Placa</th>
            <th>Fecha de registro</th> 
          </tr>
        </thead>
        <tbody>
          {clientes.map((c) => (
            <tr key={c.id_cliente}>
              <td>{c.id_cliente}</td>
              <td>{c.nombre}</td>
              <td>{c.documento}</td>
              <td>{c.telefono || "—"}</td>
              <td>{c.placa || "—"}</td>
              <td>
                {c.fecha_registro
                  ? new Date(c.fecha_registro).toLocaleString("es-NI", {
                      hour12: false,
                      timeZone: "America/Managua", 
                    })
                  : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
