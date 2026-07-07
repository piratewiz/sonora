# Sonora

Sonora es una API construida con **FastAPI** que simula el backend de un servicio de streaming musical al estilo Spotify: artistas, álbumes, tracks, playlists y usuarios, con la posibilidad de nutrir esos datos desde la API real de Spotify o desde un proveedor simulado (mock).

> ⚠️ **Proyecto ficticio / de práctica.** Sonora es un proyecto personal de aprendizaje para practicar arquitectura backend con FastAPI, SQLAlchemy async y patrones de diseño (repositorios, servicios, inyección de dependencias). **No está pensado para producción**, no tiene garantías de seguridad, escalabilidad ni mantenimiento a largo plazo, y actualmente muchos módulos son *scaffolding* (esqueletos vacíos) pendientes de implementación.

## Estado actual del proyecto

El proyecto está en construcción. Ya existe una base de datos modelada y algunos repositorios funcionales, pero la capa de API, servicios, seguridad e integraciones todavía son archivos vacíos que sirven como esqueleto de la arquitectura planeada:

| Módulo | Estado |
|---|---|
| `app/models/` | ✅ Implementado (User, Artist, Album, Track, Playlist) |
| `app/repositories/` | 🟡 Parcial (`base`, `artist`, `playlist` implementados; `album`, `track`, `user` pendientes) |
| `app/core/config.py`, `app/core/database.py` | ✅ Implementado |
| `app/core/security.py`, `app/core/exceptions.py` | ⬜ Pendiente |
| `app/api/`, `app/services/`, `app/integrations/`, `app/schemas/*` (auth, user, playlist), `tests/` | ⬜ Pendiente (archivos vacíos) |
| Migraciones Alembic | ✅ Esquema inicial generado |
| Docker | 🟡 Solo Postgres vía `docker-compose.yml`; falta el `Dockerfile` de la app |

## En qué consiste

La idea es exponer una API REST para:

- Gestionar **usuarios** con autenticación (JWT + hashing con Argon2).
- Consultar **artistas, álbumes y tracks**.
- Crear y gestionar **playlists** (añadir/quitar tracks, reordenar posiciones).
- **Ingestar datos musicales** desde Spotify (vía su API oficial) o desde un proveedor *mock* para desarrollo sin depender de credenciales externas.

## Dependencias principales

Definidas en [pyproject.toml](pyproject.toml) (requiere **Python 3.14+**):

- **FastAPI** (`fastapi[standard]`) — framework web
- **SQLAlchemy 2.0** (modo async) + **asyncpg** — ORM y driver de PostgreSQL
- **Alembic** — migraciones de base de datos
- **Pydantic Settings** — configuración vía variables de entorno
- **PyJWT** — tokens de autenticación
- **pwdlib[argon2]** — hashing de contraseñas
- **httpx** — cliente HTTP (para la integración con Spotify)

El proyecto usa [uv](https://docs.astral.sh/uv/) como gestor de paquetes (existe `uv.lock`), aunque también se incluye un `requirements.txt` exportado por compatibilidad.

## Cómo ejecutar el proyecto

### 1. Clonar e instalar dependencias

Con `uv` (recomendado):

```bash
uv sync
```

O con `pip`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurar variables de entorno

Copia la plantilla y ajusta los valores:

```bash
cp .env.example .env
```

Variables relevantes (ver [app/core/config.py](app/core/config.py)):

| Variable | Descripción | Por defecto |
|---|---|---|
| `DEBUG` | Activa el echo de SQL y modo debug | `False` |
| `DATABASE_URL` | Cadena de conexión async a PostgreSQL | *(requerido)* |
| `SECRET_KEY` | Clave secreta para firmar JWT | *(requerido)* |
| `MUSIC_PROVIDER` | `mock` o `spotify` | `mock` |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | Credenciales de la API de Spotify | *(opcional si se usa `mock`)* |

### 3. Levantar la base de datos

```bash
docker compose up -d
```

Esto arranca un contenedor de **PostgreSQL 18** en `localhost:5432` (usuario `postgres`, base `sonora`).

### 4. Aplicar migraciones

```bash
alembic upgrade head
```

### 5. Ejecutar la API

```bash
fastapi dev main.py
```

La API quedará disponible en `http://localhost:8000`, con documentación interactiva en `http://localhost:8000/docs`. El endpoint `/health` sirve para comprobar que el servicio está en pie.

## Arquitectura

El proyecto sigue una arquitectura en capas (**API → Servicios → Repositorios → Modelos**), pensada para mantener la lógica de negocio separada del acceso a datos y de la capa HTTP:

```
Cliente HTTP
   │
   ▼
app/api/        (routers FastAPI: reciben la petición, validan con schemas)
   │
   ▼
app/services/    (lógica de negocio: orquesta repositorios e integraciones)
   │
   ▼
app/repositories/ (acceso a datos: consultas SQLAlchemy sobre los modelos)
   │
   ▼
app/models/      (entidades SQLAlchemy mapeadas a las tablas de Postgres)
```

**¿Por qué esta separación?**

- **Repositorios** aíslan las consultas SQL de la lógica de negocio, para poder testear los servicios simulando repositorios sin tocar la base de datos real.
- **Servicios** concentran las reglas de negocio (p. ej. "no se puede añadir dos veces el mismo track a una playlist") sin mezclarlas con el parseo de HTTP.
- **Schemas** (Pydantic) definen los contratos de entrada/salida de la API, desacoplados de los modelos de base de datos.
- **Integraciones** (`app/integrations/`) aíslan proveedores externos (Spotify) detrás de un *protocolo* (interfaz), permitiendo alternar entre la API real y un *mock* mediante la variable `MUSIC_PROVIDER`, sin que el resto de la app sepa la diferencia.

## Docker

Actualmente `docker-compose.yml` solo define el servicio de **base de datos**:

```yaml
services:
  db:
    image: postgres:18-alpine
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
```

Esto permite desarrollar la API localmente (con `fastapi dev`) mientras Postgres corre en un contenedor. El `Dockerfile` de la aplicación existe como archivo reservado pero **todavía no está implementado**; cuando se complete, el objetivo es añadir un servicio `api` al `docker-compose.yml` para levantar todo el stack (app + base de datos) con un solo comando.

## Base de datos

- **Motor:** PostgreSQL (18, vía Docker en desarrollo).
- **Acceso:** SQLAlchemy 2.0 en modo **asíncrono** (`asyncpg` como driver), con un `AsyncSession` por request gestionado en [app/core/database.py](app/core/database.py).
- **Migraciones:** Alembic, con una convención de nombres determinista para índices y constraints (`ix_`, `uq_`, `fk_`, `pk_`), necesaria para que las migraciones autogeneradas sean estables entre entornos.
- **Esquema actual** (ver la migración inicial en `alembic/versions/`):
  - `users` — cuentas de usuario
  - `artists` — artistas musicales
  - `albums` — álbumes (con tipo: álbum, single o recopilatorio)
  - `tracks` — canciones, vinculadas a un álbum
  - `track_artists` — relación N:N entre tracks y artistas (colaboraciones)
  - `playlists` — listas de reproducción de un usuario
  - `playlist_tracks` — relación N:N entre playlists y tracks, con posición y fecha de adición

## Qué vas a encontrar en cada carpeta

- **`app/api/`** — Routers de FastAPI (v1) para auth, usuarios, artistas, álbumes, tracks, playlists, búsqueda y administración, más las dependencias compartidas (`deps.py`) como la inyección de la sesión de base de datos o el usuario autenticado. *(actualmente en blanco, pendientes de implementar)*.
- **`app/core/`** — Configuración transversal: settings (`config.py`), conexión a base de datos (`database.py`), seguridad/JWT (`security.py`) y manejo centralizado de excepciones (`exceptions.py`).
- **`app/models/`** — Entidades SQLAlchemy que representan las tablas: `User`, `Artist`, `Album`, `Track`, `Playlist`/`PlaylistTrack`, junto con mixins compartidos (p. ej. `TimestampMixin` para `created_at`/`updated_at`).
- **`app/integrations/spotify/`** — Cliente para consumir la API de Spotify (`client.py`), una implementación *mock* para desarrollo sin credenciales (`mock.py`) y el `protocol.py` que define la interfaz común entre ambos, permitiendo intercambiarlos según `MUSIC_PROVIDER`.
- **`app/repositories/`** — Capa de acceso a datos: una clase base genérica (`BaseRepository`) con operaciones CRUD comunes, extendida por repositorios específicos (`ArtistRepository`, `PlaylistRepository`, etc.) con consultas propias de cada entidad.
- **`app/schemas/`** — Modelos Pydantic para validar/serializar las peticiones y respuestas de la API (independientes de los modelos de base de datos), incluyendo utilidades comunes como `Page` para paginación.
- **`app/services/`** — Lógica de negocio que orquesta repositorios e integraciones externas (p. ej. `ingest.py` para importar catálogo musical, `auth.py` para login/registro, `playlist.py` para las reglas de negocio de las playlists).
- **`tests/`** — Pruebas (pendientes de escribir) con `conftest.py` como punto de configuración de fixtures, y archivos de test por dominio (`test_auth.py`, `test_playlists.py`).

## Roadmap / pendiente

- Implementar routers de `app/api/v1/`.
- Completar seguridad (hashing, JWT, dependencias de autenticación).
- Completar repositorios de `album`, `track` y `user`.
- Implementar servicios de negocio y la integración real/mock con Spotify.
- Escribir la suite de tests.
- Definir el `Dockerfile` de la aplicación y añadirla al `docker-compose.yml`.
