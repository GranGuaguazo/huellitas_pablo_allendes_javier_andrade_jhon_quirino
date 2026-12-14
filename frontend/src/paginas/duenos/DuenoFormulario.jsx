import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { fechaHora } from "../../formato.js";
import { ESPECIES, SEXOS } from "../mascotas/opciones.js";
import { useSesion } from "../../sesion/SesionContext.jsx";

const CAMPOS = ["rut", "nombre", "telefono", "email", "comuna"];
const VACIO = { rut: "", nombre: "", telefono: "", email: "", comuna: "" };

/**
 * Una sola pantalla para /duenos/nuevo (POST) y /duenos/:id (PUT).
 * Recepción y veterinario crean y editan; solo el veterinario elimina.
 * Un dueño con mascotas no se puede eliminar (R3, 409): la ficha muestra
 * sus mascotas para que se vea por qué.
 */
export default function DuenoFormulario() {
  const { id } = useParams();
  const esNuevo = !id;
  const { puede } = useSesion();
  const navegar = useNavigate();

  const [dueno, setDueno] = useState(null); // lo guardado en el backEnd
  const [datos, setDatos] = useState(VACIO); // lo que se escribe
  const [mascotas, setMascotas] = useState([]);
  const [cargando, setCargando] = useState(!esNuevo);
  const [error, setError] = useState(null);
  const [exito, setExito] = useState(null);
  const [trabajando, setTrabajando] = useState(false);

  useEffect(() => {
    if (esNuevo) return;
    Promise.all([api(`/duenos/${id}/`), api("/mascotas/", { params: { dueno: id, page_size: 100 } })])
      .then(([d, m]) => {
        setDueno(d);
        setDatos(d);
        setMascotas(m.results);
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
    const cuerpo = Object.fromEntries(CAMPOS.map((c) => [c, datos[c].trim()]));
    try {
      if (esNuevo) {
        const creado = await api("/duenos/", { method: "POST", body: cuerpo });
        navegar(`/duenos/${creado.id}`, { replace: true });
        return;
      }
      const actualizado = await api(`/duenos/${id}/`, { method: "PUT", body: cuerpo });
      setDueno(actualizado);
      setDatos(actualizado);
      setExito("Cambios guardados.");
    } catch (e) {
      setError(e);
    } finally {
      setTrabajando(false);
    }
  }

  async function eliminar() {
    if (!window.confirm(`¿Eliminar a ${dueno.nombre} (${dueno.rut})? No se puede deshacer.`)) return;
    setTrabajando(true);
    setError(null);
    setExito(null);
    try {
      await api(`/duenos/${id}/`, { method: "DELETE" });
      navegar("/duenos", { replace: true, state: { exito: `Dueño ${dueno.nombre} eliminado.` } });
    } catch (e) {
      // 409 si tiene mascotas (R3: borrado protegido)
      setError(e);
      setTrabajando(false);
    }
  }

  if (cargando) return <Cargando />;
  if (!esNuevo && !dueno) {
    return (
      <section>
        <Mensaje tipo="error">{error?.message || "No se encontró el dueño."}</Mensaje>
        <Link to="/duenos">← Volver al listado</Link>
      </section>
    );
  }

  const editable = esNuevo ? puede("crear", "duenos") : puede("cambiar", "duenos");
  const errorGeneral = error && !CAMPOS.includes(error.campo);
  const nombreEspecie = (valor) => ESPECIES.find((e) => e.valor === valor)?.texto || valor;

  return (
    <section>
      <div className="titulo">
        <h1>{esNuevo ? "Nuevo dueño" : dueno.nombre}</h1>
        <Link to="/duenos">← Volver al listado</Link>
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>
      {!esNuevo && dueno.fecha_registro && <p className="ayuda">Registrado el {fechaHora(dueno.fecha_registro)}.</p>}

      {!editable ? (
        <Mensaje tipo="error">Tu rol no puede {esNuevo ? "crear" : "cambiar"} dueños.</Mensaje>
      ) : (
        <form className="formulario" onSubmit={guardar}>
          <div className="fila">
            <label>
              RUT
              <input name="rut" value={datos.rut} onChange={cambiar} maxLength={20} placeholder="12.345.678-5" required />
              <ErrorCampo error={error} campo="rut" />
            </label>
            <label>
              Nombre
              <input name="nombre" value={datos.nombre} onChange={cambiar} maxLength={100} required />
              <ErrorCampo error={error} campo="nombre" />
            </label>
          </div>
          <div className="fila">
            <label>
              Teléfono
              <input name="telefono" value={datos.telefono} onChange={cambiar} maxLength={20} placeholder="+56 9 1234 5678" required />
              <ErrorCampo error={error} campo="telefono" />
            </label>
            <label>
              Email
              <input name="email" type="email" value={datos.email} onChange={cambiar} maxLength={120} required />
              <ErrorCampo error={error} campo="email" />
            </label>
          </div>
          <label>
            Comuna
            <input name="comuna" value={datos.comuna} onChange={cambiar} maxLength={60} required />
            <ErrorCampo error={error} campo="comuna" />
          </label>

          {errorGeneral && <Mensaje tipo="error">{error.message}</Mensaje>}

          <div className="acciones">
            <button type="submit" disabled={trabajando}>
              {trabajando ? "Guardando…" : esNuevo ? "Crear dueño" : "Guardar cambios"}
            </button>
            {!esNuevo && puede("eliminar", "duenos") && (
              <button type="button" className="peligro secundario" onClick={eliminar} disabled={trabajando}>
                Eliminar
              </button>
            )}
          </div>
          {!esNuevo && puede("eliminar", "duenos") && (
            <p className="ayuda">Un dueño con mascotas registradas no se puede eliminar: primero hay que eliminar o traspasar sus mascotas.</p>
          )}
        </form>
      )}

      {!esNuevo && (
        <>
          <div className="titulo">
            <h2>Mascotas</h2>
            {puede("crear", "mascotas") && (
              <Link className="boton" to={`/mascotas/nueva?dueno=${dueno.id}`}>
                + Agregar mascota
              </Link>
            )}
          </div>
          {mascotas.length === 0 ? (
            <p className="vacio">Este dueño no tiene mascotas registradas.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>Nombre</th>
                  <th>Especie</th>
                  <th>Raza</th>
                  <th>Sexo</th>
                </tr>
              </thead>
              <tbody>
                {mascotas.map((m) => (
                  <tr key={m.id} onClick={() => navegar(`/mascotas/${m.id}`)}>
                    <td>
                      <Link to={`/mascotas/${m.id}`} onClick={(e) => e.stopPropagation()}>
                        {m.nombre}
                      </Link>
                    </td>
                    <td>{nombreEspecie(m.especie)}</td>
                    <td>{m.raza || "—"}</td>
                    <td>{SEXOS[m.sexo] || m.sexo}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
    </section>
  );
}
