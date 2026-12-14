import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import EstadoServicio from "../../componentes/EstadoServicio.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import Paginacion from "../../componentes/Paginacion.jsx";
import { dinero } from "../../formato.js";
import { useSesion } from "../../sesion/SesionContext.jsx";

// activo: "" = todos, "true" = solo activos, "false" = solo suspendidos
const SIN_FILTROS = { buscar: "", activo: "" };

export default function ServiciosLista() {
  const { puede } = useSesion();
  const navegar = useNavigate();
  const exito = useLocation().state?.exito;

  const [formulario, setFormulario] = useState(SIN_FILTROS); // lo que se escribe
  const [filtros, setFiltros] = useState(SIN_FILTROS); // lo que se consulta
  const [pagina, setPagina] = useState(1);
  const [tamano, setTamano] = useState(10);
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let vigente = true;
    setCargando(true);
    setError(null);
    api("/servicios/", { params: { ...filtros, page: pagina, page_size: tamano } })
      .then((r) => vigente && setDatos(r))
      .catch((e) => vigente && setError(e))
      .finally(() => vigente && setCargando(false));
    return () => {
      vigente = false;
    };
  }, [filtros, pagina, tamano]);

  function filtrar(evento) {
    evento.preventDefault();
    setPagina(1);
    setFiltros(formulario);
  }

  function limpiar() {
    setFormulario(SIN_FILTROS);
    setFiltros(SIN_FILTROS);
    setPagina(1);
  }

  const cambiar = (e) => setFormulario({ ...formulario, [e.target.name]: e.target.value });

  return (
    <section>
      <div className="titulo">
        <h1>Servicios</h1>
        {puede("crear", "servicios") && (
          <Link className="boton" to="/servicios/nuevo">
            + Nuevo servicio
          </Link>
        )}
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>
      {!puede("cambiar", "servicios") && (
        <p className="ayuda">Recepción solo puede ver el catálogo: los precios los cambia el veterinario.</p>
      )}

      <form className="filtros" onSubmit={filtrar}>
        <label>
          Buscar
          <input name="buscar" value={formulario.buscar} onChange={cambiar} placeholder="Código o nombre" />
        </label>
        <label>
          Estado
          <select name="activo" value={formulario.activo} onChange={cambiar}>
            <option value="">Todos</option>
            <option value="true">Activos</option>
            <option value="false">Suspendidos</option>
          </select>
        </label>
        <div className="filtros-botones">
          <button type="submit">Filtrar</button>
          <button type="button" className="secundario" onClick={limpiar}>
            Limpiar
          </button>
        </div>
      </form>

      {error && <Mensaje tipo="error">{error.message}</Mensaje>}
      {cargando && <Cargando />}

      {!cargando && datos && (
        <>
          {datos.results.length === 0 ? (
            <p className="vacio">No hay servicios con esos filtros.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>Código</th>
                  <th>Nombre</th>
                  <th>Descripción</th>
                  <th>Estado</th>
                  <th className="num">Precio</th>
                </tr>
              </thead>
              <tbody>
                {datos.results.map((s) => (
                  <tr key={s.id} onClick={() => navegar(`/servicios/${s.id}`)}>
                    <td>{s.codigo}</td>
                    <td>
                      <Link to={`/servicios/${s.id}`} onClick={(e) => e.stopPropagation()}>
                        {s.nombre}
                      </Link>
                    </td>
                    <td className="ayuda">{s.descripcion || "—"}</td>
                    <td>
                      <EstadoServicio activo={s.activo} />
                    </td>
                    <td className="num">{dinero(s.precio)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <Paginacion
            pagina={pagina}
            tamano={tamano}
            total={datos.count}
            onPagina={setPagina}
            onTamano={(t) => {
              setTamano(t);
              setPagina(1);
            }}
          />
        </>
      )}
    </section>
  );
}
