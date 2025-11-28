const API_BASE = "http://192.168.0.26:8000/api";

export async function loginGuarda(user, pass) {
  const res = await fetch(`${API_BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: user, password: pass }),
  });
  if (!res.ok) return false;
  const data = await res.json();
  localStorage.setItem("token", data.token);
  return true;
}

function getHeaders() {
  const token = localStorage.getItem("token");
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

// Sensores
export async function getSensores() {
  const res = await fetch(`${API_BASE}/sensors`, { headers: getHeaders() });
  return await res.json();
}

export async function limpiarSensor(id) {
  await fetch(`${API_BASE}/sensor/${id}/limpiar`, {
    method: "PUT",
    headers: getHeaders(),
  });
}

// Clientes
export async function getClientes() {
  const res = await fetch(`${API_BASE}/clientes`, { headers: getHeaders() });
  return await res.json();
}

export async function addCliente(data) {
  const res = await fetch(`${API_BASE}/clientes`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(data),
  });
  return await res.json();
}

// Asignaciones
export async function getAsignaciones() {
  const res = await fetch(`${API_BASE}/asignaciones`, { headers: getHeaders() });
  return await res.json();
}

export async function addAsignacion(data) {
  const res = await fetch(`${API_BASE}/asignaciones`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(data),
  });
  return await res.json();
}
