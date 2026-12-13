import { ESTADOS } from "../formato.js";

export default function EstadoAtencion({ estado }) {
  return <span className={`estado estado-${estado}`}>{ESTADOS[estado] || estado}</span>;
}
