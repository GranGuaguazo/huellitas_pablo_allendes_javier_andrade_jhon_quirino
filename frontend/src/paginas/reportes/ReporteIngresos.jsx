import { useEffect, useState } from "react";

import { api } from "../../api.js";
import Cargando from "../../componentes/Cargando.jsx";
import ErrorCampo from "../../componentes/ErrorCampo.jsx";
import Mensaje from "../../componentes/Mensaje.jsx";
import { dinero, fechaISO } from "../../formato.js";

const primerDiaDelMes = () => {
  const hoy = new Date();
  return fechaISO(new Date(hoy.getFullYear(), hoy.getMonth(), 1));
};

/** Ingresos por servicio en un rango de fechas: solo cuentan las atenciones pagadas. */
export default function ReporteIngresos() {
  const [rango, setRango] = useState({ desde: primerDiaDelMes(), hasta: fechaISO() });
  const [reporte, setReporte] = useState(null);
  const [error, setError] = useState(null);
  const [cargando, setCargando] = useState(false);

  async function consultar(evento) {
    evento?.preventDefault();
    setCargando(true);
    setError(null);
    try {
      setReporte(await api("/reportes/ingresos-por-servicio/", { params: rango }));
    } catch (e) {
      setError(e);
      setReporte(null);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => {
    consultar();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps -- solo la primera vez

  const cambiar = (e) => setRango({ ...rango, [e.target.name]: e.target.value });
  const mayor = reporte ? Math.max(...reporte.servicios.map((s) => s.ingresos), 1) : 1;

  return (
    <section>
      <h1>Reporte de ingresos por servicio</h1>
      <p className="ayuda">Suma lo cobrado en las atenciones pagadas cuya fecha está en el rango (ambos días incluidos).</p>

      <form className="filtros" onSubmit={consultar}>
        <label>
          Desde
          <input type="date" name="desde" value={rango.desde} onChange={cambiar} required />
          <ErrorCampo error={error} campo="desde" />
        </label>
        <label>
          Hasta
          <input type="date" name="hasta" value={rango.hasta} onChange={cambiar} required />
          <ErrorCampo error={error} campo="hasta" />
        </label>
        <div className="filtros-botones">
          <button type="submit" disabled={cargando}>
            Consultar
          </button>
        </div>
      </form>

      {error && !error.campo && <Mensaje tipo="error">{error.message}</Mensaje>}
      {cargando && <Cargando />}

      {!cargando && reporte && (
        <>
          <div className="resumen">
            <div>
              <span>Ingresos</span>
              <strong>{dinero(reporte.total_ingresos)}</strong>
            </div>
            <div>
              <span>Atenciones pagadas</span>
              <strong>{reporte.atenciones_pagadas}</strong>
            </div>
            <div>
              <span>Servicios distintos</span>
              <strong>{reporte.servicios.length}</strong>
            </div>
          </div>

          {reporte.servicios.length === 0 ? (
            <p className="vacio">No hay atenciones pagadas en ese rango.</p>
          ) : (
            <table className="tabla">
              <thead>
                <tr>
                  <th>Servicio</th>
                  <th className="num">Unidades</th>
                  <th className="num">Atenciones</th>
                  <th className="num">Ingresos</th>
                  <th className="barra-col">Participación</th>
                </tr>
              </thead>
              <tbody>
                {reporte.servicios.map((s) => (
                  <tr key={s.servicio_id}>
                    <td>{s.servicio_nombre}</td>
                    <td className="num">{s.cantidad}</td>
                    <td className="num">{s.atenciones}</td>
                    <td className="num">{dinero(s.ingresos)}</td>
                    <td className="barra-col">
                      <div className="barra-fondo" title={`${((s.ingresos / reporte.total_ingresos) * 100).toFixed(1)} %`}>
                        <div className="barra-valor" style={{ width: `${(s.ingresos / mayor) * 100}%` }} />
                      </div>
                      <span className="ayuda">{((s.ingresos / reporte.total_ingresos) * 100).toFixed(1)} %</span>
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <td colSpan={3}>Total</td>
                  <td className="num total">{dinero(reporte.total_ingresos)}</td>
                  <td />
                </tr>
              </tfoot>
            </table>
          )}
        </>
      )}
    </section>
  );
}
