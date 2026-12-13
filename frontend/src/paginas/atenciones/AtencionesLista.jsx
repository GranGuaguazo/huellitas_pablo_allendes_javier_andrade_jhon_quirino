import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import EstadoAtencion from "../../componentes/EstadoAtencion.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import Paginacion from "../../componentes/Paginacion.jsx";
import { dinero, ESTADOS, fechaHora } from "../../formato.js";
import { useSesion } from "../../sesion/SesionContext.jsx";

const SIN_FILTROS = { buscar: "", estado: "", desde: "", hasta: "" };

export default function AtencionesLista() {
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
    api("/atenciones/", { params: { ...filtros, page: pagina, page_size: tamano } })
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
        <h1>Atenciones</h1>
        {puede("crear", "atenciones") && (
          <Link className="boton" to="/atenciones/nueva">
            + Nueva atención
          </Link>
        )}
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>

      <form className="filtros" onSubmit={filtrar}>
        <label>
          Buscar
          <input name="buscar" value={formulario.buscar} onChange={cambiar} placeholder="Motivo o mascota" />
        </label>
        <label>
          Estado
          <select name="estado" value={formulario.estado} onChange={cambiar}>
            <option value="">Todos</option>
            {Object.entries(ESTADOS).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {texto}
              </option>
            ))}
          </select>
        </label>
        <label>
          Desde
          <input type="date" name="desde" value={formulario.desde} onChange={cambiar} />
        </label>
        <label>
          Hasta
          <input type="date" name="hasta" value={formulario.hasta} onChange={cambiar} />
          <ErrorCampo error={error} campo="hasta" />
        </label>
        <div className="filtros-botones">
          <button type="submit">Filtrar</button>
          <button type="button" className="secundario" onClick={limpiar}>
            Limpiar
          </button>
        </div>
      </form>

      {error && !error.campo && <Mensaje tipo="error">{error.message}</Mensaje>}
      {cargando && <Cargando />}

      {!cargando && datos && (
        <>
          {datos.results.length === 0 ? (
            <p className="vacio">No hay atenciones con esos filtros.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>N.º</th>
                  <th>Fecha</th>
                  <th>Mascota</th>
                  <th>Motivo</th>
                  <th>Estado</th>
                  <th className="num">Total</th>
                </tr>
              </thead>
              <tbody>
                {datos.results.map((a) => (
                  <tr key={a.id} onClick={() => navegar(`/atenciones/${a.id}`)}>
                    <td>{a.id}</td>
                    <td>{fechaHora(a.fecha)}</td>
                    <td>{a.mascota_nombre}</td>
                    <td>
                      <Link to={`/atenciones/${a.id}`} onClick={(e) => e.stopPropagation()}>
                        {a.motivo}
                      </Link>
                    </td>
                    <td>
                      <EstadoAtencion estado={a.estado} />
                    </td>
                    <td className="num">{dinero(a.total)}</td>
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
