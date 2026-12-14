import { Link } from "react-router-dom";

import { NOMBRE_ROL } from "../sesion/permisos.js";
import { useSesion } from "../sesion/SesionContext.jsx";

export default function Inicio() {
  const { usuario, puede } = useSesion();
  return (
    <section>
      <h1>Hola, {usuario.username}</h1>
      <p>
        Ingresaste como <strong>{NOMBRE_ROL[usuario.rol] || "usuario sin rol"}</strong>.
        {usuario.rol === "recepcion" && " Puedes agendar y cobrar atenciones; no eliminas registros ni cambias precios."}
      </p>
      <div className="accesos">
        {puede("crear", "atenciones") && (
          <Link className="acceso" to="/atenciones/nueva">
            <strong>Nueva atención</strong>
            <span>Agendar con sus servicios</span>
          </Link>
        )}
        {puede("ver", "atenciones") && (
          <Link className="acceso" to="/atenciones">
            <strong>Atenciones</strong>
            <span>Buscar, ver el detalle y cambiar el estado</span>
          </Link>
        )}
        {puede("ver", "duenos") && (
          <Link className="acceso" to="/duenos">
            <strong>Dueños</strong>
            <span>Registrar clientes y ver sus mascotas</span>
          </Link>
        )}
        {puede("ver", "mascotas") && (
          <Link className="acceso" to="/mascotas">
            <strong>Mascotas</strong>
            <span>Ficha de cada mascota y sus atenciones</span>
          </Link>
        )}
        {puede("ver", "servicios") && (
          <Link className="acceso" to="/servicios">
            <strong>Servicios</strong>
            <span>{puede("cambiar", "servicios") ? "Catálogo, precios y servicios suspendidos" : "Catálogo y precios vigentes"}</span>
          </Link>
        )}
        {puede("ver", "reportes") && (
          <Link className="acceso" to="/reportes/ingresos">
            <strong>Reporte de ingresos</strong>
            <span>Ingresos por servicio en un rango de fechas</span>
          </Link>
        )}
      </div>
    </section>
  );
}
