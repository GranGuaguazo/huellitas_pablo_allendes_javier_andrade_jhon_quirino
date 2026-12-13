/*
 * Cliente de la API. Todas las pantallas llaman a la API por aquí.
 *
 * Sesión: el token viaja en la cookie HttpOnly «auth_token». JavaScript no
 * puede leerla ni guardarla (nada en localStorage): con credentials:"include"
 * el navegador la envía solo en cada petición.
 *
 * CSRF: la cookie «csrftoken» sí se puede leer. En POST, PUT, PATCH y DELETE
 * su valor va en el header X-CSRFToken; si aún no existe, se pide antes a
 * /auth/csrf/.
 *
 * Errores: el backEnd responde siempre {mensaje, campo, errores}. Aquí se
 * convierten en un ApiError que las pantallas muestran junto al formulario.
 */
const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000/api").replace(/\/$/, "");

const METODOS_SEGUROS = ["GET", "HEAD", "OPTIONS"];

export class ApiError extends Error {
  constructor(status, datos) {
    super(datos?.mensaje || `Error ${status} del servidor.`);
    this.status = status;
    this.campo = datos?.campo ?? null;
    this.errores = datos?.errores ?? {};
  }
}

function leerCookie(nombre) {
  const encontrada = document.cookie.match(new RegExp(`(?:^|; )${nombre}=([^;]*)`));
  return encontrada ? decodeURIComponent(encontrada[1]) : null;
}

async function tokenCsrf() {
  if (!leerCookie("csrftoken")) {
    await fetch(`${API_URL}/auth/csrf/`, { credentials: "include" });
  }
  return leerCookie("csrftoken");
}

// La sesión avisa aquí qué hacer si el backEnd responde 401 (sesión vencida)
let alPerderSesion = null;
export function registrarSesionPerdida(funcion) {
  alPerderSesion = funcion;
}

/**
 * api("/atenciones/", { params: { page: 2 } })
 * api("/atenciones/", { method: "POST", body: {...} })
 */
export async function api(ruta, { method = "GET", body, params } = {}) {
  const url = new URL(API_URL + ruta);
  Object.entries(params || {}).forEach(([clave, valor]) => {
    if (valor !== undefined && valor !== null && valor !== "") url.searchParams.set(clave, valor);
  });

  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (!METODOS_SEGUROS.includes(method)) headers["X-CSRFToken"] = await tokenCsrf();

  let respuesta;
  try {
    respuesta = await fetch(url, {
      method,
      headers,
      credentials: "include", // envía las cookies auth_token y csrftoken
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, { mensaje: "No se pudo conectar con el servidor. ¿Está corriendo el backEnd?" });
  }

  if (respuesta.status === 204) return null;
  const datos = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    if (respuesta.status === 401 && ruta !== "/auth/me/" && alPerderSesion) alPerderSesion();
    throw new ApiError(respuesta.status, datos);
  }
  return datos;
}

/** Mensaje de error para un campo: el campo principal del error o su lista en «errores». */
export function errorDe(error, campo) {
  if (!error) return null;
  if (error.campo === campo) return error.message;
  const lista = error.errores?.[campo];
  return Array.isArray(lista) && typeof lista[0] === "string" ? lista[0] : null;
}
