import { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import EstadoAtencion from "../../componentes/EstadoAtencion.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { dinero, fechaHora, fechaISO } from "../../formato.js";
import { useSesion } from "../../sesion/SesionContext.jsx";
import { ESPECIES, SEXOS } from "./opciones.js";

const CAMPOS = ["dueno_id", "nombre", "especie", "sexo", "raza", "fecha_nacimiento"];
const VACIO = { dueno_id: "", nombre: "", especie: "perro", sexo: "M", raza: "", fecha_nacimiento: "" };

/**
 * Una sola pantalla para /mascotas/nueva (POST) y /mascotas/:id (PUT).
 * /mascotas/nueva?dueno=3 deja elegido el dueño (botón «Agregar mascota»
 * de la ficha del dueño). Recepción y veterinario crean y editan; solo el
 * veterinario elimina. Una mascota con atenciones no se puede eliminar
 * (R3, 409): la ficha muestra sus atenciones.
 */
export default function MascotaFormulario() {
  const { id } = useParams();
  const esNuevo = !id;
  const [parametros] = useSearchParams();
  const { puede } = useSesion();
  const navegar = useNavigate();

  const [mascota, setMascota] = useState(null); // lo guardado en el backEnd
  const [datos, setDatos] = useState({ ...VACIO, dueno_id: parametros.get("dueno") || "" });
  const [duenos, setDuenos] = useState([]);
  const [atenciones, setAtenciones] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [exito, setExito] = useState(null);
  const [trabajando, setTrabajando] = useState(false);

  useEffect(() => {
    const pedirDuenos = api("/duenos/", { params: { page_size: 100 } });
    const pedirMascota = esNuevo ? Promise.resolve(null) : api(`/mascotas/${id}/`);
    const pedirAtenciones = esNuevo
      ? Promise.resolve(null)
      : api("/atenciones/", { params: { mascota: id, page_size: 10 } }).catch(() => null);
    Promise.all([pedirDuenos, pedirMascota, pedirAtenciones])
      .then(([d, m, a]) => {
        setDuenos(d.results);
        if (m) {
          setMascota(m);
          setDatos(aFormulario(m));
        }
        setAtenciones(a);
      })
      .catch(setError)
      .finally(() => setCargando(false));
  }, [id, esNuevo]);

  const cambiar = (e) => setDatos({ ...datos, [e.target.name]: e.target.value });

  async function guardar(evento) {
    evento.preventDefault();
    setTrabajando(true);
    setError(null);
    setExito(null);
    const cuerpo = {
      dueno_id: Number(datos.dueno_id),
      nombre: datos.nombre.trim(),
      especie: datos.especie,
      sexo: datos.sexo,
      raza: datos.raza.trim() || null,
      fecha_nacimiento: datos.fecha_nacimiento || null,
    };
    try {
      if (esNuevo) {
        const creada = await api("/mascotas/", { method: "POST", body: cuerpo });
        navegar(`/mascotas/${creada.id}`, { replace: true });
        return;
      }
      const actualizada = await api(`/mascotas/${id}/`, { method: "PUT", body: cuerpo });
      setMascota(actualizada);
      setDatos(aFormulario(actualizada));
      setExito("Cambios guardados.");
    } catch (e) {
      setError(e);
    } finally {
      setTrabajando(false);
    }
  }

  async function eliminar() {
    if (!window.confirm(`¿Eliminar a ${mascota.nombre}? No se puede deshacer.`)) return;
    setTrabajando(true);
    setError(null);
    setExito(null);
    try {
      await api(`/mascotas/${id}/`, { method: "DELETE" });
      navegar("/mascotas", { replace: true, state: { exito: `Mascota ${mascota.nombre} eliminada.` } });
    } catch (e) {
      // 409 si tiene atenciones (R3: borrado protegido)
      setError(e);
      setTrabajando(false);
    }
  }

  if (cargando) return <Cargando />;
  if (!esNuevo && !mascota) {
    return (
      <section>
        <Mensaje tipo="error">{error?.message || "No se encontró la mascota."}</Mensaje>
        <Link to="/mascotas">← Volver al listado</Link>
      </section>
    );
  }

  const editable = esNuevo ? puede("crear", "mascotas") : puede("cambiar", "mascotas");
  const errorGeneral = error && !CAMPOS.includes(error.campo);
  const dueno = mascota && duenos.find((d) => d.id === mascota.dueno_id);

  return (
    <section>
      <div className="titulo">
        <h1>{esNuevo ? "Nueva mascota" : mascota.nombre}</h1>
        <Link to="/mascotas">← Volver al listado</Link>
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>
      {dueno && (
        <p className="ayuda">
          Dueño: <Link to={`/duenos/${dueno.id}`}>{dueno.nombre}</Link> · {dueno.telefono}
        </p>
      )}

      {!editable ? (
        <Mensaje tipo="error">Tu rol no puede {esNuevo ? "crear" : "cambiar"} mascotas.</Mensaje>
      ) : (
        <form className="formulario" onSubmit={guardar}>
          <label>
            Dueño
            <select name="dueno_id" value={datos.dueno_id} onChange={cambiar} required>
              <option value="">Elegir dueño…</option>
              {duenos.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.nombre} ({d.rut})
                </option>
              ))}
            </select>
            <ErrorCampo error={error} campo="dueno_id" />
          </label>
          <div className="fila">
            <label>
              Nombre
              <input name="nombre" value={datos.nombre} onChange={cambiar} maxLength={60} required />
              <ErrorCampo error={error} campo="nombre" />
            </label>
            <label>
              Raza (opcional)
              <input name="raza" value={datos.raza} onChange={cambiar} maxLength={60} />
              <ErrorCampo error={error} campo="raza" />
            </label>
          </div>
          <div className="fila">
            <label>
              Especie
              <select name="especie" value={datos.especie} onChange={cambiar} required>
                {ESPECIES.map((e) => (
                  <option key={e.valor} value={e.valor}>
                    {e.texto}
                  </option>
                ))}
              </select>
              <ErrorCampo error={error} campo="especie" />
            </label>
            <label>
              Sexo
              <select name="sexo" value={datos.sexo} onChange={cambiar} required>
                {Object.entries(SEXOS).map(([valor, texto]) => (
                  <option key={valor} value={valor}>
                    {texto}
                  </option>
                ))}
              </select>
              <ErrorCampo error={error} campo="sexo" />
            </label>
          </div>
          <label>
            Fecha de nacimiento (opcional)
            <input name="fecha_nacimiento" type="date" value={datos.fecha_nacimiento} onChange={cambiar} max={fechaISO()} />
            <ErrorCampo error={error} campo="fecha_nacimiento" />
          </label>

          {errorGeneral && <Mensaje tipo="error">{error.message}</Mensaje>}

          <div className="acciones">
            <button type="submit" disabled={trabajando}>
              {trabajando ? "Guardando…" : esNuevo ? "Crear mascota" : "Guardar cambios"}
            </button>
            {!esNuevo && puede("eliminar", "mascotas") && (
              <button type="button" className="peligro secundario" onClick={eliminar} disabled={trabajando}>
                Eliminar
              </button>
            )}
          </div>
          {!esNuevo && puede("eliminar", "mascotas") && (
            <p className="ayuda">Una mascota con atenciones registradas no se puede eliminar.</p>
          )}
        </form>
      )}

      {!esNuevo && atenciones && (
        <>
          <div className="titulo">
            <h2>Atenciones</h2>
            {puede("crear", "atenciones") && (
              <Link className="boton" to="/atenciones/nueva">
                + Nueva atención
              </Link>
            )}
          </div>
          {atenciones.results.length === 0 ? (
            <p className="vacio">Esta mascota no tiene atenciones.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>N.º</th>
                  <th>Fecha</th>
                  <th>Motivo</th>
                  <th>Estado</th>
                  <th className="num">Total</th>
                </tr>
              </thead>
              <tbody>
                {atenciones.results.map((a) => (
                  <tr key={a.id} onClick={() => navegar(`/atenciones/${a.id}`)}>
                    <td>{a.id}</td>
                    <td>{fechaHora(a.fecha)}</td>
                    <td>{a.motivo}</td>
                    <td>
                      <EstadoAtencion estado={a.estado} />
                    </td>
                    <td className="num">{dinero(a.total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          {atenciones.count > atenciones.results.length && (
            <p className="ayuda">
              Se muestran las {atenciones.results.length} primeras de {atenciones.count}.
            </p>
          )}
        </>
      )}
    </section>
  );
}

function aFormulario(m) {
  return {
    dueno_id: String(m.dueno_id),
    nombre: m.nombre,
    especie: m.especie,
    sexo: m.sexo,
    raza: m.raza || "",
    fecha_nacimiento: m.fecha_nacimiento || "",
  };
}
