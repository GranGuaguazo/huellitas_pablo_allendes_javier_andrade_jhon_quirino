import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import EstadoAtencion from "../../componentes/EstadoAtencion.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { dinero, fechaHora } from "../../formato.js";
import { useSesion } from "../../sesion/SesionContext.jsx";

// Texto del botón para cada estado de destino
const ACCION = {
  realizada: { texto: "Marcar como realizada", exito: "La atención quedó realizada." },
  pagada: { texto: "Registrar pago", exito: "Pago registrado." },
  cancelada: { texto: "Cancelar atención", exito: "La atención quedó cancelada.", confirmar: "¿Cancelar esta atención? No se puede deshacer.", peligro: true },
};

export default function AtencionDetalle() {
  const { id } = useParams();
  const { puede } = useSesion();
  const navegar = useNavigate();
  const ubicacion = useLocation();

  const [atencion, setAtencion] = useState(null);
  const [error, setError] = useState(null);
  const [exito, setExito] = useState(ubicacion.state?.exito || null);
  const [trabajando, setTrabajando] = useState(false);

  useEffect(() => {
    api(`/atenciones/${id}/`).then(setAtencion).catch(setError);
  }, [id]);

  async function cambiarEstado(estado) {
    const accion = ACCION[estado];
    if (accion.confirmar && !window.confirm(accion.confirmar)) return;
    setTrabajando(true);
    setError(null);
    setExito(null);
    try {
      setAtencion(await api(`/atenciones/${id}/`, { method: "PATCH", body: { estado } }));
      setExito(accion.exito);
    } catch (e) {
      setError(e);
    } finally {
      setTrabajando(false);
    }
  }

  async function eliminar() {
    if (!window.confirm(`¿Eliminar la atención n.º ${id} y sus servicios? No se puede deshacer.`)) return;
    setTrabajando(true);
    setError(null);
    try {
      await api(`/atenciones/${id}/`, { method: "DELETE" });
      navegar("/atenciones", { replace: true, state: { exito: `Atención n.º ${id} eliminada.` } });
    } catch (e) {
      setError(e);
      setTrabajando(false);
    }
  }

  if (!atencion) {
    return error ? (
      <section>
        <Mensaje tipo="error">{error.message}</Mensaje>
        <Link to="/atenciones">← Volver al listado</Link>
      </section>
    ) : (
      <Cargando />
    );
  }

  const transiciones = puede("cambiar", "atenciones") ? atencion.transiciones_permitidas : [];
  const eliminable = atencion.estado === "agendada" && puede("eliminar", "atenciones");

  return (
    <section>
      <div className="titulo">
        <h1>
          Atención n.º {atencion.id} <EstadoAtencion estado={atencion.estado} />
        </h1>
        <Link to="/atenciones">← Volver al listado</Link>
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>

      <dl className="ficha">
        <dt>Mascota</dt>
        <dd>
          {atencion.mascota_nombre} <span className="ayuda">(n.º {atencion.mascota_id})</span>
        </dd>
        <dt>Fecha</dt>
        <dd>{fechaHora(atencion.fecha)}</dd>
        <dt>Motivo</dt>
        <dd>{atencion.motivo}</dd>
        <dt>Registrada</dt>
        <dd>{fechaHora(atencion.fecha_creacion)}</dd>
      </dl>

      <h2>Servicios</h2>
      <table className="tabla">
        <thead>
          <tr>
            <th>Servicio</th>
            <th className="num">Cantidad</th>
            <th className="num">Precio unitario</th>
            <th className="num">Subtotal</th>
          </tr>
        </thead>
        <tbody>
          {atencion.detalles.map((d) => (
            <tr key={d.servicio_id}>
              <td>{d.servicio_nombre}</td>
              <td className="num">{d.cantidad}</td>
              <td className="num">{dinero(d.precio_unitario)}</td>
              <td className="num">{dinero(d.subtotal)}</td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <td colSpan={3}>Total</td>
            <td className="num total">{dinero(atencion.total)}</td>
          </tr>
        </tfoot>
      </table>

      {error && <Mensaje tipo="error">{error.message}</Mensaje>}

      {/* Solo aparecen las transiciones permitidas y las acciones del rol; el backEnd igual las revisa */}
      {(transiciones.length > 0 || eliminable) && (
        <div className="acciones">
          {transiciones.map((estado) => (
            <button key={estado} type="button" className={ACCION[estado]?.peligro ? "peligro" : ""} onClick={() => cambiarEstado(estado)} disabled={trabajando}>
              {ACCION[estado]?.texto || `Pasar a ${estado}`}
            </button>
          ))}
          {eliminable && (
            <button type="button" className="peligro secundario" onClick={eliminar} disabled={trabajando}>
              Eliminar
            </button>
          )}
        </div>
      )}
      {transiciones.length === 0 && <p className="ayuda">Esta atención está {atencion.estado}: ya no cambia de estado.</p>}
    </section>
  );
}
