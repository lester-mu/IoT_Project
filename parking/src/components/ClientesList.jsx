import React, { useState, useEffect } from "react";
import { getClientes, addCliente } from "../api";
import { buscarCliente } from "../api";
import useScanner from "../hooks/useScanner";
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

  // 🔥 ESCÁNER HID (MH-ET Live)
  useScanner(async (codigo) => {
    console.log("Escaneado:", codigo);

    const res = await buscarCliente(codigo);

    if (res.existe) {
      alert(`Cliente encontrado: ${res.nombre}`);
      // opcionalmente puedes llenar datos
      setForm({
        ...form,
        documento: res.documento,
        nombre: res.nombre,
      });
    } else {
      alert("Cliente no registrado. Rellenando formulario...");
      setForm({
        ...form,
        documento: codigo,  // 🔥 autocompletar documento
      });
    }
  });

  return (
    <div className="clientes-container">
      <h2>Clientes</h2>
      <p style={{ color: "#aaa" }}>
        📷 Escanea una cédula o carnet para registrar o verificar un cliente
      </p>

      <form onSubmit={handleSubmit} className="cliente-form">
        <input
          placeholder="Nombre*"
          value={form.nombre}
          required
          onChange={(e) => setForm({ ...form, nombre: e.target.value })}
        />

        <input
          placeholder="Documento* (escanee aquí)"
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
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
