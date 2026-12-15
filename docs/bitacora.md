# Bitácora del proyecto · G02 «Huellitas»

Una entrada por semana y por integrante: qué hizo, en qué archivos, qué problema tuvo y cómo lo resolvió, y qué hará la semana siguiente. **Debe coincidir con los commits** de cada uno.

## Semana 1 · Diseño, base de datos y conexión

### Javier Andrade

- **Qué hizo:** modelo entidad-relación y diccionario de datos de atenciones y detalle_atencion; clave compuesta y columna virtual `subtotal`.
- **Archivos:** `docs/modelo_datos.md`, `docs/modelo_datos.mmd`, `docs/diccionario_datos.md`, `backEnd/sql/01_crear_tablas.sql` (atenciones, detalle_atencion).
- **Problema y solución:**
    1. `probar_conexion` fallaba con `DPY-4011: the database or network closed the connection`. FreeSQL exige TLS en el puerto 2484 y el DSN se armaba sin protocolo (TCP sin cifrar). Se agregó `ORACLE_PROTOCOL` en `settings.py`: usa `tcps` automáticamente para el puerto 2484.
    2. Con el `.env` vacío el error era `DPY-3001: bequeath is only supported in thick mode`, que no explica nada. `probar_conexion` ahora revisa antes de conectar que estén las variables `ORACLE_*` e indica cuáles faltan.
    3. `01_crear_tablas.sql` fallaba al crear `detalle_atencion` con `ORA-02264: name already used by an existing constraint`: mi esquema tiene la tabla `DETALLE_VENTA` de otro ramo, que ya usa `ck_detalle_cantidad`. Los CHECK de detalle se renombraron a `ck_detatencion_cantidad` y `ck_detatencion_precio` (también en el diccionario de datos).
- **Archivos (correcciones a la configuración, hechas al probar la conexión en mi esquema):** `backEnd/veterinaria_project/settings.py`, `backEnd/veterinaria/management/commands/probar_conexion.py`, `backEnd/sql/01_crear_tablas.sql`, `backEnd/.env.example`, `docs/diccionario_datos.md`, `README.md`.
- **Próxima semana:** entidades de dominio y puertos de atenciones y detalle.
- **Uso de IA:** Se usó Claude Code para instalar el entorno virtual, ejecutar los pasos del README y diagnosticar los tres errores anteriores. La IA propuso las correcciones; se comprobaron ejecutando `probar_conexion` contra FreeSQL hasta obtener las 5 tablas con datos.

### Pablo Allendes

- **Qué hizo:** tablas duenos y mascotas con sus restricciones; datos de ejemplo realistas con RUT válidos.
- **Archivos:** `backEnd/sql/01_crear_tablas.sql` (duenos, mascotas), `backEnd/sql/02_datos_ejemplo.sql`.
- **Problema y solución:** el diseño debía permitir registrar a cada dueño con sus mascotas sin datos repetidos ni inconsistentes. Se resolvió con restricciones nombradas en Oracle: `uq_duenos_rut` y `uq_duenos_email` (un dueño no se repite), `ck_duenos_email` (el email lleva `@`), `fk_mascotas_dueno` con índice `idx_mascotas_dueno` (toda mascota pertenece a un dueño existente), `ck_mascotas_especie` y `ck_mascotas_sexo` (solo valores permitidos). Los datos de ejemplo usan RUT válidos (dígito verificador correcto).
- **Próxima semana:** capas completas de dueños y mascotas.
- **Uso de IA:** No se uso la IA.

### Jhon Quirino

- **Qué hizo:** tabla servicios; proyecto Django, entorno virtual, `.env`, `settings.py` con dos bases (SQLite + Oracle), router y comando `probar_conexion` (paso 11). Repositorio con `.gitignore` y `.env.example`.
- **Archivos:** `backEnd/veterinaria_project/settings.py`, `db_router.py`, `veterinaria/management/commands/probar_conexion.py`, `.gitignore`, `backEnd/.env.example`.
- **Problema y solución:**
    1. En mi esquema solo existía la tabla `SERVICIOS`, así que `probar_conexion` iba a marcar las otras cuatro como `NO EXISTE`. Se ejecutaron completos `01_crear_tablas.sql` y `02_datos_ejemplo.sql` en mi esquema, como script y no sentencia por sentencia. Quedaron las 5 tablas con 6, 6, 7, 5 y 8 filas.
    2. `probar_conexion` fallaba con `RuntimeError: Falta DJANGO_SECRET_KEY en el archivo .env`. El `.env` existía y estaba en `backEnd/`, pero usaba otros nombres de variables (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` y un único `ORACLE_DSN`) que `settings.py` no lee. Se renombraron a `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` y `DJANGO_ALLOWED_HOSTS`, y el DSN se separó en `ORACLE_HOST`, `ORACLE_PORT` y `ORACLE_SERVICE`, siguiendo `.env.example`. Se verificó que `.env` esté en `.gitignore`.
    3. `git push` fue rechazado porque mi rama estaba un commit atrasada respecto de `origin/main` (un compañero había subido cambios). Se hizo `git pull` antes de volver a subir, para no pisar su trabajo en `docs/bitacora.md`.
- **Próxima semana:** capas completas de servicios (entidad y puerto en `domain/`, casos de uso en `application/`, modelo ORM y repositorio en `infrastructure/`).
- **Uso de IA:** Se usó Claude (chat) para entender los errores de `probar_conexion` y de git, y para ordenar los pasos de entrega. La IA detectó que los nombres de las variables del `.env` no coincidían con los de `.env.example`; la corrección se comprobó ejecutando `probar_conexion` hasta obtener `Conexión OK` y las 5 tablas con datos.

- **Evidencia de conexión:** salida de `python manage.py probar_conexion` de cada integrante.

    Javier Andrade (15-11-2026):

    ```
    Conexión OK
      Usuario (esquema): JAVIER_ANDRADE09_SCHEMA_Z9S5W
      Base de datos:     FREESQLPRD_SCHEMA_PDB01
      Hora UTC Oracle:   2026-11-15 23:58:15
      DUENOS             6 filas
      MASCOTAS           6 filas
      SERVICIOS          7 filas
      ATENCIONES         5 filas
      DETALLE_ATENCION   8 filas
    ```

    Captura: `docs/capturas/evidencia_tablas_javier.png` (`user_tables` con las 5 tablas en mi esquema de FreeSQL).

    Pablo Allendes: _(16-11-2026)_

    ```
    Conexión OK
      Usuario (esquema): PABLO_ALLENDES07_SCHEMA_38WPO
      Base de datos:     FREESQLPRD_SCHEMA_PDB01
      Hora UTC Oracle:   2026-11-16 12:32:43
      DUENOS             6 filas
      MASCOTAS           6 filas
      SERVICIOS          7 filas
      ATENCIONES         5 filas
      DETALLE_ATENCION   8 filas
    ```

    Captura: `docs/capturas/evidencia_tablas_pablo.png` (`user_tables` con las 5 tablas en su esquema de FreeSQL).

    Jhon Quirino: _(16-11-2026)_

    ```
    Conexión OK
      Usuario (esquema): JHONQUIRINO14_SCHEMA_II2RP
      Base de datos:     FREESQLPRD_SCHEMA_PDB01
      Hora UTC Oracle:   2026-11-16 02:20:12
      DUENOS             6 filas
      MASCOTAS           6 filas
      SERVICIOS          7 filas
      ATENCIONES         5 filas
      DETALLE_ATENCION   8 filas
    ```

    Capturas: `docs/capturas/evidencia_conexion_jhon.png` (salida de `probar_conexion`), `docs/capturas/evidencia_tablas_jhon.png` (`user_tables` con las 5 tablas) y `docs/capturas/evidencia_filas_jhon.png` (filas por tabla).

- **Problema y solución:**
- **Próxima semana:** capas completas de servicios.
- **Uso de IA:**

## Semana 2 · Capas hexagonales de las entidades maestras

### Javier Andrade

- **Qué hizo:** capas de dominio e infraestructura de la entidad principal `atenciones` y de su detalle `detalle_atencion`: entidades puras con los estados y transiciones permitidas, puertos (ABC) con las operaciones del negocio y las consultas propias (R1 y borrados protegidos), excepciones de negocio base del proyecto y las de atenciones, modelos `managed = False` (clave compuesta y columna virtual), repositorios Oracle con la creación de cabecera + detalle en una sola transacción, contenedor de dependencias `di.py` y casos de uso de consulta (`ListarAtenciones`, `ObtenerAtencion`).
- **Archivos:** `veterinaria/domain/entities/atencion.py`, `domain/entities/detalle_atencion.py`, `domain/ports/atencion_repository.py`, `domain/ports/detalle_atencion_repository.py`, `application/exceptions.py`, `application/use_cases/atenciones.py`, `infrastructure/models/atencion.py`, `infrastructure/models/detalle_atencion.py`, `infrastructure/models/__init__.py`, `infrastructure/repositories/atencion_repository.py`, `infrastructure/repositories/detalle_atencion_repository.py`, `infrastructure/di.py`, `veterinaria/models.py`.
- **Problema y solución:**
    1. `subtotal` es una columna `VIRTUAL` de Oracle: si Django la incluye en el `INSERT`, Oracle responde `ORA-54013`. Se declaró como `GeneratedField(db_persist=False)`, que Django nunca escribe y lee después de insertar.
    2. La clave primaria de `detalle_atencion` es compuesta. Se usó `CompositePrimaryKey("atencion_id", "servicio_id")`, disponible desde Django 5.2.
    3. R1 habla de «el mismo día», pero Oracle guarda las fechas en UTC: una atención a las 22:00 de Chile queda guardada al día siguiente. `existe_agendada_mismo_dia` arma el rango 00:00–24:00 en hora de Chile y Django lo convierte a UTC al consultar.
    4. Los modelos de `mascotas` y `servicios` (Pablo y Jhon) todavía no existen, así que `mascota_id` y `servicio_id` se declararon como enteros. Cuando se suban esos modelos se cambian a `ForeignKey(db_column=...)`; el atributo `mascota_id` / `servicio_id` se mantiene y el repositorio no cambia.
- **Prueba:** desde `manage.py shell` contra mi esquema: listar (con filtros por estado y texto), obtener (y el error `AtencionNoEncontrada` con un id inexistente), crear una atención con dos líneas, cambiar su estado y eliminarla, todo dentro de una transacción que se revirtió al final para no dejar datos de prueba. El `subtotal` lo devolvió Oracle y coincidió con `calcular_total()`.
- **Para mis compañeros:** `AtencionRepository.existe_con_mascota()` (R3, borrado protegido de mascotas) y `DetalleAtencionRepository.existe_con_servicio()` (borrado protegido de servicios) ya están listos. En `application/exceptions.py` y `infrastructure/di.py` hay una sección para cada uno.
- **Próxima semana:** casos de uso `CrearAtencion` (con R1 y R2: solo servicios activos y total recalculado desde el detalle), `CambiarEstadoAtencion` (solo transiciones permitidas) y `EliminarAtencion` (solo `agendada`); cambiar `mascota_id` y `servicio_id` a `ForeignKey`.
- **Uso de IA:** se usó Claude Code para generar las capas de atenciones a partir del diccionario de datos y para probarlas contra FreeSQL.

### Pablo Allendes

- **Qué hizo:** capas completas de `duenos` y `mascotas`: entidades puras (con los valores permitidos de especie y sexo), puertos (ABC) con consultas por RUT, email y por (dueño, nombre) para el control de duplicados, excepciones de negocio, casos de uso (listar, obtener, crear, actualizar y eliminar de cada entidad) con RUT validado por módulo 11, email válido y único, nombre de mascota único por dueño, fecha de nacimiento no futura y la regla R3 (borrado protegido), modelos `managed = False` (`MascotaModel` con `ForeignKey` a `DuenoModel`), repositorios Oracle, mi sección de `di.py` y el comando `probar_duenos_mascotas`. Pruebas de los casos de uso con repositorios falsos en memoria.
- **Archivos:** `veterinaria/domain/entities/dueno.py`, `domain/entities/mascota.py`, `domain/ports/dueno_repository.py`, `domain/ports/mascota_repository.py`, `application/exceptions.py` (sección Dueños y mascotas), `application/use_cases/duenos.py`, `application/use_cases/mascotas.py`, `infrastructure/models/dueno.py`, `infrastructure/models/mascota.py`, `infrastructure/models/__init__.py`, `infrastructure/repositories/dueno_repository.py`, `infrastructure/repositories/mascota_repository.py`, `infrastructure/di.py`, `management/commands/probar_duenos_mascotas.py`, `tests/test_duenos_mascotas.py`.
- **Problema y solución:**
    1. Para probar contra Oracle solo existía `.env.example` con los valores vacíos y no tenía mi `.env`. Se copió a `backEnd/.env`, se completaron `ORACLE_SERVICE`, `ORACLE_USER` y `ORACLE_PASSWORD` con los datos del panel de FreeSQL (puerto 2484, `ORACLE_PROTOCOL` vacío para que use `tcps`) y se verificó que `.env` no se suba a git.
    2. La `DJANGO_SECRET_KEY` se genera con Django, así que hubo que activar primero el entorno virtual `.venv` (que está en la carpeta `huellitas`, fuera de `backEnd`) con `.venv\Scripts\activate`.
    3. `probar_conexion` dio `Conexión OK`, pero mis cinco tablas estaban con 0 filas, así que la prueba no tenía datos (por ejemplo, Rocky para comprobar el borrado protegido). Se ejecutó `02_datos_ejemplo.sql` completo, como script y una sola vez, en mi esquema de FreeSQL.
- **Decisiones de diseño:**
    1. `EliminarDueno` recibe también el repositorio de mascotas y usa `existe_con_dueno()`: un dueño con mascotas no se elimina (R3).
    2. `EliminarMascota` recibe el repositorio de atenciones y usa `existe_con_mascota()` de Javier: una mascota con atenciones no se elimina (R3).
    3. `ActualizarDueno` y `ActualizarMascota` solo tratan RUT, email o nombre como duplicado si pertenecen a **otro** registro, así se puede guardar un registro con sus propios datos.
    4. El RUT se normaliza al formato `12.345.678-5` antes de guardar, para que `uq_duenos_rut` funcione igual sin importar cómo lo escriba el usuario.
- **Prueba:** `python -m unittest veterinaria.tests.test_duenos_mascotas -v` (33 pruebas, sin Django ni Oracle) y `python manage.py probar_duenos_mascotas` contra mi esquema de FreeSQL: crear, obtener, listar con filtros, actualizar, RUT y email duplicados, RUT y email inválidos, nombre de mascota repetido para el mismo dueño, dueño inexistente, especie y sexo inválidos, fecha de nacimiento futura, no encontrado, borrado protegido (un dueño con mascotas y Rocky, que tiene atenciones) y eliminar registros libres; todo dentro de una transacción que se revirtió. Captura: `docs/capturas/evidencia_duenos_mascotas_pablo.png`.
- **Para mis compañeros:** `MascotaModel` ya existe, así que Javier puede cambiar `mascota_id` de `AtencionModel` a `ForeignKey(MascotaModel, db_column="mascota_id")`, y `ObtenerMascota` sirve para validar que la mascota exista al crear una atención.
- **Próxima semana:** panel de administración, `crear_roles` y estructura del frontend.
- **Uso de IA:** se usó Claude (chat) para generar el código de pruebas de dueños y mascotas en `backEnd/veterinaria/managament/commands/probar_duenos_mascotas.py`.

### Jhon Quirino

- **Qué hizo:** capas completas de la entidad `servicios`: entidad pura, puerto (ABC) con consultas por código y por nombre para el control de duplicados, excepciones de negocio, casos de uso (listar, obtener, crear, actualizar y eliminar) con validación del código `AAA-00`, precio ≥ 0, duplicados y borrado protegido, modelo `managed = False`, repositorio Oracle y contenedor de dependencias. Pruebas de los casos de uso con repositorios falsos en memoria y comando `probar_servicios` contra Oracle.
- **Archivos:** `veterinaria/domain/entities/servicio.py`, `domain/ports/servicio_repository.py`, `application/exceptions.py` (sección Servicios), `application/use_cases/servicios.py`, `infrastructure/models/servicio.py`, `infrastructure/models/__init__.py`, `infrastructure/repositories/servicio_repository.py`, `infrastructure/di.py`, `management/commands/probar_servicios.py`, `tests/__init__.py`, `tests/test_servicios.py`.
- **Problema y solución:**
    1. Al crear `servicio.py` y `servicio_repository.py` en el lugar equivocado (carpetas `docs` y `domain`, y con el nombre en plural), Python respondía `ModuleNotFoundError`. Se movieron a `domain/entities` y `domain/ports` con el nombre exacto y se verificó con un `python -c` de importación.
    2. Al probar el repositorio con el archivo todavía vacío, Python respondía `ImportError: cannot import name 'OracleServicioRepository'`. Se pegó el código, se guardó y la comprobación pasó.
- **Decisiones de diseño:**
    1. `ActualizarServicio` solo trata el código o el nombre como duplicado si pertenecen a **otro** servicio; así se puede guardar un servicio con su propio código.
    2. `EliminarServicio` recibe también el repositorio de detalle de atenciones y usa `existe_con_servicio()` (de Javier): un servicio usado en una atención no se elimina, se desactiva (`activo = 0`), que es la base de la regla R2.
- **Prueba:** `python -m unittest veterinaria.tests.test_servicios -v` (14 pruebas, sin Django ni Oracle) y `python manage.py probar_servicios` contra mi esquema de FreeSQL: crear, obtener, listar con filtros, actualizar, duplicados, código inválido, precio negativo, no encontrado, borrado protegido (CON-01 está en atenciones) y eliminar uno libre; todo dentro de una transacción que se revirtió. Capturas: `docs/capturas/evidencia_servicios_oracle_jhon.png` y `docs/capturas/evidencia_pruebas_servicios_jhon.png`; `docs/capturas/evidencia_servicios_rollback_jhon.png` muestra que después de la prueba `SELECT COUNT(*) FROM servicios` sigue dando 7, es decir, la transacción se revirtió.
- **Para mis compañeros:** `ServicioModel` ya existe, así que Javier puede cambiar `servicio_id` a `ForeignKey(db_column="servicio_id")`, y `ObtenerServicio` sirve para validar en R2 que el servicio esté activo.
- **Próxima semana:** autenticación de la API (login, logout, `/api/auth/me/` con cookie HttpOnly y CSRF).
- **Uso de IA:** se usó Claude (chat) para generar el código de servicios capa por capa y para diagnosticar los errores de ruta. Cada capa se comprobó con comandos en la terminal, con las 14 pruebas unitarias y con la prueba real contra Oracle.

## Semana 3 · Entidad principal, reglas de negocio y seguridad

### Javier Andrade

- **Qué hizo:** casos de uso de escritura de la entidad principal: `CrearAtencion` (atención + líneas de detalle en una sola transacción, con R1 y R2), `CambiarEstadoAtencion` (solo transiciones permitidas: `agendada → realizada → pagada` y `agendada → cancelada`) y `EliminarAtencion` (solo en `agendada`). `mascota_id` y `servicio_id` pasaron a `ForeignKey` hacia `MascotaModel` y `ServicioModel`, y la atención ahora se devuelve con el nombre de la mascota y de cada servicio. Pruebas unitarias con repositorios falsos y comando `probar_atenciones` contra Oracle.
- **Archivos:** `veterinaria/application/use_cases/atenciones.py`, `application/exceptions.py` (sección Atenciones), `domain/entities/atencion.py`, `domain/entities/detalle_atencion.py`, `domain/ports/atencion_repository.py`, `infrastructure/models/atencion.py`, `infrastructure/models/detalle_atencion.py`, `infrastructure/repositories/atencion_repository.py`, `infrastructure/repositories/detalle_atencion_repository.py`, `infrastructure/di.py`, `management/commands/probar_atenciones.py`, `tests/test_atenciones.py`.
- **Reglas en los casos de uso:**
    - **R1** `CrearAtencion` consulta `existe_agendada_mismo_dia()` antes de guardar. Una atención cancelada ya no bloquea el día.
    - **R2** cada línea se valida contra el catálogo: el servicio debe existir y estar activo. El `precio_unitario` se toma del servicio (si el cliente lo envía, se ignora) y el total se calcula con `calcular_total()` al crear y se vuelve a calcular en cada cambio de estado.
    - Otras validaciones: mascota existente, motivo obligatorio de hasta 200 caracteres, al menos una línea, servicio no repetido (clave compuesta) y cantidad entera entre 1 y 99999.
- **Problema y solución:**
    1. El puerto recibía `dia: date` para R1, así que el caso de uso tenía que calcular «el día en Chile» y para eso necesitaba conocer zonas horarias, que es tarea de la infraestructura. Ahora el puerto recibe la fecha completa y el repositorio la pasa a hora de Chile con `timezone.localtime`. Se probó con una atención a las 22:30 de Chile, que Oracle guarda a la 01:30 UTC del día siguiente: R1 la detecta igual.
    2. Al pasar a `ForeignKey`, cada línea consultaba su servicio por separado (N+1 consultas). Se usó `select_related("mascota")` y un `Prefetch` de los detalles con `select_related("servicio")`.
- **Prueba:** `python -m unittest veterinaria.tests.test_atenciones -v` (23 pruebas, sin Django ni Oracle; junto con las de mis compañeros son 70 y todas pasan) y `python manage.py probar_atenciones` contra mi esquema de FreeSQL: crear con dos líneas (total 42.000 = 18.000 + 2 × 12.000), R1 fallando y permitido con otra mascota, R2 con ECO-01 inactivo, sin detalle, servicio repetido, mascota inexistente, transiciones permitidas y no permitidas, eliminar una realizada (falla) y una agendada (OK); todo dentro de una transacción que se revirtió (27-11-2026). Captura: `docs/capturas/evidencia_atenciones_javier.png`.
- **Para mis compañeros:** en `di.py` están listos `crear_atencion`, `cambiar_estado_atencion` y `eliminar_atencion` para las vistas. `AtencionModel.mascota` y `DetalleAtencionModel.servicio` ya son `ForeignKey`, así que en el admin se pueden usar `list_display = ("mascota", ...)` y `search_fields = ("mascota__nombre",)`.
- **Próxima semana:** revisión de la Nota 1; después, serializers de entrada y salida de atenciones (detalle anidado), manejo uniforme de errores y paginación, y el endpoint de reporte (ingresos por servicio en un rango de fechas).
- **Uso de IA:** se le pidió a Claude Code implementar mi parte de la semana 3 a partir del enunciado y de mi plan de la semana 2. Generó los casos de uso, las pruebas y el comando `probar_atenciones`, y los ejecutó contra FreeSQL. El cambio del puerto de R1 (recibir la fecha completa en vez del día) lo propuso la IA. También se le pidió revisar qué debía completar yo en la bitácora: indicó agregar la captura de evidencia y precisar este punto. No se modificó a mano el código generado; se comprobó ejecutando las pruebas y `probar_atenciones` en mi esquema.

### Pablo Allendes

* **Qué hizo:** panel de administración de Django (`admin.py`) con las 5 entidades de la clínica, y el comando `crear\\\_roles` que crea los grupos `veterinario` y `recepcion` con sus permisos y un usuario de prueba por rol.
* **Archivos:** `veterinaria/admin.py`, `veterinaria/management/commands/crear\\\_roles.py`.
* **Panel de administración:**

  * `DuenoAdmin`, `MascotaAdmin`, `ServicioAdmin` y `AtencionAdmin`, con `list\\\_display`, `search\\\_fields` y `list\\\_filter` (por ejemplo, atenciones filtradas por `estado` y buscadas por `mascota\\\_\\\_nombre`).
  * `detalle\\\_atencion` no se registra con su propio `ModelAdmin`: tiene clave primaria compuesta y Django lanza `ImproperlyConfigured`. Va como `TabularInline` de solo lectura dentro de la atención (`extra = 0`, `can\\\_delete = False`, sin permiso para agregar ni cambiar).
  * El `total` de la atención es de solo lectura, porque se calcula desde el detalle (R2).
  * El borrado protegido (R3) también rige en el panel: `has\\\_delete\\\_permission` no permite eliminar un dueño con mascotas, una mascota con atenciones, un servicio usado en una atención ni una atención que no esté `agendada`. Sin esto, Oracle respondería con `ORA-02292` y el panel mostraría un error 500.
* **Roles (`crear\\\_roles`):**

  * `veterinario`: todos los permisos de la app. `recepcion`: agregar, cambiar y ver atenciones, dueños y mascotas; en servicios solo ver (no cambia precios); sin borrar nada.
  * A `recepcion` se le agregó además `view\\\_detalleatencionmodel`, para que pueda ver las líneas de la atención dentro del panel.
  * Los códigos de permiso llevan el sufijo del modelo (`view\\\_serviciomodel`, `change\\\_atencionmodel`).
  * Crea `veterinario1` y `recepcion1` con `is\\\_staff = True`; se puede ejecutar varias veces sin duplicar nada. El superusuario se crea con `createsuperuser`.
* **Problema y solución:**

  1. *(completar con un problema REAL que tuviste al ejecutar `migrate`, `crear\\\_roles` o al entrar al panel, y cómo lo resolviste)*
* **Prueba:** *(completar: qué viste en `/admin/` con cada usuario)*

  * Capturas: `docs/capturas/evidencia_admin_recepcion_pablo.png` (`recepcion1` en el listado de dueños: «Servicios» aparece sin «Añadir» y no hay acciones de borrado) y `docs/capturas/evidencia_admin_veterinario_pablo.png` (`veterinario1` en el listado de atenciones, con el filtro por estado y la atención 6 recién agregada; «Servicios» sí tiene «Añadir»).
* **Próxima semana:** *(completar según el reparto)*
* **Uso de IA:** se usó Claude (chat) para generar `admin.py` y `crear\\\_roles.py`

### Jhon Quirino

- **Qué hizo:** autenticación de la API: `GET /api/auth/csrf/`, `POST /api/auth/login/`, `GET /api/auth/me/` (con usuario y rol) y `POST /api/auth/logout/`. El token viaja en una cookie `auth_token` HttpOnly y las peticiones que modifican datos (POST, PUT, PATCH, DELETE) exigen el header `X-CSRFToken`. Sin sesión, la API responde 401. También configuré Django REST Framework, `authtoken` y CORS en `settings.py` y dejé montadas las rutas bajo `/api/`.
- **Archivos:** `backEnd/veterinaria_project/settings.py`, `veterinaria_project/urls.py`, `veterinaria/api/__init__.py`, `api/authentication.py`, `api/views_auth.py`, `api/urls.py`.
- **Cómo funciona:**
    - `settings.py`: se agregaron `rest_framework`, `rest_framework.authtoken` y `corsheaders`; `CorsMiddleware` antes de `CommonMiddleware`; CORS limitado a `FRONTEND_ORIGIN` con credenciales; `CSRF_COOKIE_HTTPONLY = False` (el frontend debe leer `csrftoken`) y un bloque `REST_FRAMEWORK` con autenticación por cookie y `IsAuthenticated` como permiso por defecto.
    - `CookieTokenAuthentication` lee el token desde la cookie y llama a `enforce_csrf()`, que solo bloquea los métodos que modifican datos.
    - `login` valida usuario y contraseña, crea o reutiliza el token y lo entrega solo como cookie HttpOnly: el JSON no lleva el token, así que el JavaScript de la página no puede leerlo.
    - `me` devuelve usuario, correo, `is_superuser`, `rol` (`superusuario` o el nombre del grupo) y la lista de grupos. `logout` borra el token en el servidor y la cookie, y responde 204.
    - Códigos según el Anexo B: contraseña incorrecta 400, login correcto 200, logout 204, sin sesión 401, falta de CSRF 403.
- **Problema y solución:**
    1. `runserver` fallaba con `Falta DJANGO_SECRET_KEY`: el `.env` no se sube a git y hay que crearlo en cada copia del proyecto. Se copió `.env.example` a `.env`, se generó la clave con Django y se completaron los datos de Oracle.
    2. La carpeta `api/` se creó con la terminal en la raíz del repositorio, así que quedó fuera de `backEnd/veterinaria/` y Django no la encontraba. Se movió con `Move-Item` y se comprobó con `python manage.py check` (0 problemas).
    3. En Postman el login respondía 403: Django exige la cookie `csrftoken` y el header `X-CSRFToken` con el mismo valor, y Postman no estaba enviando las cookies por sí solo. Los mensajes (`CSRF token missing`, `incorrect length`, `CSRF cookie not set`) indicaron cada vez qué faltaba. Se resolvió enviando a mano los headers `X-CSRFToken` y `Cookie`.
    4. El login con la contraseña correcta daba 400 porque el nombre de usuario era `jhon` y no `jhonq`. Se listaron los usuarios con `manage.py shell` y se cambió la contraseña con `changepassword`.
- **Prueba:** en Postman, según el Anexo B: login incorrecto 400, login correcto 200 con la cookie `auth_token` HttpOnly y sin token en el JSON, `me` 200 con el rol, logout 204 y `me` después del logout 401. Además, `Token.objects.count()` desde `manage.py shell` dio 0 tras el logout, lo que confirma que el token se borra en el servidor.
- **Para mis compañeros:** el frontend debe llamar primero a `GET /api/auth/csrf/` para recibir la cookie `csrftoken` y enviar su valor en el header `X-CSRFToken` en cada POST, PUT, PATCH y DELETE (incluido el login). Como `IsAuthenticated` es el permiso por defecto, todas las vistas nuevas quedan protegidas sin código extra, y `me` informa el rol según el grupo de Django, así que los grupos que cree `crear_roles` aparecerán ahí.
- **Próxima semana:** revisión de la Nota 1; después, permisos por rol en las vistas (403) y que el header `Authorization: Token ...` siga funcionando en Postman, como pide la sección 4.1.
- **Uso de IA:** se usó Claude (chat) para generar el código de autenticación (`authentication.py`, `views_auth.py`, `urls.py` y el bloque de `settings.py`) y para guiar las pruebas en Postman y diagnosticar los errores 403. Se cambió el resultado después de leer la pauta (400 en vez de 401, 204 en el logout y el rol en `me`). Cada cambio se comprobó con las peticiones de Postman y con `manage.py check`.

## Semana 5 · API RESTful completa

### Javier Andrade

- **Qué hizo:** API de la entidad principal y del reporte, más dos piezas que usan todas las vistas: el manejo uniforme de errores y la paginación.
    - **Atenciones:** `GET` y `POST /api/atenciones/`, y `GET`, `PATCH` y `DELETE /api/atenciones/<id>/`. La atención se crea con todas sus líneas en una sola petición y se devuelve con el detalle anidado, el nombre de la mascota y de cada servicio, y las transiciones permitidas. «Actualizar» la entidad principal es cambiar su estado con `PATCH {"estado": "realizada"}`; no hay `PUT` (405). El listado tiene búsqueda (`buscar`), filtros (`estado`, `mascota`, `desde`, `hasta`) y paginación. Recepción no puede eliminar atenciones (403), gracias a `PermisosPorRol`, que hice durante la revisión de la Nota 1.
    - **Reporte:** `GET /api/reportes/ingresos-por-servicio/?desde=&hasta=`. Lo calcula el caso de uso `ReporteIngresosPorServicio` con el puerto que ya existía (`listar`): solo cuentan las atenciones `pagada` del rango (ambas fechas incluidas) y, por servicio, entrega unidades, número de atenciones e ingresos, más el total.
    - **Errores:** `EXCEPTION_HANDLER` propio. Todos los errores responden `{"mensaje", "campo", "errores"}` y cada excepción de negocio responde según su clase base: `NoEncontrado` 404, `DatoInvalido` 400, `Duplicado`, `EnUso`, `ReglaIncumplida` y `TransicionInvalida` 409. Si Oracle rechaza un dato (UNIQUE, FK o CHECK) responde 409, y si no responde, 503. Una ruta inexistente bajo `/api/` responde 404 en JSON.
    - **Paginación:** `PAGE_SIZE = 10` en `settings.py` y `?page_size=` para pedir otro tamaño (máximo 100).
    - **Colección de Postman** del Anexo B con mis peticiones, y la sección «API REST» del `README.md` con los pasos para que mis compañeros agreguen sus vistas.
- **Archivos:** `veterinaria/api/errores.py`, `api/paginacion.py`, `api/serializers_atenciones.py`, `api/views_atenciones.py`, `api/views_reportes.py`, `api/urls.py`, `application/use_cases/reportes.py`, `application/exceptions.py` (`DatoInvalido` y `RangoFechasInvalido`), `infrastructure/di.py`, `veterinaria_project/settings.py`, `veterinaria_project/urls.py`, `tests/test_api_atenciones.py`, `tests/test_reporte.py`, `tests/test_atenciones.py` (filtro por fechas en el repositorio falso), `docs/postman/huellitas.postman_collection.json` y `README.md`.
- **Problema y solución:**
    1. `DatoAtencionInvalido` heredaba de `ReglaIncumplida`, así que un motivo vacío habría respondido 409 y no 400. Se creó la excepción base `DatoInvalido` (400) y se movieron a ella `DatoAtencionInvalido` y `EstadoAtencionDesconocido`. Los casos de uso siguen sin saber nada de HTTP: la traducción a códigos está solo en `api/errores.py`.
    2. Los errores de las líneas del detalle vienen anidados en DRF (`{"detalles": [{"cantidad": [...]}]}`) y no se sabía qué campo informar. `primer_error()` recorre el error y arma el nombre del campo, por ejemplo `detalles[0].cantidad`.
    3. Los casos de uso entregan listas de entidades, no `QuerySet`, así que no servía un `ListAPIView`. La función `paginar()` usa el paginador configurado en `settings.py` sobre la lista.
    4. La ruta inexistente seguía respondiendo HTML: Django solo usa `handler404` con `DEBUG=False`. Se comprobó con `DEBUG=False` que bajo `/api/` responde JSON y que el admin sigue normal.
    5. Para probar las vistas sin tocar Oracle, las pruebas de la API reemplazan los casos de uso de `di.py` por otros armados con los repositorios falsos de `test_atenciones.py`.
- **Prueba (10-12-2026):**
    - `python -m unittest veterinaria.tests.test_reporte veterinaria.tests.test_atenciones veterinaria.tests.test_servicios veterinaria.tests.test_duenos_mascotas`: 74 pruebas OK (4 nuevas del reporte).
    - `python manage.py test veterinaria.tests.test_api_atenciones veterinaria.tests.test_permisos`: 26 pruebas OK (21 de la API): datos inválidos 400 con el campo, R1 y R2 409, sin sesión 401, recepción elimina 403, inexistente 404, paginación, cambios de estado 200/409, reporte 200 y rango inválido 400.
    - Contra mi esquema de FreeSQL, con `runserver` y login con cookie: las 22 peticiones de la colección de Postman respondieron el código esperado, ejecutadas en orden con un script (fuera de Postman). El reporte de octubre de 2026 dio 2 atenciones pagadas y 48.000 de ingresos, igual que los datos de ejemplo. Las atenciones de prueba se eliminaron después.
- **Para mis compañeros:**
    - Para sus vistas, seguir los pasos de la sección «API REST» del `README.md`: serializers de entrada y salida, `PermisosPorRol` con `queryset = <Modelo>.objects.none()`, `paginar()` en el listado y nada de `try/except` en las vistas, porque `errores.py` traduce las excepciones.
    - Las excepciones de formato (`RutInvalido`, `EmailInvalido`, `EspecieInvalida`, `CodigoServicioInvalido`, etc.) heredan de `ReglaIncumplida` y responden 409. El Anexo B pide 400 para un formato inválido: conviene que el serializer las rechace antes, o cambiarlas a `DatoInvalido`.
    - Jhon: el login con contraseña incorrecta responde `{"detail": ...}`, fuera del formato común, porque la vista arma la respuesta a mano. Falta también el header `Authorization: Token ...` para Postman.
    - La colección de Postman está en `docs/postman/`: cada uno agrega una carpeta con sus peticiones entre «0 · Sesión» y «9 · Cerrar sesión». Cada ejecución deja una atención `cancelada` de prueba.
- **Próxima semana:** pantalla de atenciones en React (crear con líneas de detalle, agregar y quitar líneas, ver el detalle y cambiar el estado con los botones de `transiciones_permitidas`) y pantalla del reporte.
- **Uso de IA:** se le pidió a Claude Code continuar con mi parte de la semana 5 según el enunciado (sección 4.1 y Anexo B) y el reparto de tareas. Generó el código, las pruebas y la colección de Postman, y los probó contra FreeSQL. Propuso la excepción base `DatoInvalido`, contar en el reporte solo las atenciones pagadas y usar `PATCH` para el cambio de estado. Se limitó a mi parte del reparto (no tocó dueños, mascotas ni servicios), para que mis commits coincidan con esta bitácora. No pudo ejecutar la colección dentro de Postman (Newman no se pudo descargar), así que la probó petición por petición con un script. No se modificó a mano el código generado; se comprobó con las pruebas y contra mi esquema.

### Pablo Allendes

- **Qué hizo:** API de dueños y mascotas sobre los casos de uso, con serializers, vistas, rutas, pruebas y carpeta de Postman.
    - **Dueños:** `GET` y `POST /api/duenos/`, y `GET`, `PUT`, `PATCH` y `DELETE /api/duenos/<id>/`. El listado tiene búsqueda (`buscar`, por RUT, nombre o email), filtro por `comuna` y paginación con `paginar()`. El RUT se valida con el módulo 11 y se guarda como `12.345.678-5`. RUT o email repetido responde 409, un formato inválido responde 400 con el campo, y un dueño con mascotas no se puede eliminar (R3, 409).
    - **Mascotas:** `GET` y `POST /api/mascotas/`, y `GET`, `PUT`, `PATCH` y `DELETE /api/mascotas/<id>/`. El listado tiene búsqueda (`buscar`, por nombre o raza), filtros por `dueno` y `especie`, y paginación. Dueño inexistente responde 404, nombre repetido para el mismo dueño 409, especie, sexo o fecha de nacimiento futura 400, y una mascota con atenciones no se puede eliminar (R3, 409).
    - **Permisos:** recepción ve, agrega y cambia dueños y mascotas, pero no elimina (403), gracias a `PermisosPorRol`. Las vistas solo aceptan JSON (un formulario responde 415). En `PUT` y `PATCH` lo que no llega se conserva.
    - **Excepciones de formato:** `RutInvalido`, `EmailInvalido`, `EspecieInvalida`, `SexoInvalido` y `FechaNacimientoFutura` pasaron de `ReglaIncumplida` a `DatoInvalido`, y se crearon `DatoDuenoInvalido` y `DatoMascotaInvalido` para los campos vacíos o demasiado largos. Ahora responden 400 y no 409.
    - **Postman:** carpeta «Dueños y mascotas (Pablo)» con 20 peticiones del Anexo B: crear 201, RUT con dígito inválido 400, RUT repetido 409, inexistente 404, listar con filtros y página, actualizar con `PUT` 200, borrar dueño con mascotas 409, borrar mascota con atenciones 409, recepción intenta eliminar 403 y borrar un dueño y una mascota libres 204.
- **Archivos:** `veterinaria/api/serializers_duenos.py`, `api/serializers_mascotas.py`, `api/views_duenos.py`, `api/views_mascotas.py`, `api/urls.py`, `application/exceptions.py`, `application/use_cases/duenos.py`, `application/use_cases/mascotas.py`, `tests/test_duenos_mascotas.py`, `tests/test_api_duenos_mascotas.py`, `docs/postman/huellitas.postman_collection.json` y `README.md`.
- **Problema y solución:**
    1. `RutInvalido`, `EmailInvalido`, `EspecieInvalida`, `SexoInvalido` y `FechaNacimientoFutura` heredaban de `ReglaIncumplida`, así que un RUT mal escrito habría respondido 409 y no 400. Se movieron a `DatoInvalido` y se actualizaron las pruebas de `test_duenos_mascotas.py` que esperaban `ReglaIncumplida` (campos obligatorios de dueños y nombre vacío de mascotas), que ahora esperan `DatoDuenoInvalido` y `DatoMascotaInvalido`.
    2. El serializer no puede revisar el dígito verificador del RUT sin repetir el algoritmo del caso de uso. Se dejó una sola fuente de verdad: el serializer revisa que los campos lleguen con el tipo y el largo correctos, y el caso de uso revisa el formato del RUT, el email, la especie, el sexo y la fecha. Un `RutInvalido` igual responde 400 con el campo `rut`.
    3. Para repetir la colección de Postman sin chocar con el RUT y el email únicos, la petición «Crear dueño» genera en cada ejecución un RUT válido (módulo 11) y un email nuevo con un script previo. Se comprobó el generador con 2000 RUT, todos válidos. Cada ejecución elimina al final el dueño y la mascota que creó.
    4. Para probar el borrado protegido de mascotas, la colección busca a Rocky (que tiene atenciones en los datos de ejemplo) y guarda su id en una variable, en vez de suponer que su id es 1.
- **Prueba:** `python manage.py test veterinaria.tests.test_api_duenos_mascotas` (56 pruebas con repositorios falsos, sin Oracle: crear 201, formato inválido 400, RUT y email repetidos 409, inexistente 404, borrado protegido 409, borrar libre 204, recepción 403 y paginación). Con el trabajo de todos, `python manage.py test veterinaria` corre las 202 pruebas sin fallas: captura en `docs/capturas/evidencia_test_pablo.png`. La carpeta «Dueños y mascotas (Pablo)» abierta en Postman (petición «Actualizar dueño (PUT)» con su test) está en `docs/capturas/evidencia_postman_runner_pablo.png`.
- **Próxima semana:** estructura del frontend React + Vite (login, layout, rutas protegidas y `api.js`) y la pantalla de dueños y mascotas.
- **Uso de IA:** se usó Claude (chat) para generar los serializers, las vistas, las pruebas y la carpeta de Postman siguiendo el patrón de la API de servicios y de atenciones. Se comprobó con las pruebas de la API y recorriendo las 20 peticiones de Postman contra la API con repositorios falsos.

### Jhon Quirino

- **Qué hizo:** API de servicios, autenticación con header `Token` y peticiones de Postman del Anexo B (en mi Postman; no quedaron en el repositorio).
    - **Servicios:** `GET` y `POST /api/servicios/`, y `GET`, `PUT`, `PATCH` y `DELETE /api/servicios/<id>/`. El listado tiene búsqueda (`buscar`), filtro por `activo` y paginación con `paginar()`. El serializer de entrada revisa el formato antes del caso de uso: código `AAA-00` (se normaliza a mayúsculas), nombre obligatorio de hasta 100 caracteres y precio no negativo con 2 decimales; cualquier error responde 400 con el campo. Código o nombre repetido responde 409, un servicio usado en una atención no se puede eliminar (409) y uno inexistente responde 404. En `PUT` y `PATCH` lo que no llega se conserva, así un `PUT` sin `activo` no reactiva un servicio suspendido. Recepción solo puede ver servicios: crear, cambiar precios o eliminar responde 403 con `PermisosPorRol`. Las vistas solo aceptan JSON (un formulario responde 415).
    - **Autenticación:** además de la cookie `auth_token`, la API acepta el header `Authorization: Token <token>`, para poder probarla desde Postman. El login con contraseña incorrecta responde 400 con el formato común `{"mensaje", "campo", "errores"}`.
    - **Postman:** en mi Postman armé «Login con contraseña incorrecta» (400) y «Me con header Authorization» (200), con el token del login del veterinario en la variable `token_api`, y una carpeta «Servicios (Jhon)» con 11 peticiones del Anexo B: crear 201, código con formato inválido 400, código duplicado 409, inexistente 404, listar con búsqueda y página 2, actualizar con `PUT` 200, eliminar un servicio usado 409, recepción intenta eliminar 403 y eliminar un servicio libre 204. No las exporté ni las subí: las peticiones de servicios y de sesión que están en `docs/postman/` las agregó Javier en la semana 6 (carpeta «Servicios»).
- **Archivos:** `veterinaria/api/views_servicios.py`, `api/serializers_servicios.py`, `api/authentication.py`, `api/views_auth.py`, `api/urls.py`, `application/exceptions.py`, `application/use_cases/servicios.py`, `tests/test_api_servicios.py`, `tests/test_api_auth.py` y `README.md` (commit «Semana 5: API de servicios y token en header»). Las peticiones de Postman no quedaron en ese commit: Javier las agregó a la colección en la semana 6 (commit «Postman de servicios y sesión completa el Anexo B»).
- **Problema y solución:**
    1. Las pruebas de autenticación fallaron con 4 fallas y 1 error porque `authentication.py` y `views_auth.py` no estaban actualizados en disco. Se reescribieron los archivos y las 14 pruebas pasaron.
    2. Javier indicó que las excepciones de formato como `CodigoServicioInvalido` respondían 409 y el Anexo B pide 400. El serializer rechaza el formato antes de llegar al caso de uso, y si igual llegara una de esas excepciones, responde 400 (lo comprueba `TestCodigosHttpDeLasExcepciones`).
    3. Al preparar Postman, `crear_roles` falló con `no such table: auth_permission` porque la base `db.sqlite3` no tenía las migraciones aplicadas. Se ejecutó `python manage.py migrate` y después `crear_roles`.
    4. `crear_roles` crea los usuarios con contraseñas al azar y la colección usa la contraseña de demostración. Se cambió con `python manage.py changepassword` a la de demostración, así no queda ninguna contraseña real en la colección.
    5. Al correr «0 · Sesión» por segunda vez, «Listar atenciones sin sesión» respondió 200 en vez de 401, porque Postman guardaba la cookie del login anterior. Se corre «9 · Cerrar sesión» antes de ejecutar la colección.
    6. Para que mi colección se pudiera correr varias veces, «Crear servicio» genera en cada ejecución un código y un nombre al azar (por ejemplo `ZGD-96`), y la misma carpeta lo elimina al final. «Eliminar un servicio usado» usa el servicio 1, que siempre está usado porque la carpeta de Javier deja una atención cancelada con él.
- **Prueba (10-12-2026):**
    - `python manage.py test veterinaria.tests.test_api_servicios -v 2`: `Ran 32 tests`, OK.
    - Pruebas de autenticación: `Ran 14 tests`, OK.
    - Batería completa de la API: `Ran 72 tests`, OK. Pruebas unitarias: 74 OK.
    - Mi colección local (la del repositorio más mis peticiones) ejecutada **dentro de Postman** con el Collection Runner, con `runserver` en `localhost:8000`: 35 peticiones y 58 tests, todos pasaron (0 fallidos, 0 errores). Captura en `docs/capturas/evidencia_postman_runner_jhon.png`.
- **Para mis compañeros:**
    - Antes de correr la colección: `migrate`, `crear_roles` y cambiar la contraseña de `veterinario1` y `recepcion1` a la de demostración con `changepassword`.
    - Si la colección se corre por partes, ejecutar primero «9 · Cerrar sesión»; si no, «Listar atenciones sin sesión» responde 200 por la cookie que quedó guardada.
    - La carpeta «Servicios» del repositorio (la de Javier) no depende de otras carpetas: busca `CON-01` para probar el servicio en uso.
- **Próxima semana:** pantalla de servicios en React (listado, crear, editar, suspender y eliminar).
- **Uso de IA:** en los pasos 1 al 6 se usó Claude (claude.ai) para generar el código de la API de servicios (`views_servicios.py`, `serializers_servicios.py` y la ruta en `urls.py`), el header `Authorization: Token` en `authentication.py`, el login incorrecto con el formato común en `views_auth.py` y las pruebas `test_api_servicios.py` y `test_api_auth.py`. Se comprobó ejecutando las pruebas (32 de servicios y 14 de autenticación) y con Postman. Para la colección de Postman se usó Claude (claude.ai) como guía paso a paso: indicó dónde importar, cómo agregar las peticiones, los tests de cada una y los scripts de la variable `token_api` y del código al azar, a partir del código de `views_servicios.py`, `serializers_servicios.py` y `test_api_servicios.py`. También ayudó a resolver las migraciones faltantes, las contraseñas de demostración y la cookie que quedaba guardada. Las peticiones se crearon a mano en mi Postman y se comprobaron con el Runner (58/58), pero no se subieron al repositorio.

## Semana 6 · Frontend React + Vite

### Javier Andrade

- **Qué hizo:** el frontend en `frontend/`, con la base de la aplicación y mis pantallas.
    - **Base** (según el reparto era de Pablo; se acordó que la hiciera yo para no frenar las pantallas): proyecto con Vite 8, React 19 y React Router 7, con la URL de la API en `VITE_API_URL`. `src/api.js` hace cada petición con `credentials: "include"`, así el navegador envía la cookie HttpOnly `auth_token` y el token nunca pasa por JavaScript ni por `localStorage`; en POST, PUT, PATCH y DELETE agrega el header `X-CSRFToken` con el valor de la cookie `csrftoken`. Los errores del backEnd llegan como un `ApiError` con `message`, `campo` y `errores`. Login con los errores del backEnd, rutas protegidas que redirigen al login y vuelven a la página pedida, nombre y rol siempre visibles, cierre de sesión y recuperación de la sesión con `/api/auth/me/` al recargar. `permisos.js` replica los permisos de `crear_roles` para ocultar los botones que el rol no puede usar (la seguridad la sigue haciendo el backEnd con 403).
    - **Atenciones:** listado con búsqueda, filtros por estado y fechas y paginación con tamaño de página; nueva atención con líneas de detalle (agregar y quitar líneas, precio y subtotal por línea, total antes de guardar, solo servicios activos y sin repetir un servicio); detalle con los servicios anidados y botones solo para las transiciones permitidas («Marcar como realizada», «Registrar pago», «Cancelar atención»), y eliminación con confirmación solo si está `agendada` y el rol lo permite.
    - **Reporte:** ingresos por servicio en un rango de fechas (por defecto el mes actual), con totales y una barra de participación por servicio.
    - Mensajes de error junto al campo o la línea que falló, indicador de carga y mensajes de éxito.
    - **Dueños y mascotas** (según el reparto eran de Pablo; las hice yo el 14-12-2026 porque seguían pendientes):
        - **Dueños:** listado con búsqueda por RUT, nombre o email, filtro por comuna y paginación; crear y editar en una misma pantalla (`POST` y `PUT`) con los errores del backEnd bajo el campo (RUT inválido 400, RUT o email repetido 409); eliminar con confirmación, solo para el veterinario. La ficha del dueño muestra sus mascotas y un botón «+ Agregar mascota» que abre el formulario con el dueño ya elegido. Si el dueño tiene mascotas, el backEnd responde 409 (R3) y la pantalla muestra el mensaje.
        - **Mascotas:** listado con búsqueda por nombre o raza, filtros por especie y dueño, y el nombre del dueño en cada fila; crear y editar con dueño, especie y sexo en listas, raza y fecha de nacimiento opcionales (nombre repetido para el mismo dueño 409, fecha futura 400). La ficha muestra el dueño y las últimas atenciones de la mascota. Eliminar solo para el veterinario; con atenciones responde 409 (R3).
        - Opciones «Dueños» y «Mascotas» en el menú y accesos en la página de inicio. Recepción crea y edita, pero no ve «Eliminar» (igual que `crear_roles`).
    - **Postman (completa el Anexo B):** las peticiones de servicios no estaban en ningún commit, así que agregué a la colección (JSON v2.1 y carpeta `.yaml`) la carpeta «Servicios» con 17 peticiones: crear (201), código con formato inválido y precio negativo (400), código repetido (409), obtener y obtener inexistente (200 / 404), listar con búsqueda, filtro `activo` y página 2, actualizar con `PUT` (200), eliminar `CON-01`, que está en atenciones (409), recepción intenta cambiar el precio y eliminar (403), «quién soy» con el header `Authorization: Token` y eliminar el servicio creado (204). En «0 · Sesión» agregué «Login con contraseña incorrecta» (400) y «Quién soy con sesión» (200 con usuario y rol). El código del servicio se genera al azar para poder repetir la colección, y `CON-01` se busca por código, así que la carpeta no depende de otras.
- **Archivos:** `docs/postman/huellitas.postman_collection.json` y `docs/postman/Huellitas · API REST (G02)/` (variables nuevas, carpeta `Servicios/` y dos peticiones de sesión), `frontend/package.json`, `vite.config.js`, `index.html`, `.env.example`, `README.md`, `src/main.jsx`, `src/App.jsx`, `src/api.js`, `src/formato.js`, `src/estilos.css`, `src/sesion/SesionContext.jsx`, `src/sesion/permisos.js`, `src/componentes/` (`Layout`, `RutaProtegida`, `Mensaje`, `ErrorCampo`, `Paginacion`, `Cargando`, `EstadoAtencion`), `src/paginas/Login.jsx`, `src/paginas/Inicio.jsx`, `src/paginas/atenciones/` (`AtencionesLista`, `AtencionNueva`, `AtencionDetalle`), `src/paginas/reportes/ReporteIngresos.jsx` y `README.md`. Dueños y mascotas: `src/paginas/duenos/` (`DuenosLista`, `DuenoFormulario`), `src/paginas/mascotas/` (`MascotasLista`, `MascotaFormulario`, `opciones.js`), rutas en `App.jsx`, menú en `Layout.jsx`, accesos en `Inicio.jsx` y `frontend/README.md`.
- **Problema y solución:**
    1. El frontend corre en `localhost:5173` y la API en `localhost:8000`, así que todas las peticiones son de otro origen. Se usa siempre `localhost` (no `127.0.0.1`): las cookies no distinguen puertos, así que la página puede leer `csrftoken` y las dos cookies son del mismo sitio (`SameSite=Lax`). El puerto de Vite quedó fijo en 5173 (`strictPort`) porque el backEnd solo acepta ese origen en CORS y CSRF.
    2. Cuando empecé, la API de mascotas de Pablo aún no existía y el formulario necesitaba elegir la mascota. El formulario pide `/api/mascotas/` y, si responde 404, pide el número de la mascota. Cuando Pablo subió su API, el formulario pasó a mostrar la lista sin cambios.
    3. La API de mascotas no entrega el nombre del dueño, así que dos mascotas con el mismo nombre no se distinguían. La lista muestra «Rocky (perro, n.º 1)».
    4. Los errores de las líneas vienen anidados (`detalles[0].cantidad`). `errorLinea()` busca el mensaje de cada línea para mostrarlo bajo esa línea.
    5. La API de mascotas entrega solo `dueno_id`. El listado y la ficha de mascotas piden `/api/duenos/?page_size=100` para mostrar el nombre del dueño y elegirlo en el formulario. Alcanza para los datos de la clínica; con más de 100 dueños habría que agregar el nombre del dueño a la respuesta de la API.
    6. El 14-12-2026 la API respondía 503 «La base de datos no está disponible» (el login sí funcionaba, porque los usuarios están en la base `default`). Mientras tanto, dueños y mascotas se probaron con los repositorios falsos de `test_duenos_mascotas.py`, como hizo Jhon con servicios. El log del backEnd mostró la causa: `ORA-01017` (usuario o contraseña rechazados). Se cambió la contraseña en el `.env`, pero el `runserver` que estaba corriendo no se reinició: `runserver` solo se reinicia cuando cambian archivos `.py`, así que siguió con la contraseña anterior. Los intentos fallidos bloquearon la cuenta (`ORA-28000: The account is locked`). Se restableció la contraseña en FreeSQL, se copió al `.env` y se reinició `runserver`, y la conexión volvió.
- **Prueba (12 y 13-12-2026):**
    - `npm run build` sin errores.
    - Desde el origen del frontend, con `curl`: el preflight de CORS acepta credenciales y el header `X-CSRFToken`, la cookie `csrftoken` es legible, y login, `me`, servicios activos, mascotas y logout responden bien.
    - Con el trabajo de Pablo y Jhon incluido, las 202 pruebas del backEnd pasan.
    - Postman (13-12-2026): con newman, las carpetas «0 · Sesión», «Servicios» y «9 · Cerrar sesión» contra mi esquema de FreeSQL: 24 peticiones y 47 tests sin fallas. El «quién soy» con el header `Authorization` respondió como `veterinario1` aunque la cookie era de `recepcion1`, lo que muestra que la API usa el header.
    - En el navegador (13-12-2026), con `veterinario1` en `http://localhost:5173`:
        - **Sesión:** login, nombre y rol visibles en la barra, recuperación de la sesión al recargar la página y cierre de sesión.
        - **Listado de atenciones:** búsqueda, filtros por estado y fechas, y paginación.
        - **Nueva atención:** agregar y quitar líneas, total antes de guardar, guardado y mensaje de error del backEnd junto al campo.
        - **Detalle y reporte:** cambio de estado con los botones de las transiciones permitidas, eliminación con confirmación y reporte de ingresos por servicio.
        - Falta probar en el navegador con `recepcion1` (que no aparezca «Eliminar»); el 403 de recepción sí está probado en Postman.
    - Dueños y mascotas (14-12-2026): `npm run build` sin errores. Con `curl` desde el origen del frontend, contra el backEnd con repositorios falsos, se probaron las mismas peticiones que hacen las pantallas: búsqueda y filtro por comuna, especie y dueño (200); RUT `1-1` (400, campo `rut`), RUT repetido (409, campo `rut`), fecha de nacimiento futura (400, campo `fecha_nacimiento`), nombre de mascota repetido (409, campo `nombre`); crear y editar dueño y mascota (201 y 200); eliminar un dueño con mascotas y una mascota con atenciones (409, R3); recepción edita (200) pero no elimina (403); el veterinario elimina la mascota y el dueño de prueba (204). **No se probaron en el navegador** (la extensión de Chrome no estaba conectada) **ni contra Oracle** (la cuenta de FreeSQL no conectaba).
    - Dueños y mascotas contra FreeSQL (15-12-2026): con `curl` desde el origen del frontend, las mismas peticiones que hacen las pantallas, con los dos roles:
        - **Lectura, con `recepcion1` y `veterinario1`:** listado de dueños (6), búsqueda «castro» (1), comuna «renca» (2), ficha del dueño 1 con sus mascotas (Mishi y Rocky), listado de mascotas (6), especie «perro» (3), búsqueda «labrador» (Rocky), ficha de Rocky con sus atenciones (1): todo 200. Dueño 999: 404.
        - **Recepción:** crear el dueño de prueba `22.333.444-K` (201), cambiar su comuna (200), crear su mascota «Firulais» (201), cambiar la raza (200); eliminar la mascota o el dueño responde 403.
        - **Veterinario:** RUT `1-1` 400 (campo `rut`), RUT repetido 409 (campo `rut`), email repetido 409 (campo `email`), fecha de nacimiento 2099 400 (campo `fecha_nacimiento`), otra «Rocky» para el mismo dueño 409 (campo `nombre`); eliminar el dueño de prueba con su mascota 409 y eliminar a Rocky, que tiene atenciones, 409 (R3); eliminar la mascota y el dueño de prueba 204. Al terminar quedaron los mismos 6 dueños y 6 mascotas.
        - Falta verlas en el navegador: la extensión de Chrome seguía sin conectarse.
        - Capturas: `docs/capturas/evidencia_pantalla_veterinario_javier.png` (inicio con el usuario y el rol en la barra), `docs/capturas/evidencia_frontend_atenciones_javier.png` (listado de atenciones con los datos de Oracle, filtros y paginación) y `docs/capturas/evidencia_reportes_javier.png` (reporte de ingresos del 01-12-2026 al 14-12-2026, sin atenciones pagadas en ese rango).
- **Para mis compañeros:**
    - Pablo y Jhon: para sus pantallas, seguir «Agregar la pantalla de una entidad» en `frontend/README.md`: carpeta en `src/paginas/`, rutas en `App.jsx` dentro de `<RutaProtegida>` y opción en el menú de `Layout.jsx`. `AtencionesLista.jsx` sirve de modelo para listado, filtros y paginación.
    - Pablo: las pantallas de dueños y mascotas ya están hechas (las hice yo, ver arriba). Ya están probadas contra FreeSQL con los dos roles (15-12-2026); falta verlas en el navegador.
    - Pablo: el commit «Semana 5 pablo» borró `docs/postman/huellitas.postman_collection.json` y lo cambió por la carpeta de Postman en formato `.yaml`. El enunciado pide una colección exportada en `docs/`: hay que exportarla de nuevo (*Export → Collection v2.1*) con ese nombre, que es el que citan el `README.md` y la bitácora.
- **Próxima semana:** demostración final y defensa (Nota 2): probar el sistema completo con los dos roles, completar `defensa.md` con las preguntas de las semanas 5 y 6.
- **Uso de IA:** se le pidió a Claude Code continuar con la semana 6. Como la base del frontend era de Pablo y aún no existía, preguntó cómo seguir y se eligió que hiciera la base y mis pantallas. Generó todo el código del frontend y el `README.md` del frontend, compiló el proyecto y comprobó con `curl` la conexión con el backEnd (CORS, CSRF y cookies). No pudo probar las pantallas en el navegador porque la extensión de Chrome no estaba conectada. Ajustó la lista de mascotas cuando llegó la API de Pablo.
    - Dueños y mascotas: se le pidió a Claude Code hacer lo que faltaba de la semana 6 de Pablo. Leyó las vistas, serializers y excepciones de dueños y mascotas y la pantalla de servicios de Jhon como modelo, generó las cuatro pantallas, compiló el proyecto y probó con `curl` las peticiones de las pantallas contra el backEnd con repositorios falsos, porque FreeSQL no conectaba y la extensión de Chrome no estaba conectada. Después revisó el log del backEnd, encontró los errores `ORA-01017` y `ORA-28000` y explicó que había que restablecer la contraseña en FreeSQL y reiniciar `runserver` (el cambio de contraseña lo hice yo). Con la conexión arreglada, el 15-12-2026 repitió las pruebas contra FreeSQL con los dos roles y borró los datos de prueba.
    - Postman: se le pidió a Claude Code revisar si la semana 5 estaba completa. Encontró que faltaban las peticiones de servicios y las de login incorrecto y «quién soy», y se le pidió armarlas. Leyó las vistas, serializers y excepciones de servicios y los datos de ejemplo, generó las peticiones con sus tests con un script (en los dos formatos de la colección) y las ejecutó con newman contra el backEnd.

### Pablo Allendes

- Las pantallas de **dueños y mascotas** de esta semana las hizo Javier Andrade (ver su sección: «Dueños y mascotas»).

### Jhon Quirino

- **Qué hizo:** pantalla de mantención de **servicios** en React, sobre la base del frontend de Javier.
    - **Listado** (`/servicios`): búsqueda por código o nombre, filtro por estado (todos, activos o suspendidos), paginación con tamaño de página y una etiqueta «Activo» o «Suspendido» en cada fila. Al hacer clic en una fila se abre el servicio.
    - **Crear** (`/servicios/nuevo`) y **editar** (`/servicios/<id>`) en una misma pantalla, con `POST` y `PUT`. El código se envía en mayúsculas. Los errores del backEnd aparecen bajo el campo que falló: código con formato inválido (400), código o nombre repetido (409) y precio negativo (400).
    - **Suspender y reactivar** con `PATCH {"activo": ...}`, con confirmación al suspender. Un servicio suspendido no aparece en «Nueva atención» (R2).
    - **Eliminar** con confirmación. Si el servicio ya se usó en una atención, el backEnd responde 409 y la pantalla muestra el mensaje y sugiere suspenderlo.
    - **Roles:** recepción ve el listado y la ficha del servicio, sin formulario ni botones; el botón «+ Nuevo servicio» solo aparece al veterinario. Si recepción fuerza la acción, el backEnd igual responde 403.
    - Opción «Servicios» en el menú y acceso en la página de inicio.
- **Archivos:** `frontend/src/paginas/servicios/ServiciosLista.jsx`, `paginas/servicios/ServicioFormulario.jsx`, `componentes/EstadoServicio.jsx`, `App.jsx` (rutas), `componentes/Layout.jsx` (menú), `paginas/Inicio.jsx`, `estilos.css` (etiquetas de estado y casilla) y `frontend/README.md`.
- **Problema y solución:**
    1. Recepción no puede cambiar servicios, pero sí verlos. En vez de mostrarle un formulario que el backEnd rechazaría, la pantalla del servicio muestra solo la ficha cuando `puede("cambiar", "servicios")` es falso.
    2. Un servicio usado en una atención no se puede eliminar (409). La pantalla muestra el mensaje del backEnd y deja a mano el botón «Suspender», que es la alternativa.
    3. Suspender con `PUT` obligaría a reenviar todos los campos. Se usa `PATCH` solo con `activo`, que en el backEnd conserva lo demás.
    4. En mi PC el proyecto estaba en una carpeta descomprimida del ZIP de GitHub, sin `.git`, así que `git status` respondía `not a git repository` y no se podía hacer commit. Se clonó el repositorio con `git clone` en `huellitas_repo` y se trabajó ahí.
    5. Con el repositorio nuevo, `manage.py check` falló con `Falta DJANGO_SECRET_KEY`: los datos de Oracle se habían escrito en el `.env.example` de la carpeta antigua y no en `backEnd/.env`. Se copiaron al `.env` (que git ignora) y se dejó el `.env.example` sin datos, porque ese sí se sube. `probar_conexion` respondió «Conexión OK» con las 5 tablas.
    6. Javier subió cambios mientras yo tenía los míos sin commit. Antes del `git pull` se revisó con `git fetch` y `git diff --stat` qué archivos había cambiado, y se usó `git stash -u`, `git pull` y `git stash pop`: en la bitácora cada uno había cambiado su propia sección, así que no hubo conflictos.
- **Prueba (13-12-2026):**
    - `npm run build` sin errores.
    - En el navegador, con `runserver` y los repositorios falsos de las pruebas: como `veterinario1`, listado y filtro de suspendidos, código `va-1` responde 400 bajo el campo, `VAC-01` repetido 409, crear `CIR-01` lo agrega al listado, eliminar `VAC-01` (usado) 409, suspender y reactivar, y la sesión se recupera al recargar. Como `recepcion1`, solo listado y ficha; un `DELETE` forzado desde la consola respondió 403.
    - Contra mi esquema de FreeSQL (13-12-2026), con `runserver` y `npm run dev` en `http://localhost:5173`:
        - Como `veterinario1`: el listado muestra los 7 servicios de Oracle (ECO-01 como «Suspendido»). Código `pr-1` respondió 400 con el mensaje bajo el campo; `vac-01` respondió 409 «Ya existe un servicio con el código 'VAC-01'» (el código se envía en mayúsculas); se creó `PRB-01` (201), se cambió su precio a 2.000 (`PUT`), se suspendió y reactivó (`PATCH`) y se eliminó (204). Eliminar `VAC-01`, que se usa en atenciones, respondió 409 «No se puede eliminar el servicio 2: se usa en atenciones». Al terminar quedaron los mismos 7 servicios.
        - Como `recepcion1`: el listado sin «+ Nuevo servicio» y con el aviso de solo lectura, y la ficha de CON-01 sin formulario ni botones.
        - Capturas en `docs/capturas/evidencia_frontend_servicios_jhon.png` (listado con recepción) y `docs/capturas/evidencia_frontend_servicios_409_jhon.png` (servicio usado que no se puede eliminar).
- **Para mis compañeros:** las etiquetas `.estado-activo` y `.estado-inactivo` y la clase `.casilla` (para casillas de verificación en un formulario) quedaron en `estilos.css`. `ServicioFormulario.jsx` sirve de modelo para una pantalla que crea y edita con el mismo formulario.
- **Próxima semana:** demostración final y defensa (Nota 2).
- **Uso de IA:** se usó Claude (claude.ai) para generar la pantalla de servicios a partir de la base del frontend de Javier y de la API de `views_servicios.py`. Compiló el proyecto y lo probó en un navegador con el backEnd y los repositorios falsos de las pruebas (sin Oracle). Después me guió paso a paso para clonar el repositorio, configurar el `.env`, levantar el backEnd y el frontend y bajar los cambios de Javier; las pruebas contra FreeSQL las hice yo en el navegador. No se modificó a mano el código generado.
