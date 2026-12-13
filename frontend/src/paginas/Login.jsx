import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";

import ErrorCampo from "../componentes/ErrorCampo.jsx";
import Mensaje from "../componentes/Mensaje.jsx";
import { useSesion } from "../sesion/SesionContext.jsx";

export default function Login() {
  const { usuario, cargando, iniciarSesion } = useSesion();
  const navegar = useNavigate();
  const destino = useLocation().state?.desde || "/";
  const [datos, setDatos] = useState({ username: "", password: "" });
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  if (!cargando && usuario) return <Navigate to={destino} replace />;

  async function enviar(evento) {
    evento.preventDefault();
    setEnviando(true);
    setError(null);
    try {
      await iniciarSesion(datos.username, datos.password);
      navegar(destino, { replace: true });
    } catch (e) {
      setError(e);
    } finally {
      setEnviando(false);
    }
  }

  const cambiar = (e) => setDatos({ ...datos, [e.target.name]: e.target.value });

  return (
    <div className="login">
      <form className="tarjeta" onSubmit={enviar}>
        <h1>🐾 Huellitas</h1>
        <p className="ayuda">Clínica veterinaria · ingreso del personal</p>
        {error && !error.campo && <Mensaje tipo="error">{error.message}</Mensaje>}

        <label>
          Usuario
          <input name="username" value={datos.username} onChange={cambiar} autoComplete="username" autoFocus required />
        </label>
        <ErrorCampo error={error} campo="username" />

        <label>
          Contraseña
          <input name="password" type="password" value={datos.password} onChange={cambiar} autoComplete="current-password" required />
        </label>
        <ErrorCampo error={error} campo="password" />

        <button type="submit" disabled={enviando}>
          {enviando ? "Ingresando…" : "Ingresar"}
        </button>
      </form>
    </div>
  );
}
