import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { dinero } from "../../formato.js";

let siguienteClave = 1;
const lineaNueva = () => ({ clave: siguienteClave++, servicio_id: "", cantidad: 1 });

function mananaALas10() {
  const d = new Date(Date.now() + 864e5);
  d.setHours(10, 0, 0, 0);
  const local = new Date(d.getTime() - d.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16); // formato de <input type="datetime-local">
}

/** Error de una línea: el campo principal (detalles[0].cantidad) o la lista anidada. */
function errorLinea(error, indice, campo) {
  if (!error) return null;
  if (error.campo === `detalles[${indice}].${campo}`) return error.message;
  const linea = error.errores?.detalles?.[indice];
  return Array.isArray(linea?.[campo]) ? linea[campo][0] : null;
}

export default function AtencionNueva() {
  const navegar = useNavigate();
  const [servicios, setServicios] = useState([]);
  const [mascotas, setMascotas] = useState(null); // null = sin API de mascotas: se escribe el número
  const [cargando, setCargando] = useState(true);
  const [errorCarga, setErrorCarga] = useState(null);

  const [mascotaId, setMascotaId] = useState("");
  const [fecha, setFecha] = useState(mananaALas10);
  const [motivo, setMotivo] = useState("");
  const [lineas, setLineas] = useState([lineaNueva()]);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    // R2: solo se ofrecen servicios activos (el backEnd igual lo revisa)
    const pedirServicios = api("/servicios/", { params: { activo: "true", page_size: 100 } });
    const pedirMascotas = api("/mascotas/", { params: { page_size: 100 } }).catch((e) => {
      if (e.status === 404) return null; // la API de mascotas todavía no existe
      throw e;
    });
    Promise.all([pedirServicios, pedirMascotas])
      .then(([s, m]) => {
        setServicios(s.results);
        setMascotas(m ? m.results : null);
      })
      .catch(setErrorCarga)
      .finally(() => setCargando(false));
  }, []);

  const precioDe = (id) => Number(servicios.find((s) => s.id === Number(id))?.precio || 0);
  const subtotal = (l) => precioDe(l.servicio_id) * (Number(l.cantidad) || 0);
  const total = lineas.reduce((suma, l) => suma + subtotal(l), 0);

  const cambiarLinea = (clave, campo, valor) =>
    setLineas(lineas.map((l) => (l.clave === clave ? { ...l, [campo]: valor } : l)));
  const quitarLinea = (clave) => setLineas(lineas.filter((l) => l.clave !== clave));

  async function guardar(evento) {
    evento.preventDefault();
    setEnviando(true);
    setError(null);
    try {
      const atencion = await api("/atenciones/", {
        method: "POST",
        body: {
          mascota_id: Number(mascotaId),
          fecha,
          motivo,
          detalles: lineas.map((l) => ({ servicio_id: Number(l.servicio_id), cantidad: Number(l.cantidad) })),
        },
      });
      navegar(`/atenciones/${atencion.id}`, {
        state: { exito: `Atención n.º ${atencion.id} agendada para ${atencion.mascota_nombre}.` },
      });
    } catch (e) {
      setError(e);
      setEnviando(false);
    }
  }

  if (cargando) return <Cargando />;
  if (errorCarga) return <Mensaje tipo="error">{errorCarga.message}</Mensaje>;

  const elegidos = lineas.map((l) => Number(l.servicio_id));
  const erroresGenerales = error && (!error.campo || error.campo === "detalles");

  return (
    <section>
      <div className="titulo">
        <h1>Nueva atención</h1>
        <Link to="/atenciones">← Volver al listado</Link>
      </div>

      <form className="formulario" onSubmit={guardar}>
        <div className="fila">
          <label>
            Mascota
            {mascotas ? (
              <select value={mascotaId} onChange={(e) => setMascotaId(e.target.value)} required>
                <option value="">Elegir…</option>
                {mascotas.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.nombre} ({m.especie}, n.º {m.id})
                  </option>
                ))}
              </select>
            ) : (
              <input type="number" min="1" value={mascotaId} onChange={(e) => setMascotaId(e.target.value)} placeholder="N.º de mascota" required />
            )}
            <ErrorCampo error={error} campo="mascota_id" />
          </label>
          <label>
            Fecha y hora
            <input type="datetime-local" value={fecha} onChange={(e) => setFecha(e.target.value)} required />
            <ErrorCampo error={error} campo="fecha" />
          </label>
        </div>
        <label>
          Motivo
          <input value={motivo} onChange={(e) => setMotivo(e.target.value)} maxLength={200} placeholder="Ej.: control anual y vacunas" required />
          <ErrorCampo error={error} campo="motivo" />
        </label>

        <h2>Servicios</h2>
        <table className="tabla lineas">
          <thead>
            <tr>
              <th>Servicio</th>
              <th className="num">Precio</th>
              <th>Cantidad</th>
              <th className="num">Subtotal</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {lineas.map((l, i) => (
              <tr key={l.clave}>
                <td>
                  <select value={l.servicio_id} onChange={(e) => cambiarLinea(l.clave, "servicio_id", e.target.value)} required>
                    <option value="">Elegir servicio…</option>
                    {servicios.map((s) => (
                      // Un servicio va una sola vez por atención (clave compuesta): se sube la cantidad
                      <option key={s.id} value={s.id} disabled={s.id !== Number(l.servicio_id) && elegidos.includes(s.id)}>
                        {s.codigo} · {s.nombre}
                      </option>
                    ))}
                  </select>
                  {errorLinea(error, i, "servicio_id") && <p className="error-campo">{errorLinea(error, i, "servicio_id")}</p>}
                </td>
                <td className="num">{l.servicio_id ? dinero(precioDe(l.servicio_id)) : "—"}</td>
                <td>
                  <input type="number" min="1" max="99999" value={l.cantidad} onChange={(e) => cambiarLinea(l.clave, "cantidad", e.target.value)} required className="cantidad" />
                  {errorLinea(error, i, "cantidad") && <p className="error-campo">{errorLinea(error, i, "cantidad")}</p>}
                </td>
                <td className="num">{dinero(subtotal(l))}</td>
                <td>
                  <button type="button" className="enlace peligro" onClick={() => quitarLinea(l.clave)} disabled={lineas.length === 1} title="Quitar línea">
                    Quitar
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <td colSpan={3}>
                <button type="button" className="secundario" onClick={() => setLineas([...lineas, lineaNueva()])} disabled={lineas.length >= servicios.length}>
                  + Agregar servicio
                </button>
              </td>
              <td className="num total">{dinero(total)}</td>
              <td />
            </tr>
          </tfoot>
        </table>
        <p className="ayuda">El total es una vista previa con los precios vigentes; el backEnd lo vuelve a calcular al guardar.</p>

        {erroresGenerales && <Mensaje tipo="error">{error.message}</Mensaje>}

        <div className="acciones">
          <button type="submit" disabled={enviando}>
            {enviando ? "Guardando…" : "Agendar atención"}
          </button>
        </div>
      </form>
    </section>
  );
}
