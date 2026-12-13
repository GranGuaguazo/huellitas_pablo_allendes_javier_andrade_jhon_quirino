import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useSesion } from "../sesion/SesionContext.jsx";
import Cargando from "./Cargando.jsx";

/** Sin sesión, redirige al login y recuerda a qué página se quería entrar. */
export default function RutaProtegida() {
  const { usuario, cargando } = useSesion();
  const ubicacion = useLocation();

  if (cargando) return <Cargando texto="Recuperando la sesión…" />;
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />;
  return <Outlet />;
}
