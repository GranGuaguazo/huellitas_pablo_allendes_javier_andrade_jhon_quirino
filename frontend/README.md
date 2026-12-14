# Frontend · Clínica veterinaria «Huellitas»

React 19 + Vite 8 + React Router 7. Consume la API de `backEnd/` con cookies: el token nunca se guarda en `localStorage`.

## Instalación

Requisitos: **Node.js 20.19 o superior** (con npm) y el backEnd corriendo en `http://localhost:8000`.

```bash
cd frontend
npm install
cp .env.example .env      # Windows: copy .env.example .env
npm run dev
```

Abrir **`http://localhost:5173`** (con `localhost`, no `127.0.0.1`: el backEnd solo acepta ese origen en CORS y CSRF, y así las cookies son del mismo sitio). Ingresar con un usuario de `crear_roles` (`veterinario1` o `recepcion1`).

| Variable (`.env`) | Valor |
|---|---|
| `VITE_API_URL` | URL de la API, por defecto `http://localhost:8000/api` |

`npm run build` genera la versión de producción en `dist/`.

## Cómo llega el token al backEnd

1. Al iniciar sesión, el backEnd responde con la cookie **`auth_token` HttpOnly**: JavaScript no la puede leer, así que un script malicioso (XSS) no puede robar el token.
2. `src/api.js` hace cada `fetch` con `credentials: "include"`, y el **navegador** adjunta la cookie solo.
3. En POST, PUT, PATCH y DELETE, `api.js` lee la cookie `csrftoken` (esa sí es legible) y la envía en el header **`X-CSRFToken`**. Otro sitio no puede leer esa cookie, así que no puede falsificar el header (CSRF).
4. Al recargar la página, `SesionContext` llama a `GET /api/auth/me/`: si la cookie sigue vigente, la sesión se recupera con el nombre y el rol.

Para verlo: herramientas del navegador → **Red** → una petición a `/api/` → encabezados: `Cookie: auth_token=…; csrftoken=…` y `X-CSRFToken: …`. Una petición rechazada (por ejemplo, recepción eliminando una atención) aparece con **403** y su respuesta JSON `{"mensaje", "campo", "errores"}`.

## Estructura

```
src/
├── api.js                 cliente de la API: cookies, CSRF y errores (ApiError)
├── sesion/
│   ├── SesionContext.jsx  usuario, login, logout y recuperación con /auth/me/
│   └── permisos.js        qué puede hacer cada rol (igual que crear_roles)
├── componentes/           Layout (menú, usuario y rol), RutaProtegida, Mensaje,
│                          ErrorCampo, Paginacion, Cargando, EstadoAtencion, EstadoServicio
├── paginas/
│   ├── Login.jsx · Inicio.jsx
│   ├── atenciones/        listado, nueva (con líneas de detalle) y detalle (cambio de estado)
│   ├── duenos/            listado con búsqueda y comuna, crear, editar y eliminar; la ficha muestra sus mascotas
│   ├── mascotas/          listado con búsqueda, especie y dueño, crear, editar y eliminar; la ficha muestra sus atenciones
│   ├── servicios/         listado con búsqueda y filtro, crear, editar, suspender y eliminar
│   └── reportes/          ingresos por servicio
├── formato.js             pesos chilenos, fechas y nombres de estados
├── estilos.css
├── App.jsx                rutas
└── main.jsx
```

- **Rutas protegidas:** todo lo que está dentro de `<RutaProtegida>` en `App.jsx` exige sesión; sin ella redirige a `/login` y, al ingresar, vuelve a la página pedida.
- **Errores:** `api()` lanza un `ApiError` con `message`, `status`, `campo` y `errores`. `<ErrorCampo error={error} campo="motivo" />` muestra el mensaje del backEnd bajo el campo que falló; los errores sin campo van en `<Mensaje tipo="error">`.
- **Roles:** `puede("eliminar", "atenciones")` oculta los botones de acciones no permitidas. Solo es comodidad: la seguridad la hace el backEnd (403).

## Agregar la pantalla de una entidad

1. Crear `src/paginas/<entidad>/` con el listado (búsqueda, filtro y `<Paginacion>`), el formulario de crear y editar y la eliminación con confirmación. Usar `AtencionesLista.jsx` como modelo.
2. Agregar las rutas en `App.jsx`, dentro de `<RutaProtegida>`, y la opción del menú en `componentes/Layout.jsx` (`MENU`).
3. Si cambian los permisos de un rol, actualizar `sesion/permisos.js` para que coincida con `crear_roles`.

Las pantallas de **dueños y mascotas** están en `src/paginas/duenos/` y `src/paginas/mascotas/`, y **servicios** en `src/paginas/servicios/`. El formulario de nueva atención ya usa `GET /api/mascotas/` para elegir la mascota; si esa API no respondiera (404), pide el número de la mascota.
