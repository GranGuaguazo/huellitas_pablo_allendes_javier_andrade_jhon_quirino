import { errorDe } from "../api.js";

/** Mensaje del backEnd bajo el campo que falló (400 o 409 con «campo»). */
export default function ErrorCampo({ error, campo }) {
  const mensaje = errorDe(error, campo);
  return mensaje ? <p className="error-campo">{mensaje}</p> : null;
}
