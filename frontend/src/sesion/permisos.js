/*
 * Qué puede hacer cada rol, igual que el comando crear_roles del backEnd.
 * Solo sirve para no mostrar botones de acciones no permitidas: la seguridad
 * la sigue haciendo el backEnd, que responde 403.
 */
const RECEPCION = {
  atenciones: ["ver", "crear", "cambiar"], // agenda y cobra; no elimina
  duenos: ["ver", "crear", "cambiar"],
  mascotas: ["ver", "crear", "cambiar"],
  servicios: ["ver"], // no cambia precios
  reportes: ["ver"],
};

export const NOMBRE_ROL = {
  superusuario: "Superusuario",
  veterinario: "Veterinario",
  recepcion: "Recepción",
};

/** puede(usuario, "eliminar", "atenciones") */
export function puede(usuario, accion, recurso) {
  if (!usuario) return false;
  if (usuario.is_superuser || usuario.rol === "veterinario") return true;
  if (usuario.rol === "recepcion") return (RECEPCION[recurso] || []).includes(accion);
  return false; // sin rol: el backEnd responde 403 a todo
}
