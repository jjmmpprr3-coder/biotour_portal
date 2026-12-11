# BioTour · Portal Público y Gestión

Sistema web de BioTour para la Provincia del Biobío, desarrollado por el **Grupo 4** del Proyecto Integrado (TIHV43) de INACAP, subdivisión **Portal Público y Gestión**.

El sistema permite que los viajeros descubran alojamientos y actividades de emprendedores locales, que los emprendedores se afilien a BioTour con un plan mensual y que BioTour administre solicitudes, membresías, contenido y calidad del servicio. Las reservas y su pago forman parte del **módulo de Reservas**, desarrollado por otra subdivisión, con el que este sistema se integra.

## Tecnologías

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.12 o 3.13 |
| Framework | Django 4.2 LTS (patrón MVT, equivalente a MVC) |
| Base de datos relacional | MySQL / MariaDB (XAMPP) |
| Datos no estructurados | Fotos, videos y documentos en almacenamiento de objetos (Cloudflare R2 / S3) con django-storages |
| API de integración | Django REST Framework |
| Pago de membresías | Mercado Pago (con modo simulado para desarrollo) |
| Seguridad | Argon2, protección CSRF, control de acceso por rol en el servidor, validación de entradas |

## Instalación paso a paso (Windows)

### 1. Programas necesarios

1. **XAMPP** con MySQL/MariaDB: <https://www.apachefriends.org/es/>
2. **Python 3.12 o 3.13**: <https://www.python.org/downloads/> (en el instalador, marcar **"Add python.exe to PATH"**).
3. **Visual Studio Code**: <https://code.visualstudio.com/>
4. **Git**: <https://git-scm.com/download/win>

### 2. Base de datos

1. Abrir el panel de control de XAMPP y presionar **Start** en **MySQL** (y en **Apache** para usar phpMyAdmin).
2. Entrar a <http://localhost/phpmyadmin>, pestaña **Bases de datos**.
3. Crear una base vacía llamada `biotour_portal` con cotejamiento **utf8mb4_unicode_ci**.

Las tablas **no se crean a mano**: Django las crea en el paso 4.

### 3. Proyecto

Abrir la carpeta del proyecto en Visual Studio Code y, en **Terminal > Nueva terminal**, ejecutar:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Si XAMPP tiene una contraseña para el usuario `root`, escribirla en el archivo `.env` (línea `DB_PASSWORD=`).

### 4. Crear las tablas y el administrador

```bash
python manage.py migrate
python manage.py createsuperuser
```

`migrate` crea las tablas, las restricciones, los disparadores y los datos iniciales (comunas, categorías, intereses, políticas de cancelación y planes). `createsuperuser` crea la cuenta de administrador de BioTour.

### 5. Ejecutar

```bash
python manage.py runserver
```

Abrir <http://127.0.0.1:8000> en el navegador.

### Problemas frecuentes

| Mensaje | Solución |
|---|---|
| `Can't connect to MySQL server` | MySQL no está encendido en XAMPP. |
| `Access denied for user 'root'` | Revisar `DB_PASSWORD` en el archivo `.env`. |
| `Unknown database 'biotour_portal'` | Falta crear la base vacía (paso 2). |
| `No module named ...` | Falta activar el entorno virtual (`venv\Scripts\activate`) o instalar las librerías. |

## Estructura del proyecto

```
biotour_portal/
├── config/              Configuración general (settings, rutas)
├── apps/
│   ├── cuentas/         Usuarios, roles e inicio de sesión
│   ├── catalogos/       Comunas, categorías, intereses y políticas de cancelación
│   ├── afiliacion/      Planes, solicitudes de afiliación y enlaces de corrección
│   ├── emprendimientos/ Emprendimientos formales e informales, fotos, videos y documentos
│   ├── membresias/      Suscripciones y pagos de membresía
│   ├── contenido/       Portada, banners y eventos
│   ├── calidad/         Seguimiento por baja calificación
│   ├── avisos/          Notificaciones, auditoría y configuración
│   ├── estadisticas/    Visitas y búsquedas
│   ├── portal/          Páginas públicas para el viajero
│   ├── panel/           Panel de administración de BioTour
│   └── api/             API REST para el módulo de Reservas
├── templates/           Plantillas HTML
├── static/              Estilos e imágenes
└── logs/                Registro de eventos del sistema
```

## Emprendimientos formales e informales

La tabla `emprendimiento` guarda lo común a todos. Cada emprendimiento tiene además un registro en **una** de dos tablas:

- `emprendimiento_formal`: con inicio de actividades verificado por BioTour. Puede tener modalidades, reservas y pago en línea (módulo de Reservas).
- `emprendimiento_informal`: sin inicio de actividades. Solo se publica un perfil general con contacto por WhatsApp, sin reservas ni pasarela de pago, según la Ley 21.713.

Dos disparadores en la base de datos impiden que un emprendimiento quede registrado en ambas tablas.

## Trabajo en equipo con Git

1. Antes de empezar: **Pull** (traer los cambios del resto del equipo).
2. Hacer los cambios asignados en el tablero Kanban.
3. **Commit** con un mensaje que indique la tarea, por ejemplo: `T03: filtro por comuna y categoría`.
4. **Push** para subir los cambios.

## Equipo

| Integrante | Rol XP |
|---|---|
| Joaquín Erices | Gestor y Tracker |
| Claudio Iturra | Coach |
| Jonathan Pérez | Tester |
| Cenel Alcide | Programador |

Todos los integrantes programan en parejas.
