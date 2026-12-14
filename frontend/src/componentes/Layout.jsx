import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";

import { NOMBRE_ROL } from "../sesion/permisos.js";
import { useSesion } from "../sesion/SesionContext.jsx";

// Menú principal. Cada integrante agrega aquí la pantalla de sus entidades
// (Dueños y Mascotas: Pablo · Servicios: Jhon), con la ruta en App.jsx.
const MENU = [
  { a: "/", texto: "Inicio", fin: true },
  { a: "/atenciones", texto: "Atenciones", recurso: "atenciones" },
  { a: "/duenos", texto: "Dueños", recurso: "duenos" },
  { a: "/mascotas", texto: "Mascotas", recurso: "mascotas" },
  { a: "/servicios", texto: "Servicios", recurso: "servicios" },
  { a: "/reportes/ingresos", texto: "Reporte de ingresos", recurso: "reportes" },
];

export default function Layout() {
  const { usuario, cerrarSesion, puede } = useSesion();
  const navegar = useNavigate();
  const [saliendo, setSaliendo] = useState(false);

  async function salir() {
    setSaliendo(true);
    await cerrarSesion();
    navegar("/login", { replace: true });
  }

  return (
    <div className="app">
      <header className="barra">
        <span className="marca">🐾 Huellitas</span>
        <nav>
          {MENU.filter((m) => !m.recurso || puede("ver", m.recurso)).map((m) => (
            <NavLink key={m.a} to={m.a} end={m.fin}>
              {m.texto}
            </NavLink>
          ))}
        </nav>
        <div className="usuario">
          <span>
            {usuario.username} · <strong>{NOMBRE_ROL[usuario.rol] || "Sin rol"}</strong>
          </span>
          <button type="button" className="secundario" onClick={salir} disabled={saliendo}>
            {saliendo ? "Saliendo…" : "Cerrar sesión"}
          </button>
        </div>
      </header>
      <main className="contenido">
        <Outlet />
      </main>
    </div>
  );
}
