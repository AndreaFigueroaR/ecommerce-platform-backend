# Trabajo practico individual - Ingeniería de software 2
## Índice
- [Introducción](#introducción)
- [Mayor desafío en el proyecto](#mayor-desafío-en-el-proyecto)
- [Pre-requisitos para levantar el entorno de desarrollo](#pre-requisitos-para-levantar-el-entorno-de-desarrollo)
- [Comandos para levantar servicios en entorno de desarrollo](#comandos-para-levantar-servicios-en-entorno-de-desarrollo)
- [Ejecución de tests](#ejecución-de-tests)
- [Integración Continua (CI)](#integración-continua-ci)
- [Mejoras a la solución](#mejoras-a-la-solución)
- [Adicionales](#adicionales)
  - [Desafíos opcionales implementados  ](#desafíos-opcionales-implementados)
  - [Manejo de Errores](#manejo-de-errores)


## Introducción
El presente repositorio contiene la implementación de un servicio backend desarrollado como una API REST para una plataforma de eCommerce como solución al desafío propuesto, el cual para respuestas de error sigue el estándar [RFC 7807 (Problem Details for HTTP APIs)](https://datatracker.ietf.org/doc/html/rfc7807). El backend está compuesto por el ASGI server Uvicorn y el framework FastAPI el cual está organizado en capas (controllers, services, domain y dtos). Además, se empleó una base de datos relacional (PostgreSQL) para la persistencia, gestionada desde la aplicación mediante el ORM SQLAlchemy. La orquestación de la base de datos y el servicio se implementó mediante Docker compose. Además se empleó una base de datos efímera para los tests (implementados con la librería [pytest](https://docs.pytest.org/en/stable/)) separada de la base de datos principal.

## Mayor desafío en el proyecto
El principal desafío fue la configuración  y comprensión de los distintos entornos de ejecución, así como sus necesidades en términos de configuración y orquestación. Particularmente entender que las variables de entorno del "entorno de producción" (que incluirían credenciales de la base de datos) no las tendría ahora localmente ni las debería de usar en docker compose cuando levantaba la infraestructura localmente. Sino más bien, en caso de usar el servicio en un entorno de producción, las variables de entorno tendrían que ser gestionadas en el orquestador en la nube.

## Pre-requisitos para levantar el entorno de desarrollo

Para levantar el entorno de desarrollo, incluyendo la base de datos local + backend, el único requerimiento es tener instalado:
- Docker (para crear y correr los contenedores).
- Docker Compose (la herramienta que orquesta y levanta la base de datos y la API).
Pues el resto de las dependencias: pyhton, pip, fastapi, uvicorn, sqlalchemy,psycopg2-binary, structlog, pydantic-settings; están incluidas en los respectivos contenedores (ver [Dockerfile](Dockerfile)) o bien instaladas en los contenedores (ver [requirements.txt](requirements.txt))

> Los pre-requisitos para ejecutar tests localmente son los mismos que para levantar el entorno de desarrollo.

## Comandos para levantar servicios en entorno de desarrollo
### Construcción de la imagen Docker

```bash
docker build -t ecommerce-platform-backend .
```
### Levantando la base de datos y el servicio backend mediante docker compose

```bash
docker compose -f compose.yaml --env-file .env.example up -d --remove-orphans
```

## Ejecución de tests
La ejecución de tests está completamente dockerizada mediante [`compose.test.yml`](compose.test.yml). Con un solo comando se levanta una base de datos efímera, se instalan las dependencias de testing y se ejecuta `pytest`:

```bash
docker compose -f compose.test.yml --env-file .env.test up --build --abort-on-container-exit --remove-orphans
```

> **Nota:** El contenedor de testing monta el código fuente del host como volumen (`.:/app`), por lo que cualquier cambio en el código o tests se refleja al volver a ejecutar el comando sin necesidad de reconstruir la imagen.

## Integración Continua (CI)

### ¿Cómo funciona?

El proyecto incluye un workflow de GitHub Actions (`.github/workflows/tests.yml`) que se ejecuta automáticamente en cada **push** o **pull request** a la rama `main`.

El pipeline realiza los siguientes pasos:

1. **Levanta una base de datos efímera** — Un contenedor PostgreSQL 17 se provisiona como *service container* de GitHub Actions, configurado con las credenciales de `.env.test`. Incluye un healthcheck que asegura que la DB esté aceptando conexiones antes de ejecutar los tests.
2. **Instala dependencias** — Se instalan las dependencias del proyecto y de testing definidas en `requirements-test.txt`.
3. **Ejecuta los tests** — Se ejecuta `pytest` contra la base de datos efímera. Cada test trabaja con tablas limpias gracias al `TRUNCATE` automático entre tests (configurado en `tests/conftest.py`).

La base de datos es completamente efímera: se crea al inicio del job y se destruye automáticamente al finalizar, sin dejar estado residual.

### Adaptación para producción

Para adaptar el pipeline a un entorno de producción, se deberían considerar los siguientes cambios:

| Aspecto | CI (actual) | Producción |
|---|---|---|
| **Base de datos** | Service container efímero | Instancia gestionada (ej: AWS RDS, Cloud SQL) |
| **Credenciales** | Hardcodeadas en `.env.test` | GitHub Secrets / Vault |
| **Deploy** | No incluido | Agregar un job de deploy condicional (`if: github.ref == 'refs/heads/main'`) |
| **Imagen Docker** | No se construye | Construir y pushear a un registry (GHCR, ECR, etc.) |
| **Migraciones** | `create_all` automático | Usar Alembic con migraciones versionadas |
## Mejoras a la solución
TODO: ¿Hay espacio para mejorar tu solución? Elaborar...
## Adicionales
### Respecto al manejo de Errores

La implementación intercepta errores en tres niveles, registrados en `app/main.py`:

| Capa | Mecanismo | Escenario | Código HTTP |
|---|---|---|---|
| **Validación** | `@app.exception_handler(RequestValidationError)` | JSON inválido, campos faltantes, validaciones de Pydantic (ej: `price < 0.01`) | 400 |
| **Excepciones HTTP** | `@app.exception_handler(HTTPException)` | Errores lanzados explícitamente en los routers (ej: `raise HTTPException(404)`) | Variable |
| **Errores internos** | `@app.middleware("http")` | Cualquier excepción no capturada por las capas anteriores | 500 |
### Desafíos opcionales implementados
De la consigna se implementaron los desafíos opcionales:
1. Implementación de [middleware para manejo de errores](app/errors/handlers.py).
2. [Mejoras a la solución](#mejoras-a-la-solución).
3. Uso de [docker compose](compose.yaml) para orquestar la base de datos y el servicio backend.
4. CI/CD con [GitHub Actions] para tests(.github/workflows/tests.yml) y la [documentación de cómo funciona y cómo se podría adaptar para producción](#integración-continua-ci). 
