import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import Paginacion from "../../componentes/Paginacion.jsx";
import { useSesion } from "../../sesion/SesionContext.jsx";
import { ESPECIES, SEXOS } from "./opciones.js";

const SIN_FILTROS = { buscar: "", especie: "", dueno: "" };

export default function MascotasLista() {
  const { puede } = useSesion();
  const navegar = useNavigate();
  const exito = useLocation().state?.exito;

  const [formulario, setFormulario] = useState(SIN_FILTROS); // lo que se escribe
  const [filtros, setFiltros] = useState(SIN_FILTROS); // lo que se consulta
  const [pagina, setPagina] = useState(1);
  const [tamano, setTamano] = useState(10);
  const [datos, setDatos] = useState(null);
  const [duenos, setDuenos] = useState([]); // para el filtro y el nombre del dueño en cada fila
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);

  // La API de mascotas entrega solo dueno_id: los nombres salen del listado de dueños
  useEffect(() => {
    api("/duenos/", { params: { page_size: 100 } })
      .then((r) => setDuenos(r.results))
      .catch(() => setDuenos([]));
  }, []);

  useEffect(() => {
    let vigente = true;
    setCargando(true);
    setError(null);
    api("/mascotas/", { params: { ...filtros, page: pagina, page_size: tamano } })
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
  const nombreDueno = (dueno_id) => duenos.find((d) => d.id === dueno_id)?.nombre || `Dueño n.º ${dueno_id}`;
  const nombreEspecie = (valor) => ESPECIES.find((e) => e.valor === valor)?.texto || valor;

  return (
    <section>
      <div className="titulo">
        <h1>Mascotas</h1>
        {puede("crear", "mascotas") && (
          <Link className="boton" to="/mascotas/nueva">
            + Nueva mascota
          </Link>
        )}
      </div>
      <Mensaje tipo="exito">{exito}</Mensaje>

      <form className="filtros" onSubmit={filtrar}>
        <label>
          Buscar
          <input name="buscar" value={formulario.buscar} onChange={cambiar} placeholder="Nombre o raza" />
        </label>
        <label>
          Especie
          <select name="especie" value={formulario.especie} onChange={cambiar}>
            <option value="">Todas</option>
            {ESPECIES.map((e) => (
              <option key={e.valor} value={e.valor}>
                {e.texto}
              </option>
            ))}
          </select>
        </label>
        <label>
          Dueño
          <select name="dueno" value={formulario.dueno} onChange={cambiar}>
            <option value="">Todos</option>
            {duenos.map((d) => (
              <option key={d.id} value={d.id}>
                {d.nombre} ({d.rut})
              </option>
            ))}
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
            <p className="vacio">No hay mascotas con esos filtros.</p>
          ) : (
            <table className="tabla tabla-clic">
              <thead>
                <tr>
                  <th>Nombre</th>
                  <th>Especie</th>
                  <th>Raza</th>
                  <th>Sexo</th>
                  <th>Dueño</th>
                </tr>
              </thead>
              <tbody>
                {datos.results.map((m) => (
                  <tr key={m.id} onClick={() => navegar(`/mascotas/${m.id}`)}>
                    <td>
                      <Link to={`/mascotas/${m.id}`} onClick={(e) => e.stopPropagation()}>
                        {m.nombre}
                      </Link>
                    </td>
                    <td>{nombreEspecie(m.especie)}</td>
                    <td>{m.raza || "—"}</td>
                    <td>{SEXOS[m.sexo] || m.sexo}</td>
                    <td>{nombreDueno(m.dueno_id)}</td>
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
