const PESOS = new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });
const FECHA_HORA = new Intl.DateTimeFormat("es-CL", { dateStyle: "medium", timeStyle: "short" });

export const dinero = (valor) => PESOS.format(Number(valor) || 0);
export const fechaHora = (iso) => (iso ? FECHA_HORA.format(new Date(iso)) : "—");

/** Fecha local AAAA-MM-DD (para inputs type="date") */
export function fechaISO(fecha = new Date()) {
  const local = new Date(fecha.getTime() - fecha.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

export const ESTADOS = {
  agendada: "Agendada",
  realizada: "Realizada",
  pagada: "Pagada",
  cancelada: "Cancelada",
};
