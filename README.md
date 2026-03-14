# Trabajo practico individual - Ingeniería de software 2
## Índice
- [Introducción](#introducción)
- [Manejo centralizado de errores (RFC 7807)](#manejo-centralizado-de-errores-rfc-7807)
- [Integración Continua (CI)](#integración-continua-ci)

## Introducción
Esta solución consiste en un servicio backend desarrollado como una API REST para una plataforma de eCommerce, encargado de gestionar el catálogo de productos y el ciclo de vida de los carritos de compras de los usuarios. La arquitectura se basa en principios de microservicios contenerizados, utilizando una base de datos relacional para la persistencia y asegurando la portabilidad mediante el uso de variables de entorno y Docker. El sistema garantiza respuestas estandarizadas bajo el estándar RFC 7807 y cumple con los requisitos de integración continua y despliegue automatizado.

## Manejo centralizado de errores (RFC 7807)

Todas las respuestas de error de la API siguen el estándar [RFC 7807 (Problem Details for HTTP APIs)](https://datatracker.ietf.org/doc/html/rfc7807), implementado de forma centralizada en `app/main.py`.

### Formato de respuesta

Cada error devuelve un `Content-Type: application/problem+json` con el siguiente body:

```json
{
  "type": "about:blank",
  "title": "Not Found",
  "status": 404,
  "detail": "Product not found",
  "instance": "/products/999"
}
```

### Capas de manejo

La implementación intercepta errores en tres niveles, registrados en `app/main.py`:

| Capa | Mecanismo | Escenario | Código HTTP |
|---|---|---|---|
| **Validación** | `@app.exception_handler(RequestValidationError)` | JSON inválido, campos faltantes, validaciones de Pydantic (ej: `price < 0.01`) | 400 |
| **Excepciones HTTP** | `@app.exception_handler(HTTPException)` | Errores lanzados explícitamente en los routers (ej: `raise HTTPException(404)`) | Variable |
| **Errores internos** | `@app.middleware("http")` | Cualquier excepción no capturada por las capas anteriores | 500 |

### Flujo de un error

```
Request → Middleware (catch-all) → FastAPI Router → Exception Handler
                                        ↓
                              Pydantic valida el body
                                        ↓
                              Si falla → RequestValidationError → Handler → 400
                              Si pasa  → Lógica del endpoint
                                        ↓
                              raise HTTPException(404) → Handler → 404
                              raise Exception()        → Middleware → 500
```

## Integración Continua (CI)

### ¿Cómo funciona?

El proyecto incluye un workflow de GitHub Actions (`.github/workflows/tests.yml`) que se ejecuta automáticamente en cada **push** o **pull request** a la rama `main`.

El pipeline realiza los siguientes pasos:

1. **Levanta una base de datos efímera** — Un contenedor PostgreSQL 17 se provisiona como *service container* de GitHub Actions, configurado con las credenciales de `.env.test`. Incluye un healthcheck que asegura que la DB esté aceptando conexiones antes de ejecutar los tests.
2. **Instala dependencias** — Se instalan las dependencias del proyecto y de testing definidas en `requirements-test.txt`.
3. **Ejecuta los tests** — Se ejecuta `pytest` contra la base de datos efímera. Cada test trabaja con tablas limpias gracias al `TRUNCATE` automático entre tests (configurado en `tests/conftest.py`).

La base de datos es completamente efímera: se crea al inicio del job y se destruye automáticamente al finalizar, sin dejar estado residual.

### Ejecución local de tests

Para correr los tests localmente:

```bash
# 1. Levantar la base de datos de testing
docker compose --env-file .env.test up -d db

# 2. Ejecutar los tests
pytest --tb=short -v

# 3. (Opcional) Bajar la base de datos al terminar
docker compose --env-file .env.test down -v
```

### Adaptación para producción

Para adaptar el pipeline a un entorno de producción, se deberían considerar los siguientes cambios:

| Aspecto | CI (actual) | Producción |
|---|---|---|
| **Base de datos** | Service container efímero | Instancia gestionada (ej: AWS RDS, Cloud SQL) |
| **Credenciales** | Hardcodeadas en `.env.test` | GitHub Secrets / Vault |
| **Deploy** | No incluido | Agregar un job de deploy condicional (`if: github.ref == 'refs/heads/main'`) |
| **Imagen Docker** | No se construye | Construir y pushear a un registry (GHCR, ECR, etc.) |
| **Migraciones** | `create_all` automático | Usar Alembic con migraciones versionadas |