import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import Paginacion from "../../componentes/Paginacion.jsx";
import { useSesion } from "../../sesion/SesionContext.jsx";

const SIN_FILTROS = { buscar: "", comuna: "" };

export default function DuenosLista() {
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
    api("/duenos/", { params: { ...filtros, page: pagina, page_size: tamano } })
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
        <h1>Dueños</h1>
        {puede("crear", "duenos") && (
          <Link className="boton" to="/duenos/nuevo">
            + Nuevo dueño
          </Link>
        )}
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>

      <form className="filtros" onSubmit={filtrar}>
        <label>
          Buscar
          <input name="buscar" value={formulario.buscar} onChange={cambiar} placeholder="RUT, nombre o email" />
        </label>
        <label>
          Comuna
          <input name="comuna" value={formulario.comuna} onChange={cambiar} placeholder="Nombre exacto, ej.: Ñuñoa" />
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
            <p className="vacio">No hay dueños con esos filtros.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>RUT</th>
                  <th>Nombre</th>
                  <th>Teléfono</th>
                  <th>Email</th>
                  <th>Comuna</th>
                </tr>
              </thead>
              <tbody>
                {datos.results.map((d) => (
                  <tr key={d.id} onClick={() => navegar(`/duenos/${d.id}`)}>
                    <td>{d.rut}</td>
                    <td>
                      <Link to={`/duenos/${d.id}`} onClick={(e) => e.stopPropagation()}>
                        {d.nombre}
                      </Link>
                    </td>
                    <td>{d.telefono}</td>
                    <td>{d.email}</td>
                    <td>{d.comuna}</td>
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
