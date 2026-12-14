/** Etiqueta de un servicio: activo o suspendido (R2: uno suspendido no se agrega a atenciones nuevas). */
export default function EstadoServicio({ activo }) {
  return activo ? (
    <span className="estado estado-activo">Activo</span>
  ) : (
    <span className="estado estado-inactivo">Suspendido</span>
  );
}
