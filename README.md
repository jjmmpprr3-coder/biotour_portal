# BioTour · Portal Público y Gestión

Sistema web de BioTour para la Provincia del Biobío, desarrollado por el **Grupo 4** del Proyecto Integrado (TIHV43) de INACAP Sede Los Ángeles, subdivisión **Portal Público y Gestión**.

El sistema permite que los viajeros descubran alojamientos y actividades de emprendedores locales, que los emprendedores se afilien a BioTour con un plan mensual y que BioTour administre solicitudes, membresías, contenido y calidad del servicio. Las reservas y su pago forman parte del **módulo de Reservas**, desarrollado por otra subdivisión, con el que este sistema se integra mediante una API.

## Tecnologías

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.13 |
| Framework | Django 4.2 LTS (patrón MVT, equivalente a MVC) |
| Base de datos relacional | MariaDB 10.4 (XAMPP 8.2), administrada con phpMyAdmin |
| Datos no estructurados | Fotos, videos y documentos en Backblaze B2 (compatible con S3), bucket privado con URLs firmadas, mediante django-storages |
| API de integración | Django REST Framework, con token Bearer |
| Pago de membresías | Mercado Pago (con modo simulado para desarrollo) |
| Servidor de producción | Waitress (WSGI) y WhiteNoise para archivos estáticos |
| Idiomas | Español, inglés y portugués |
| Pruebas | Pruebas automatizadas de Django y pruebas de carga con k6 |
| Seguridad | Argon2, protección CSRF, control de acceso por rol en el servidor, validación de entradas y encabezados de seguridad |

## Instalación paso a paso (Windows)

### 1. Programas necesarios

1. **XAMPP** con MySQL/MariaDB: <https://www.apachefriends.org/es/>
2. **Python 3.13**: <https://www.python.org/downloads/> (en el instalador, marcar **"Add python.exe to PATH"**).
3. **Visual Studio Code**: <https://code.visualstudio.com/>
4. **Git**: <https://git-scm.com/download/win>
5. **k6** (solo para la prueba de carga): <https://grafana.com/docs/k6/latest/set-up/install-k6/>

### 2. Base de datos

1. Abrir el panel de control de XAMPP y presionar **Start** en **MySQL** (y en **Apache** para usar phpMyAdmin).
2. Entrar a <http://localhost/phpmyadmin>, pestaña **Bases de datos**.
3. Crear una base vacía llamada `biotour_portal` con cotejamiento **utf8mb4_unicode_ci**.

Las tablas **no se crean a mano**: Django las crea en el paso 5.

### 3. Proyecto

Abrir la carpeta del proyecto en Visual Studio Code y, en **Terminal > Nueva terminal**, ejecutar:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 4. Configurar el archivo .env

El archivo `.env` guarda la configuración y las claves de cada equipo. **Nunca se sube a GitHub.** Abrirlo y completar:

| Grupo | Variables | Qué poner |
|---|---|---|
| Django | `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_SSL_REDIRECT` | Clave secreta; `1` para desarrollo o `0` para producción; hosts permitidos; `1` para redirigir a HTTPS en un servidor real |
| Base de datos | `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Datos de MariaDB (en XAMPP, usuario `root` sin contraseña por defecto) |
| Almacenamiento | `USE_OBJECT_STORAGE` y variables `OBJECT_STORAGE_...` | `0` para guardar archivos en el PC; `1` para usar el bucket de Backblaze B2 con sus llaves |
| Correo | `EMAIL_BACKEND` | Por defecto los correos se muestran en la terminal |
| Pago de membresías | `PASARELA_PAGO`, `MERCADOPAGO_ACCESS_TOKEN`, `SITIO_URL` | `SIMULADA` para desarrollo o `MERCADO_PAGO` |
| Módulo de Reservas | `RESERVAS_API_TOKEN` | Token compartido con el módulo de Reservas |

Para generar `DJANGO_SECRET_KEY` y `RESERVAS_API_TOKEN`, ejecutar este comando una vez por cada valor y copiar el resultado:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 5. Crear las tablas y el administrador

```bash
python manage.py migrate
python manage.py createsuperuser
```

`migrate` crea las tablas, las restricciones, los disparadores y los datos iniciales (comunas, categorías, intereses, políticas de cancelación y planes). `createsuperuser` crea la cuenta de administrador de BioTour.

### 6. Ejecutar (modo desarrollo)

```bash
python manage.py runserver
```

Abrir <http://127.0.0.1:8000> en el navegador.

### 7. Modo producción

1. En el archivo `.env`, cambiar a `DJANGO_DEBUG=0`. Para probar en el propio PC sin HTTPS, agregar `DJANGO_SSL_REDIRECT=0`.
2. Juntar los estilos e imágenes del sitio:

   ```bash
   python manage.py collectstatic --noinput
   ```

3. Iniciar el servidor de producción:

   ```bash
   waitress-serve --listen=127.0.0.1:8000 config.wsgi:application
   ```

En modo producción, WhiteNoise entrega los estilos comprimidos, los errores no muestran información interna del sistema y las cookies de sesión son seguras. Por eso el inicio de sesión requiere HTTPS en un servidor real.

Para volver a desarrollo: `DJANGO_DEBUG=1` en el `.env` y `python manage.py runserver`.

### Problemas frecuentes

| Mensaje | Solución |
|---|---|
| `Can't connect to MySQL server` | MySQL no está encendido en XAMPP. |
| `Access denied for user 'root'` | Revisar `DB_PASSWORD` en el archivo `.env`. |
| `Unknown database 'biotour_portal'` | Falta crear la base vacía (paso 2). |
| `No module named ...` | Falta activar el entorno virtual (`venv\Scripts\activate`) o instalar las librerías. |
| La página se ve sin estilos en modo producción | Falta ejecutar `collectstatic` (paso 7). |

## Pruebas

Pruebas automatizadas (184 pruebas en 10 módulos):

```bash
python manage.py test
```

Al final debe aparecer `Ran 184 tests` y `OK`.

Prueba de carga con k6 (50 usuarios virtuales), con el servidor encendido en otra terminal:

```bash
k6 run pruebas_carga/carga_portal.js
```

## API para el módulo de Reservas

La API permite que el módulo de Reservas consulte la información de los emprendimientos publicados. Cada solicitud debe enviar el encabezado `Authorization: Bearer <RESERVAS_API_TOKEN>`, y la API limita la cantidad de solicitudes por minuto.

Rutas disponibles:

| Método | Ruta | Uso | Token |
|---|---|---|---|
| GET | `/api/v1/estado/` | Comprobar que el servicio está disponible | No |
| GET | `/api/v1/emprendimientos/` | Listar los emprendimientos formales publicados que pueden recibir reservas | Sí |
| GET | `/api/v1/emprendimientos/<id>/` | Detalle de un emprendimiento formal (incluye `acepta_reservas`) | Sí |
| POST | `/api/v1/resenas/` | Recibir la reseña de una reserva terminada; queda pendiente de moderación (definida en `apps/calidad/urls.py`) | Sí |

El límite es de 120 solicitudes por minuto y las respuestas son solo en formato JSON.

## Seguridad

- Contraseñas guardadas con Argon2.
- Protección CSRF en todos los formularios.
- Control de acceso por rol en el servidor: un usuario sin permiso recibe "acceso denegado" (403).
- Encabezados de seguridad (X-Frame-Options, nosniff, Referrer-Policy).
- En producción: cookies seguras, redirección a HTTPS y HSTS.
- Documentos y fotos en un bucket privado, con enlaces firmados de duración limitada.

## Estructura del proyecto

```
biotour_portal/
├── config/              Configuración general (settings, rutas, WSGI)
├── apps/
│   ├── cuentas/         Usuarios, roles e inicio de sesión
│   ├── catalogos/       Comunas, categorías, intereses y políticas de cancelación
│   ├── afiliacion/      Planes, solicitudes de afiliación y enlaces de corrección
│   ├── emprendimientos/ Emprendimientos formales e informales, fotos, videos y documentos
│   ├── membresias/      Suscripciones y pagos de membresía
│   ├── contenido/       Portada, banners y eventos
│   ├── calidad/         Reseñas y seguimiento por baja calificación
│   ├── avisos/          Reservada para notificaciones (sin modelos ni vistas por ahora)
│   ├── estadisticas/    Visitas y búsquedas
│   ├── portal/          Páginas públicas para el viajero
│   ├── panel/           Panel de administración de BioTour
│   └── api/             API REST para el módulo de Reservas
├── templates/           Plantillas HTML
├── static/              Estilos e imágenes
├── locale/              Traducciones (inglés y portugués)
├── pruebas_carga/       Script de la prueba de carga con k6
└── logs/                Registro de eventos del sistema
```

## Emprendimientos formales e informales

La tabla `emprendimiento` guarda lo común a todos. Cada emprendimiento tiene además un registro en **una** de dos tablas:

- `emprendimiento_formal`: con inicio de actividades verificado por BioTour. Puede tener modalidades, reservas y pago en línea (módulo de Reservas).
- `emprendimiento_informal`: sin inicio de actividades. Solo se publica un perfil general con contacto por WhatsApp, sin reservas ni pasarela de pago, según la Ley 21.713.

Dos disparadores en la base de datos impiden que un emprendimiento quede registrado en ambas tablas.

## Trabajo en equipo con Git

1. Antes de empezar: **Pull** (traer los cambios del resto del equipo).
2. Hacer los cambios asignados en el tablero Kanban (Microsoft Planner).
3. **Commit** con un mensaje que indique la tarea, por ejemplo: `T03: filtro por comuna y categoría`.
4. **Push** para subir los cambios.

## Equipo

| Integrante | Rol XP |
|---|---|
| Joaquín Alonso Erices Godoy | Gestor y Tracker |
| Claudio Javier Iturra Corvalán | Coach |
| Jonathan Moisés Pérez Romero | Tester |
| Cenel Alcide | Programador |

Docente: Jonathan Edward Garrido Rebolledo.

Metodología XP + Kanban. Todos los integrantes programan en parejas.
