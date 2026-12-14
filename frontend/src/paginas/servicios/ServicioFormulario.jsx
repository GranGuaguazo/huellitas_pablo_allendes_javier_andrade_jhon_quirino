import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import EstadoServicio from "../../componentes/EstadoServicio.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { dinero } from "../../formato.js";
import { useSesion } from "../../sesion/SesionContext.jsx";

const VACIO = { codigo: "", nombre: "", descripcion: "", precio: "", activo: true };

/**
 * Una sola pantalla para /servicios/nuevo (POST) y /servicios/:id (PUT).
 * Recepción solo ve la ficha; el veterinario edita, suspende o reactiva y
 * elimina. El backEnd igual revisa cada acción (403 si el rol no puede).
 */
export default function ServicioFormulario() {
  const { id } = useParams();
  const esNuevo = !id;
  const { puede } = useSesion();
  const navegar = useNavigate();

  const [servicio, setServicio] = useState(null); // lo guardado en el backEnd
  const [datos, setDatos] = useState(VACIO); // lo que se escribe
  const [cargando, setCargando] = useState(!esNuevo);
  const [error, setError] = useState(null);
  const [exito, setExito] = useState(null);
  const [trabajando, setTrabajando] = useState(false);

  useEffect(() => {
    if (esNuevo) return;
    api(`/servicios/${id}/`)
      .then((s) => {
        setServicio(s);
        setDatos({ ...s, descripcion: s.descripcion || "", precio: String(s.precio) });
      })
      .catch(setError)
      .finally(() => setCargando(false));
  }, [id, esNuevo]);

  const cambiar = (e) => {
    const { name, value, type, checked } = e.target;
    setDatos({ ...datos, [name]: type === "checkbox" ? checked : value });
  };

  async function guardar(evento) {
    evento.preventDefault();
    setTrabajando(true);
    setError(null);
    setExito(null);
    const cuerpo = {
      codigo: datos.codigo.trim().toUpperCase(),
      nombre: datos.nombre,
      descripcion: datos.descripcion.trim() || null,
      precio: datos.precio,
      activo: datos.activo,
    };
    try {
      if (esNuevo) {
        const creado = await api("/servicios/", { method: "POST", body: cuerpo });
        navegar("/servicios", { state: { exito: `Servicio ${creado.codigo} «${creado.nombre}» creado.` } });
        return;
      }
      const actualizado = await api(`/servicios/${id}/`, { method: "PUT", body: cuerpo });
      setServicio(actualizado);
      setDatos({ ...actualizado, descripcion: actualizado.descripcion || "", precio: String(actualizado.precio) });
      setExito("Cambios guardados.");
    } catch (e) {
      setError(e);
    } finally {
      setTrabajando(false);
    }
  }

  // Suspender o reactivar con PATCH: solo cambia «activo», el resto se conserva
  async function cambiarActivo() {
    const activo = !servicio.activo;
    if (!activo && !window.confirm(`¿Suspender «${servicio.nombre}»? No se podrá agregar a atenciones nuevas.`)) return;
    setTrabajando(true);
    setError(null);
    setExito(null);
    try {
      const actualizado = await api(`/servicios/${id}/`, { method: "PATCH", body: { activo } });
      setServicio(actualizado);
      setDatos({ ...datos, activo: actualizado.activo });
      setExito(actualizado.activo ? "Servicio reactivado." : "Servicio suspendido.");
    } catch (e) {
      setError(e);
    } finally {
      setTrabajando(false);
    }
  }

  async function eliminar() {
    if (!window.confirm(`¿Eliminar el servicio ${servicio.codigo} «${servicio.nombre}»? No se puede deshacer.`)) return;
    setTrabajando(true);
    setError(null);
    setExito(null);
    try {
      await api(`/servicios/${id}/`, { method: "DELETE" });
      navegar("/servicios", { replace: true, state: { exito: `Servicio ${servicio.codigo} eliminado.` } });
    } catch (e) {
      // 409 si el servicio ya se usó en una atención: se sugiere suspenderlo
      setError(e);
      setTrabajando(false);
    }
  }

  if (cargando) return <Cargando />;
  if (!esNuevo && !servicio) {
    return (
      <section>
        <Mensaje tipo="error">{error?.message || "No se encontró el servicio."}</Mensaje>
        <Link to="/servicios">← Volver al listado</Link>
      </section>
    );
  }

  const editable = esNuevo ? puede("crear", "servicios") : puede("cambiar", "servicios");
  const errorGeneral = error && !["codigo", "nombre", "descripcion", "precio", "activo"].includes(error.campo);

  const encabezado = (
    <div className="titulo">
      <h1>
        {esNuevo ? "Nuevo servicio" : `${servicio.codigo} · ${servicio.nombre}`}
        {!esNuevo && <EstadoServicio activo={servicio.activo} />}
      </h1>
      <Link to="/servicios">← Volver al listado</Link>
    </div>
  );

  // Recepción: solo la ficha, sin formulario
  if (!editable) {
    return (
      <section>
        {encabezado}
        {esNuevo ? (
          <Mensaje tipo="error">Tu rol no puede crear servicios.</Mensaje>
        ) : (
          <>
            <dl className="ficha">
              <dt>Código</dt>
              <dd>{servicio.codigo}</dd>
              <dt>Nombre</dt>
              <dd>{servicio.nombre}</dd>
              <dt>Descripción</dt>
              <dd>{servicio.descripcion || "—"}</dd>
              <dt>Precio</dt>
              <dd>{dinero(servicio.precio)}</dd>
              <dt>Estado</dt>
              <dd>{servicio.activo ? "Activo" : "Suspendido: no se agrega a atenciones nuevas"}</dd>
            </dl>
            <p className="ayuda">Recepción solo puede ver los servicios.</p>
          </>
        )}
      </section>
    );
  }

  return (
    <section>
      {encabezado}
      <Mensaje tipo="exito">{exito}</Mensaje>

      <form className="formulario" onSubmit={guardar}>
        <div className="fila">
          <label>
            Código
            <input
              name="codigo"
              value={datos.codigo}
              onChange={cambiar}
              maxLength={6}
              placeholder="AAA-00, por ejemplo VAC-01"
              required
            />
            <ErrorCampo error={error} campo="codigo" />
          </label>
          <label>
            Precio (pesos)
            <input name="precio" type="number" min="0" step="0.01" value={datos.precio} onChange={cambiar} placeholder="Ej.: 15000" required />
            <ErrorCampo error={error} campo="precio" />
          </label>
        </div>
        <label>
          Nombre
          <input name="nombre" value={datos.nombre} onChange={cambiar} maxLength={100} placeholder="Ej.: Vacuna antirrábica" required />
          <ErrorCampo error={error} campo="nombre" />
        </label>
        <label>
          Descripción (opcional)
          <input name="descripcion" value={datos.descripcion} onChange={cambiar} maxLength={1000} />
          <ErrorCampo error={error} campo="descripcion" />
        </label>
        {esNuevo && (
          <label className="casilla">
            <input name="activo" type="checkbox" checked={datos.activo} onChange={cambiar} />
            Activo (se puede agregar a atenciones)
          </label>
        )}

        {errorGeneral && <Mensaje tipo="error">{error.message}</Mensaje>}

        <div className="acciones">
          <button type="submit" disabled={trabajando}>
            {trabajando ? "Guardando…" : esNuevo ? "Crear servicio" : "Guardar cambios"}
          </button>
          {!esNuevo && (
            <button type="button" className={servicio.activo ? "secundario" : ""} onClick={cambiarActivo} disabled={trabajando}>
              {servicio.activo ? "Suspender" : "Reactivar"}
            </button>
          )}
          {!esNuevo && puede("eliminar", "servicios") && (
            <button type="button" className="peligro secundario" onClick={eliminar} disabled={trabajando}>
              Eliminar
            </button>
          )}
        </div>
        {!esNuevo && (
          <p className="ayuda">
            Un servicio que ya se usó en una atención no se puede eliminar: suspéndelo para que no se agregue a atenciones nuevas.
          </p>
        )}
      </form>
    </section>
  );
}
