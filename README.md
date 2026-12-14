# Clínica veterinaria «Huellitas» · G02

Proyecto final de **Back End** (INACAP 2026): backEnd con arquitectura hexagonal en **Django 5.2 LTS** sobre **Oracle 26ai (FreeSQL)**, API REST con **Django REST Framework** y frontend **React + Vite**.

La clínica registra a los dueños, sus mascotas y las atenciones, en las que se aplican uno o más servicios (consulta, vacuna, desparasitación). La entidad principal es **atenciones**, con los estados `agendada → realizada → pagada` y `agendada → cancelada`.

> **Estado del repositorio: Semana 5 terminada · Semana 6: frontend React + Vite en curso**

### Qué se hizo en la Semana 1

- **Modelo de datos y diccionario** de las 5 tablas en `docs/` (`modelo_datos.md`, `modelo_datos.png`, `diccionario_datos.md`).
- **Scripts Oracle:** `backEnd/sql/01_crear_tablas.sql` crea las tablas con 4 FK, 4 UNIQUE, 9 CHECK, índices por FK, clave compuesta y columna virtual en `detalle_atencion`. `02_datos_ejemplo.sql` carga datos realistas.
- **Proyecto Django** `veterinaria_project` con la app `veterinaria`, las carpetas de las capas hexagonales, `.env` y dos bases (SQLite y Oracle) con router.
- **Prueba de conexión** (`python manage.py probar_conexion`) exitosa contra FreeSQL. Evidencia en `docs/bitacora.md` y `docs/capturas/`.
- **Reparto de entidades** en `docs/reparto_tareas.md`.

### Qué se hizo en las Semanas 2 y 3

- **Capas hexagonales** de las 5 tablas: entidad y puerto en `domain/`, casos de uso en `application/`, modelo ORM y repositorio en `infrastructure/` (un archivo por tabla y capa). `domain/` y `application/` no importan Django.
- **CRUD** de dueños, mascotas y servicios, y **atenciones con su detalle** guardadas en una sola transacción, con las transiciones `agendada → realizada → pagada` y `agendada → cancelada`.
- **Reglas de negocio** en los casos de uso: R1 (una atención agendada por mascota y día), R2 (solo servicios activos y total recalculado desde el detalle) y R3 (borrado protegido de dueños y mascotas).
- **Panel de administración**, comando `crear_roles` (grupos `veterinario` y `recepcion`) y **autenticación** de la API: login, logout y `/api/auth/me/` con cookie HttpOnly y CSRF.
- **Pruebas:** 70 pruebas unitarias con repositorios falsos y los comandos `probar_servicios`, `probar_duenos_mascotas` y `probar_atenciones` contra Oracle.

### Próximas semanas

**Semana 4 · Revisión del backEnd terminado (Nota 1).**
- Demostración en vivo del backEnd (puntos 1–10 de la pauta).
- Permisos por rol en la API (`PermisosPorRol`, 403 al rol sin permiso) con su prueba.
- Tag `nota1` sobre el commit revisado.

**Semana 5 · API RESTful completa, reporte y Postman.**
- Vistas, serializers y rutas de las 5 entidades sobre los casos de uso. La atención se crea con su detalle anidado. Cada vista usa `PermisosPorRol`.
- Manejo uniforme de errores (las excepciones de negocio se responden con 400, 404 o 409 según el caso) y paginación (Javier).
- Endpoint de reporte: ingresos por servicio en un rango de fechas (Javier).
- Autenticación también con el header `Authorization: Token ...`, para usarla desde Postman (Jhon).
- Colección de Postman en `docs/`: cada integrante agrega las peticiones de sus entidades.

**Semana 6 · Frontend React + Vite.**
- Estructura: login, layout, rutas protegidas y `api.js`, que envía la cookie y el header `X-CSRFToken` (Javier; estaba asignada a Pablo y se acordó que la hiciera Javier).
- Una pantalla por entidad, a cargo de quien hizo su backEnd: atenciones con detalle y reporte (Javier), dueños y mascotas (Pablo), servicios (Jhon).
- La interfaz muestra u oculta acciones según el rol que entrega `/api/auth/me/`.

**Semana 7 · Demostración final y defensa (Nota 2).**
- Demostración del sistema completo (frontend, API y Oracle) con los dos roles.
- `docs/defensa.md` completo con las preguntas de todas las semanas.
- Bitácora al día y tag `nota2`.


## Estructura del repositorio

Estructura final del proyecto. Lo marcado con *(semana N)* todavía no existe y se agrega en esa semana.

```
huellitas/
├── backEnd/
│   ├── sql/                         01_crear_tablas.sql · 02_datos_ejemplo.sql
│   ├── veterinaria_project/         settings.py · urls.py · db_router.py
│   ├── veterinaria/
│   │   ├── domain/                  CORE: entidades puras y puertos (sin Django)
│   │   │   ├── entities/            un archivo por tabla
│   │   │   └── ports/               un contrato (ABC) por tabla
│   │   ├── application/             casos de uso (reglas R1–R3) y excepciones
│   │   ├── infrastructure/          modelos ORM (managed=False), repositorios, di.py
│   │   ├── api/                     adaptador primario: auth y permisos · vistas y serializers (semana 5)
│   │   ├── management/commands/     probar_conexion · probar_* · crear_roles
│   │   └── tests/                   pruebas unitarias y de permisos
│   ├── requirements.txt
│   └── .env.example
├── frontend/                        React + Vite: login, sesión y pantallas (ver frontend/README.md)
├── docs/                            modelo, diccionario, bitácora, reparto, defensa · postman/ (colección del Anexo B)
└── README.md
```

Regla de dependencia: las importaciones apuntan hacia el centro. `api/` e `infrastructure/` conocen a `application/` y `domain/`; `domain/` y `application/` no importan nada de Django.


## Instalación del backEnd (Windows)

1. Crear las tablas en **tu propio esquema** de FreeSQL: abrir el SQL Worksheet de freesql.com y ejecutar, en orden, `backEnd/sql/01_crear_tablas.sql` y `backEnd/sql/02_datos_ejemplo.sql`.
2. Instalar y configurar. El entorno virtual `.venv` se crea en la carpeta `huellitas` (fuera de `backEnd`); los comandos se ejecutan desde `huellitas`:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r backEnd\requirements.txt
cd backEnd
```

En Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r backEnd/requirements.txt` y `cd backEnd`.

3. Copiar la plantilla (`copy .env.example .env` en Windows, `cp .env.example .env` en Linux/macOS) y completar `backEnd/.env` con tus datos de FreeSQL (host, puerto, service name, usuario y contraseña) y una `DJANGO_SECRET_KEY`. El `.env` nunca se sube a git.

FreeSQL acepta `tcp` en el puerto 1521 (el recomendado) y `tcps` con TLS en el 2484, que algunas redes bloquean (timeout `DPY-6005`). `settings.py` usa `tcps` automáticamente para el 2484 y `tcp` para cualquier otro puerto; con `ORACLE_PROTOCOL=tcp` o `tcps` se puede forzar uno. Escribe la clave entre comillas simples (`DJANGO_SECRET_KEY='...'`), porque puede contener `#` o `$`. Para generar una clave (con el entorno activado):

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

4. Probar la conexión a Oracle (paso 11 del manual):

```powershell
python manage.py probar_conexion
```

Debe mostrar `Conexión OK`, tu usuario de FreeSQL y las 5 tablas con sus filas. Si dice `Faltan datos de Oracle en backEnd/.env`, revisa el paso 3. Si alguna tabla aparece como `NO EXISTE`, revisa el paso 1.

5. Crear las tablas internas de Django en SQLite (usuarios, permisos, sesiones):

```powershell
python manage.py migrate
python manage.py crear_roles
python manage.py createsuperuser
python manage.py runserver localhost:8000
```

`crear_roles` crea los grupos `veterinario` y `recepcion` y un usuario de prueba por rol (`veterinario1` y `recepcion1`); muestra sus contraseñas al crearlos.

**Dos bases de datos.** `default` es SQLite y guarda lo interno de Django (usuarios, grupos, permisos, tokens, admin, sesiones). `negocio` es Oracle y guarda solo las tablas de la clínica. El router `veterinaria_project/db_router.py` envía los modelos de la app `veterinaria` a Oracle y nunca deja que `migrate` toque esas tablas.


## API REST

Todas las rutas están bajo `/api/` y, salvo `csrf` y `login`, exigen sesión (401 sin ella).

La sesión se reconoce por la cookie HttpOnly `auth_token` o por el header `Authorization: Token <token>`, que permite usar la API desde Postman u otro cliente sin cookies. El login con contraseña incorrecta responde 400 con el formato común de errores.

| Método y ruta | Qué hace | Respuesta |
|---|---|---|
| `GET /api/auth/csrf/` · `POST /api/auth/login/` · `GET /api/auth/me/` · `POST /api/auth/logout/` | Sesión con cookie HttpOnly y CSRF | 200 · 200/400 · 200 · 204 |
| `GET /api/atenciones/?buscar=&estado=&mascota=&desde=&hasta=&page=&page_size=` | Listado paginado | 200 |
| `POST /api/atenciones/` | Crea la atención con sus líneas: `{"mascota_id", "fecha", "motivo", "detalles": [{"servicio_id", "cantidad"}]}` | 201 con el detalle anidado |
| `GET /api/atenciones/<id>/` | Una atención con su detalle y los nombres de la mascota y los servicios | 200 / 404 |
| `PATCH /api/atenciones/<id>/` | Cambia el estado: `{"estado": "realizada"}` | 200 / 409 |
| `DELETE /api/atenciones/<id>/` | Solo si está `agendada`; recepción no puede (403) | 204 / 409 |
| `GET /api/reportes/ingresos-por-servicio/?desde=AAAA-MM-DD&hasta=AAAA-MM-DD` | Ingresos de las atenciones **pagadas** del rango, por servicio | 200 |
| `GET /api/servicios/?buscar=&activo=&page=&page_size=` | Listado paginado; `activo=true` o `false` filtra, sin él lista todos | 200 |
| `POST /api/servicios/` | Crea el servicio: `{"codigo": "VAC-01", "nombre", "precio", "descripcion", "activo"}`; el código tiene formato `AAA-00` | 201 / 400 / 409 |
| `GET /api/servicios/<id>/` | Un servicio | 200 / 404 |
| `PUT /api/servicios/<id>/` | Reemplaza código, nombre y precio; lo que no llega (`descripcion`, `activo`) se conserva | 200 / 400 / 409 |
| `PATCH /api/servicios/<id>/` | Cambia solo los campos enviados, por ejemplo `{"precio": "13000"}` o `{"activo": false}` | 200 / 400 / 409 |
| `DELETE /api/servicios/<id>/` | Solo si no se usó en ninguna atención; recepción no puede crear, cambiar ni eliminar servicios (403) | 204 / 409 |
| `GET /api/duenos/?buscar=&comuna=&page=&page_size=` | Listado paginado; `buscar` busca en RUT, nombre y email | 200 |
| `POST /api/duenos/` | Crea el dueño: `{"rut", "nombre", "telefono", "email", "comuna"}`; el RUT se valida con el módulo 11 y se guarda como `12.345.678-5` | 201 / 400 / 409 |
| `GET /api/duenos/<id>/` | Un dueño | 200 / 404 |
| `PUT /api/duenos/<id>/` | Reemplaza los cinco datos del dueño | 200 / 400 / 404 / 409 |
| `PATCH /api/duenos/<id>/` | Cambia solo los campos enviados, por ejemplo `{"comuna": "Renca"}` | 200 / 400 / 404 / 409 |
| `DELETE /api/duenos/<id>/` | Solo si no tiene mascotas (R3); recepción ve, agrega y cambia dueños, pero no los elimina (403) | 204 / 409 |
| `GET /api/mascotas/?buscar=&dueno=&especie=&page=&page_size=` | Listado paginado; `buscar` busca en nombre y raza, `dueno` es el id del dueño y `especie` una de perro, gato, ave, conejo, reptil u otro | 200 / 400 |
| `POST /api/mascotas/` | Crea la mascota: `{"dueno_id", "nombre", "especie", "sexo", "raza", "fecha_nacimiento"}`; raza y fecha son opcionales, el sexo es `M` o `H` y el nombre no se repite para el mismo dueño | 201 / 400 / 404 / 409 |
| `GET /api/mascotas/<id>/` | Una mascota | 200 / 404 |
| `PUT /api/mascotas/<id>/` | Reemplaza nombre, especie, sexo y dueño; lo que no llega (`raza`, `fecha_nacimiento`) se conserva | 200 / 400 / 404 / 409 |
| `PATCH /api/mascotas/<id>/` | Cambia solo los campos enviados, por ejemplo `{"dueno_id": 2}` para traspasarla | 200 / 400 / 404 / 409 |
| `DELETE /api/mascotas/<id>/` | Solo si no tiene atenciones (R3); recepción no puede eliminar (403) | 204 / 409 |
**Errores.** Todos responden con el mismo JSON (`api/errores.py`):

```json
{"mensaje": "La mascota 1 ya tiene una atención agendada el 05-12-2026.", "campo": "fecha", "errores": {}}
```

Datos inválidos → 400 (con `errores` por campo, por ejemplo `detalles[0].cantidad`), sin sesión → 401, sin permiso → 403, no existe → 404, duplicado, en uso o regla incumplida → 409. Cada excepción de negocio responde según la clase de la que hereda (`NoEncontrado`, `DatoInvalido`, `Duplicado`, `EnUso`, `ReglaIncumplida`, `TransicionInvalida`).

**Paginación.** `?page=2` con `PAGE_SIZE` resultados (10, en `settings.py`); el cliente puede pedir otro tamaño con `?page_size=5` (máximo 100). La respuesta es `{"count", "next", "previous", "results"}`.

**Colección de Postman.** `docs/postman/huellitas.postman_collection.json` (Anexo B). Importarla en Postman (*Import*) y ejecutarla completa con el *Collection Runner*, con el servidor en `localhost:8000`, los datos de ejemplo cargados y los usuarios de `crear_roles` con la contraseña de la variable `clave`. Cada petición trae un test con el código esperado. Cada integrante agrega una carpeta con las peticiones de sus entidades, entre «0 · Sesión» y «9 · Cerrar sesión». Al ejecutarla queda una atención `cancelada` de prueba por cada corrida (una atención cancelada no se puede eliminar). Antes de la primera ejecución: `python manage.py migrate`, `python manage.py crear_roles` y cambiar la contraseña de `veterinario1` y `recepcion1` a la de la variable `clave` con `python manage.py changepassword <usuario>`, porque `crear_roles` las crea al azar. Si se ejecuta solo una carpeta, correr antes «9 · Cerrar sesión»: Postman guarda la cookie del login anterior y «Listar atenciones sin sesión» respondería 200 en vez de 401. La carpeta «Servicios» crea su propio servicio con un código al azar y lo elimina al final; busca `CON-01`, que está en atenciones de los datos de ejemplo, para probar el borrado protegido, y prueba el header `Authorization: Token`. La carpeta «Dueños y mascotas (Pablo)» crea su propio dueño y su propia mascota y los elimina al final; usa a Rocky, de los datos de ejemplo, para probar el borrado protegido.

**Para agregar las vistas de una entidad** (como en `api/views_atenciones.py`):
1. En `api/serializers_<entidad>.py`, un serializer de entrada y uno de salida (sin `ModelSerializer`) y uno de filtros para el listado.
2. En `api/views_<entidad>.py`, vistas `APIView` con `permission_classes = [PermisosPorRol]` y `queryset = <Modelo>.objects.none()`. Las vistas llaman a los casos de uso de `infrastructure/di.py` y no atrapan excepciones: `errores.py` las traduce.
3. El listado responde con `paginar(request, self, elementos, SalidaSerializer)`.
4. Las rutas van en `api/urls.py`, en plural y sin verbos.


## Avance semanal

| Semana | Contenido | Estado |
|---|---|---|
| 1 | Diseño, base de datos Oracle y conexión | ✅ Listo |
| 2 | Capas hexagonales de las entidades maestras | ✅ Listo |
| 3 | Entidad principal, reglas R1–R3, admin, roles y autenticación | ✅ Listo |
| 4 | Revisión del backEnd terminado (Nota 1) · tag `nota1` | En curso |
| 5 | API RESTful completa, reporte y Postman | ✅ Listo |
| 6 | Frontend React + Vite | En curso |
| 7 | Demostración final y defensa (Nota 2) · tag `nota2` | Pendiente |


## Uso de IA

Se usó un asistente de IA para apoyar la escritura del código y de la documentación. Lo que se le preguntó y lo que el grupo cambió quedan registrados en `docs/bitacora.md` (sección 12 del enunciado).