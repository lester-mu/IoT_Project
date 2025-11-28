import React, { useState } from "react";
import { loginGuarda } from "../api";
import "./styles/Login.css";

export default function Login({ onLogin }) {
  const [user, setUser] = useState("");
  const [pass, setPass] = useState("");
  const [msg, setMsg] = useState("");

  async function handleLogin(e) {
    e.preventDefault();
    const ok = await loginGuarda(user, pass);
    if (ok) onLogin();
    else setMsg("Credenciales inválidas");
  }

  return (
    <div className="login-container">
      <div className="login-left">
        <h2>Bienvenido</h2>
        <p>Accede al sistema de monitoreo de sensores</p>
      </div>

      <div className="login-right">
        <h3>Iniciar sesión</h3>
        <form onSubmit={handleLogin}>
          <input
            type="text"
            placeholder="Usuario"
            value={user}
            onChange={(e) => setUser(e.target.value)}
          />
          <input
            type="password"
            placeholder="Contraseña"
            value={pass}
            onChange={(e) => setPass(e.target.value)}
          />
          <button>Ingresar</button>
        </form>
        {msg && <p className="error-msg">{msg}</p>}
      </div>
    </div>
  );
}
