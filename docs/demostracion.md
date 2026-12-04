# Demostración en vivo · Semana 4 (Nota 1) · G02 «Huellitas»

Guion de la revisión del backEnd. Sigue el orden de la pauta. Cada paso tiene tres partes:

- **Hacer:** lo que se ejecuta o se abre.
- **Se ve:** lo que debe aparecer en pantalla.
- **Decir:** la idea que hay que explicar.

Las respuestas largas a las preguntas están en `defensa.md`.

## Resumen

| # | Tema | Presenta | Min | Qué se muestra |
|---|---|---|---|---|
| 1–3 | Diseño, base de datos y conexión | Jhon | 4 | Diagrama, script SQL, `probar_conexion` |
| 4 | Arquitectura hexagonal | Javier | 3 | Carpetas, búsqueda de imports, 70 pruebas |
| 5–7 | CRUD, atenciones y reglas R1–R3 | Jhon · Pablo · Javier | 6 | `probar_servicios`, `probar_duenos_mascotas`, `probar_atenciones` |
| 8 | Panel de administración y roles | Pablo | 3 | Admin con veterinario1 y recepcion1 |
| 9 | Login con cookie HttpOnly y CSRF | Jhon | 2 | Login, me y logout con `curl` |
| 10 | Seguridad y 403 por rol | Jhon · Javier | 2 | `.env`, `test_permisos` |

**Total: unos 20 minutos.**

---

## 0. Preparación

Se usa **una sola terminal** para toda la demo: **Git Bash** en Windows (viene con Git) o la terminal en Linux. Así todos los comandos son iguales.

```bash
cd huellitas
source .venv/Scripts/activate      # Windows (Git Bash)
source .venv/bin/activate          # Linux
cd backEnd
```

Todas las cuentas de prueba usan la contraseña **`ClaveDemo2026!`**.

### El día anterior, en el computador de la demo

- [ ] `git pull` en `main`, con la rama `semana3-permisos-por-rol` ya fusionada. Comprobar que exista `backEnd/veterinaria/api/permissions.py`.
- [ ] Revisar que `backEnd/.env` esté completo y que `python manage.py probar_conexion` diga `Conexión OK`.
- [ ] Preparar los usuarios. Si `db.sqlite3` está vacío no se puede iniciar sesión.

  ```bash
  python manage.py migrate
  python manage.py crear_roles --password 'ClaveDemo2026!'
  python manage.py createsuperuser
  ```

  Si `veterinario1` y `recepcion1` ya existían, `crear_roles` no cambia su contraseña. En ese caso, ejecutar `python manage.py changepassword recepcion1` (y lo mismo para `veterinario1`).
- [ ] Ensayar el guion completo una vez. Ningún comando deja datos en Oracle: los `probar_*` revierten su transacción.

### 15 minutos antes

- [ ] Terminal 1 en `backEnd`, con el entorno activado y letra grande.
- [ ] Terminal 2 con `python manage.py runserver localhost:8000` corriendo.
- [ ] Navegador con una ventana normal y otra de incógnito, para tener dos roles abiertos a la vez.
- [ ] Pestañas abiertas en el editor:
  - `docs/modelo_datos.png`
  - `docs/diccionario_datos.md`
  - `sql/01_crear_tablas.sql`
  - `veterinaria_project/settings.py`
  - `veterinaria_project/db_router.py`
  - `application/use_cases/atenciones.py`
  - `infrastructure/di.py`
- [ ] Plan B: si FreeSQL no responde, mostrar las capturas de `docs/capturas/`.

---

## 1–3. Diseño, base de datos y conexión · Jhon · 4 min

**Hacer y decir:**

1. Abrir `docs/modelo_datos.png`.
   Decir: «Son 5 tablas: dueños tienen mascotas, las mascotas tienen atenciones y cada atención tiene un detalle con los servicios aplicados. La entidad principal es atenciones».
2. Abrir `docs/diccionario_datos.md`.
   Decir: «Cada columna tiene su tipo, si acepta nulos, su restricción y una descripción».
3. Abrir `sql/01_crear_tablas.sql` y señalar:
   - **4 FK, 4 UNIQUE y 9 CHECK**, todas con nombre (`fk_`, `uq_`, `ck_`).
   - En `detalle_atencion`: la PK compuesta `(atencion_id, servicio_id)` y `subtotal` como columna **virtual**.
   - `ON DELETE CASCADE` desde atenciones e `IDENTITY ... NOCACHE`.
4. Abrir `settings.py` en el bloque `DATABASES` y luego `db_router.py`.
   Decir: «Hay dos bases. SQLite guarda lo interno de Django (usuarios, permisos, tokens) y Oracle guarda la clínica. El router no deja que `migrate` toque Oracle».
5. Ejecutar:

   ```bash
   python manage.py probar_conexion
   ```

**Se ve:** `Conexión OK`, el usuario del esquema y las 5 tablas con sus filas (6, 6, 7, 5 y 8).

**Si preguntan:** por qué Django no va a Oracle, qué hace NOCACHE o por qué `subtotal` es virtual → `defensa.md`, sección 2.

---

## 4. Arquitectura hexagonal · Javier · 3 min

**Hacer:**

1. Mostrar la carpeta `veterinaria/` en el explorador del editor.
   Decir: «Hay un archivo por tabla en cada capa: `domain/entities`, `domain/ports`, `application/use_cases`, `infrastructure/models` e `infrastructure/repositories`».
2. Comprobar en vivo que el dominio y la aplicación no importan Django:

   ```bash
   grep -rnE "^(from|import) django" veterinaria/domain veterinaria/application
   ```

   **Se ve:** nada (ninguna línea).
3. Abrir `application/use_cases/atenciones.py`.
   Decir: «El caso de uso importa el **puerto** `AtencionRepository`, no el modelo de Django».
4. Abrir `infrastructure/di.py`.
   Decir: «Este es el único lugar donde se elige el repositorio de Oracle».
5. Ejecutar las pruebas con repositorios falsos, que no usan ni Django ni Oracle:

   ```bash
   python -m unittest veterinaria.tests.test_servicios veterinaria.tests.test_duenos_mascotas veterinaria.tests.test_atenciones
   ```

   **Se ve:** `Ran 70 tests` y `OK`.

**Si preguntan:** qué pasaría si el caso de uso importara el modelo → `defensa.md`, sección 1.

---

## 5–7. CRUD, entidad principal y reglas · 6 min

Cada integrante ejecuta el comando de su entidad. Los tres usan los casos de uso y los repositorios reales contra Oracle, y al final revierten todo. Cada línea del resultado empieza con `OK`.

### Servicios · Jhon

```bash
python manage.py probar_servicios
```

Señalar en la salida:
- Código duplicado, código con formato inválido (debe ser `AAA-00`) y precio negativo.
- **Borrado protegido:** `CON-01` se usa en atenciones, así que no se borra; se desactiva.

### Dueños y mascotas · Pablo

```bash
python manage.py probar_duenos_mascotas
```

Señalar en la salida:
- RUT con dígito verificador inválido, email duplicado y fecha de nacimiento futura.
- **R3:** no se elimina un dueño que tiene mascotas, ni una mascota que tiene atenciones (Rocky).

### Atenciones con detalle · Javier

```bash
python manage.py probar_atenciones
```

Señalar en la salida, en este orden:

| Qué | Qué muestra la salida |
|---|---|
| Atención con 2 líneas en una transacción | total 42000 = 1 × 18000 + 2 × 12000 |
| **R1:** una atención agendada por mascota y día | `AtencionAgendadaMismoDia`. Una atención cancelada no bloquea el día |
| **R2:** solo servicios activos | `ServicioInactivo` con ECO-01. El total se calcula desde el detalle, nunca lo envía el cliente |
| Transiciones válidas | `agendada → realizada → pagada` y `agendada → cancelada` |
| Transiciones rechazadas | `agendada → pagada` y `realizada → cancelada` |
| Borrado | Solo de una atención `agendada`. Su detalle se borra por `ON DELETE CASCADE` |

Después, mostrar en el código:
- R1 en `CrearAtencion`, dentro de `use_cases/atenciones.py`.
- La transacción en `OracleAtencionRepository.crear()`, con `transaction.atomic(using="negocio")`.

**Si preguntan:**
- ¿Qué pasa si falla la segunda línea del detalle? → ROLLBACK de todo: no queda ni la cabecera.
- ¿Cómo se hace la PK compuesta en Django? → `CompositePrimaryKey`.

---

## 8. Panel de administración y roles · Pablo · 3 min

**Hacer y ver:**

1. **Ventana normal:** entrar a `http://localhost:8000/admin/` como **veterinario1**.
   - Se ven las 4 entidades.
   - Al abrir una atención, el detalle aparece abajo como una tabla de solo lectura con el subtotal, y el total no se puede editar.
2. **Ventana de incógnito:** entrar como **recepcion1**.
   - En dueños, mascotas y atenciones puede agregar y editar, pero no hay botón de eliminar.
   - En **Servicios** no aparece «Añadir» y los campos son de solo lectura: recepción no cambia precios.
   - Escribir a mano `http://localhost:8000/admin/veterinaria/serviciomodel/add/` → página **403 Prohibido**.

**Decir:** «Los permisos los asigna el comando `crear_roles`: veterinario tiene los 20 permisos de la app y recepción tiene 11. Se puede ejecutar varias veces sin duplicar nada».

**Si preguntan:** ¿por qué el detalle no tiene su propio admin? → El admin de Django no soporta claves compuestas; por eso se muestra dentro de la atención.

---

## 9. Login con cookie HttpOnly y CSRF · Jhon · 2 min

Pegar los comandos **de a uno** en la terminal 1 (con `runserver` corriendo en la terminal 2) y comentar cada resultado.

```bash
B=http://localhost:8000/api/auth
```

| # | Comando | Se ve | Decir |
|---|---|---|---|
| 1 | `curl -s -c c.txt $B/csrf/` | `Cookie CSRF establecida.` | Primero se pide la cookie `csrftoken`. |
| 2 | `T=$(awk '/csrftoken/{print $7}' c.txt)` | nada | Se guarda el valor para enviarlo en el header. |
| 3 | `curl -s -c c.txt -b c.txt -H "X-CSRFToken: $T" -H "Content-Type: application/json" -d '{"username":"recepcion1","password":"ClaveDemo2026!"}' $B/login/` | id, username y `"rol":"recepcion"` | **El token no viene en el JSON.** |
| 4 | `grep auth_token c.txt` | La línea empieza con `#HttpOnly_` | El token va en una cookie que JavaScript no puede leer (protege de XSS). |
| 5 | `curl -s -b c.txt $B/me/` | `"rol":"recepcion"` | El frontend sabrá el rol sin tocar el token. |
| 6 | `curl -s -w " %{http_code}\n" -b c.txt -X POST $B/logout/` | `403` y `CSRF falló` | Todo POST, PUT o DELETE exige `X-CSRFToken`. |
| 7 | `curl -s -w "%{http_code}\n" -c c.txt -b c.txt -H "X-CSRFToken: $T" -X POST $B/logout/` | `204` | Ahora sí: se cierra la sesión. |
| 8 | `curl -s -w " %{http_code}\n" -b c.txt $B/me/` | `401` | El token se borró en el servidor, no solo en la cookie. |

Al final: `rm c.txt`.

---

## 10. Seguridad y 403 por rol · Jhon y Javier · 2 min

### Secretos fuera del código · Jhon

1. Mostrar `settings.py`, líneas 13–17.
   Decir: «`SECRET_KEY` y `DEBUG` se leen del `.env`. Sin clave, el proyecto no arranca».
2. Comprobar que el `.env` no se sube a git:

   ```bash
   git check-ignore -v .env
   ```

   **Se ve:** la regla `*.env` del `.gitignore`.

### 403 al rol sin permiso · Javier

1. Decir: «En el admin ya lo vimos en el punto 8. Para la API está `api/permissions.py`: `PermisosPorRol` exige el permiso `view_` en GET, `add_` en POST, `change_` en PUT y `delete_` en DELETE».
2. Ejecutar:

   ```bash
   python manage.py test veterinaria.tests.test_permisos -v 2
   ```

   **Se ve:** 5 pruebas OK:
   - Recepción recibe 403 al cambiar o borrar un servicio.
   - Recepción sí puede ver servicios.
   - Veterinario puede cambiar un servicio.
   - Un usuario sin rol recibe 403 incluso al leer.

**Si preguntan:** ¿por qué no es la clase por defecto en `settings.py`? → Exige que la vista tenga `queryset` y las vistas de login no lo tienen. Cada vista de negocio de la semana 5 la va a declarar.

---

**Si preguntan por el puerto de Oracle:** usamos el 1521 con `tcp`; el 2484 exige TLS y algunas redes lo bloquean → `defensa.md`, sección 2.
