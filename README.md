# Trabajo Práctico Individual - Ingeniería de Software 2

## Índice
- [Introducción](#introducción)
- [Mayor desafío en el proyecto](#mayor-desafío-en-el-proyecto)
- [Pre-requisitos para levantar el entorno de desarrollo](#pre-requisitos-para-levantar-el-entorno-de-desarrollo)
- [Comandos para levantar servicios en entorno de desarrollo](#comandos-para-levantar-servicios-en-entorno-de-desarrollo)
- [Ejecución de tests](#ejecución-de-tests)
- [Integración Continua (CI)](#integración-continua-ci)
- [Mejoras a la solución](#mejoras-a-la-solución)
- [Adicionales](#adicionales)
  - [Desafíos opcionales implementados](#desafíos-opcionales-implementados)
  - [Manejo de Errores](#manejo-de-errores)

---

## Introducción
El presente repositorio contiene la implementación de un servicio backend desarrollado como una API REST para una plataforma de eCommerce. La arquitectura está organizada en capas (Controllers, Services, Domain y DTOs) sobre el framework asíncrono FastAPI y el servidor Uvicorn. Para la persistencia de datos se empleó PostgreSQL gestionado mediante el ORM SQLAlchemy, donde además **se ha implementado el control de concurrencia mediante Pessimistic Locking (Bloqueo Pesimista)** utilizando instrucciones `SELECT ... FOR UPDATE` a nivel de base de datos. Esto asegura la integridad de la información en escenarios con un gran volumen de peticiones simultáneas sobre recursos críticos, previniendo condiciones de carrera (Race Conditions) sin alterar el contrato original de la API. Toda la infraestructura (base de datos y aplicación) se encuentra contenerizada y orquestada con Docker Compose para garantizar su portabilidad. Además, la API implementa respuestas de error estandarizadas bajo el formato [RFC 7807 (Problem Details for HTTP APIs)](https://datatracker.ietf.org/doc/html/rfc7807).

## Mayor desafío en el proyecto
El principal desafío técnico fue comprender y gestionar correctamente el aislamiento entre los distintos entornos de ejecución (Desarrollo, Testing y Producción). Particularmente, requirió un cambio de paradigma entender que las variables de configuración y credenciales sensibles no deben acoplarse al código fuente ni a las imágenes de Docker. Implementar una inyección segura de variables de entorno, de modo que el orquestador (como Docker Compose localmente o un servicio Cloud en producción) sea el único responsable de proveer estos datos, fue clave para lograr una arquitectura limpia y segura.

## Pre-requisitos para levantar el entorno de desarrollo
Para levantar el ecosistema completo (base de datos y API), los únicos requerimientos en el sistema host son:
- **Docker:** Para la creación y ejecución de contenedores.
- **Docker Compose:** Para la orquestación de los servicios.

*Nota: Todas las dependencias del lenguaje (Python 3.12, FastAPI, SQLAlchemy, Structlog, etc.) se instalan y resuelven de manera aislada dentro de los contenedores, por lo que no es necesario instalarlas en la máquina local.*

## Comandos para levantar servicios en entorno de desarrollo

### 1. Construcción de la imagen Docker
```bash
docker build -t ecommerce-platform-backend .
```

### 2. Levantar la infraestructura
Ejecute el siguiente comando para levantar la base de datos y la API en segundo plano:
```bash
docker compose -f compose.yaml --env-file .env.example up -d --remove-orphans
```

## Ejecución de tests
La suite de pruebas (implementada con [pytest](https://docs.pytest.org/en/stable/)) se encuentra completamente dockerizada mediante [`compose.test.yml`](compose.test.yml). 

Con un solo comando se levanta una base de datos efímera aislada, se instalan las dependencias de testing y se ejecutan las pruebas:
```bash
docker compose -f compose.test.yml --env-file .env.test up --build --abort-on-container-exit --remove-orphans
```

## Integración Continua (CI)

### ¿Cómo funciona?
El proyecto incluye un pipeline automatizado mediante GitHub Actions (`.github/workflows/tests.yml`) que se dispara en cada **push** o **pull request** hacia la rama `main`. El flujo de trabajo consta de:

1. **Aprovisionamiento de Infraestructura Efímera:** Se levanta un *service container* de PostgreSQL 17 configurado con credenciales de prueba (`.env.test`). Se incluye un *healthcheck* para garantizar que la base de datos acepte conexiones antes de avanzar.
2. **Configuración del Entorno:** Se prepara el entorno Python y se instalan las dependencias declaradas en `requirements-test.txt`.
3. **Ejecución y Limpieza:** Se ejecuta `pytest` inyectando la variable `ENVIRONMENT=testing`. Gracias al fixture configurado en `tests/conftest.py`, las tablas se truncan automáticamente entre cada test, garantizando que no haya estado residual y evitando falsos positivos.

### Adaptación para producción
El pipeline actual está optimizado para Integración Continua (CI). Para evolucionarlo hacia un entorno de Despliegue Continuo (CD) y producción real, se implementarían las siguientes mejoras arquitectónicas:

| Capa | Estado Actual (CI) | Arquitectura Target (Producción) |
|---|---|---|
| **Base de Datos** | Contenedor efímero en GitHub Actions. | Cluster gestionado con alta disponibilidad (ej. AWS RDS, Google Cloud SQL). |
| **Seguridad de Secretos** | Variables hardcodeadas en `.env.test`. | Gestor de secretos dinámico (ej. GitHub Secrets, AWS Secrets Manager, HashiCorp Vault). |
| **Despliegue (Deploy)** | No implementado. | Job condicional (`if: github.ref == 'refs/heads/main'`) para desplegar en un orquestador (Kubernetes / ECS). |
| **Artefactos** | Imagen construida solo localmente. | Construcción, etiquetado semántico (SemVer) y push a un Container Registry (ECR, GHCR). |
| **Migraciones de DB** | `Base.metadata.create_all` al iniciar Uvicorn. | Ejecución automatizada de scripts de migración versionados utilizando **Alembic**. |
| **Análisis de Seguridad**| No implementado. | Incorporación de herramientas SAST (ej. Bandit, SonarQube) para detectar vulnerabilidades en el código antes del despliegue. |

---

## Mejoras a la solución
Pensando en la escalabilidad y robustez del backend bajo carga real, la solución actual podría expandirse con las siguientes tácticas de arquitectura y optimización:

1. **Monitoreo en base a logs**
2. **Paginación y Filtrado a nivel de Base de Datos:** Actualmente los endpoints asumen volúmenes de datos manejables. Implementar paginación (mediante *offset/limit* o *cursores*) y optimización de índices en consultas complejas es vital para un catálogo extenso.
3. **Idempotencia Transaccional:** Aunque la limpieza del carrito ya es idempotente (devuelve siempre 204), extender el uso de *Idempotency Keys* en las operaciones de creación (POST) aseguraría que fallos de red no generen cobros duplicados o carritos inconsistentes.

---

## Adicionales

### Desafíos opcionales implementados
Se completaron de forma exitosa los siguientes requerimientos adicionales de la consigna:
1. Implementación de [middleware global y handlers para manejo centralizado de errores](app/errors/handlers.py).
2. [Propuesta analítica de Mejoras a la solución](#mejoras-a-la-solución).
3. Uso de [docker compose](compose.yaml) para orquestar la red, la base de datos y el servicio backend.
4. Pipeline de CI con [GitHub Actions](.github/workflows/tests.yml) y análisis de adaptación para entornos productivos.

### Manejo de Errores
La implementación intercepta errores en tres niveles, asegurando que ninguna excepción rompa el contrato visual de la API:

| Capa | Mecanismo de Intercepción | Escenario Típico | Código HTTP |
|---|---|---|---|
| **Validación de Datos** | `@app.exception_handler(RequestValidationError)` | JSON malformado, tipos de datos incorrectos, validaciones de Pydantic (ej: `price < 0.01`). | `400 Bad Request` |
| **Reglas de Negocio** | `@app.exception_handler(HTTPException)` | Errores lanzados explícitamente en los Services o Routers (ej: intentar borrar un producto inexistente). | *Variable (ej. 404)* |
| **Errores Internos** | `@app.middleware("http")` | Cualquier excepción o fallo de infraestructura no controlado explícitamente (ej. caída de la DB). | `500 Internal Server Error` |