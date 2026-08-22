# Servicio backend de Gestión de carritos de compra y usuarios

## Índice
- [Introducción](#introducción)
- [Mayor desafío en el proyecto](#mayor-desafío-en-el-proyecto)
- [Pre-requisitos para levantar el entorno de desarrollo](#pre-requisitos-para-levantar-el-entorno-de-desarrollo)
- [Comandos para levantar servicios en entorno de desarrollo](#comandos-para-levantar-servicios-en-entorno-de-desarrollo)
- [Integración Continua (CI)](#integración-continua-ci)
- [Mejoras a la solución](#mejoras-a-la-solución)
- [Adicionales](#adicionales)
  - [Desafíos opcionales implementados](#desafíos-opcionales-implementados)
  - [Manejo de Errores](#manejo-de-errores)
  - [Ejecución de tests](#ejecución-de-tests)
  - [CORRECCIÓN: Capacidad de Precios de Productos](#corrección-capacidad-de-precios-de-productos)
---

## Introducción
El presente repositorio contiene la implementación de un servicio backend desarrollado como una API REST para una plataforma de eCommerce. La arquitectura está organizada en capas (Controllers, Services, Domain y DTOs) sobre el framework asíncrono FastAPI y el servidor Uvicorn. Para la persistencia de datos se empleó PostgreSQL gestionado mediante el ORM SQLAlchemy. A nivel de consistencia transaccional se organizó la gestión de transacciones siguiendo el patrón **Unit of Work per Request**, donde cada solicitud HTTP se ejecuta dentro de una única sesión de base de datos que se confirma o revierte automáticamente al finalizar la operación. Todas las dependencias y la infraestructura se encuentra contenerizada y orquestada con Docker Compose. Además, la API implementa respuestas de error estandarizadas bajo el formato [RFC 7807 (Problem Details for HTTP APIs)](https://datatracker.ietf.org/doc/html/rfc7807).

## Mayor desafío en el proyecto
El principal desafío técnico fue comprender y gestionar correctamente el aislamiento entre los distintos entornos de ejecución (Desarrollo, Testing y Producción). Particularmente, requirió un cambio de paradigma entender que las variables de configuración y credenciales sensibles no deben acoplarse al código fuente ni a las imágenes de Docker. Implementar una inyección segura de variables de entorno, de modo que el orquestador (como Docker Compose localmente o un servicio Cloud en producción) sea el único responsable de proveer estos datos, fue clave para lograr una arquitectura limpia y segura.

Adicionalmente, parte del proceso implicó familiarizarse con conceptos nuevos vinculados al puente entre la aplicación backend y la base de datos. Esto incluyó comprender el funcionamiento de los **ORMs**, el rol del **engine de conexión**, la gestión de **sessions de base de datos** y su ciclo de vida dentro de la aplicación. Entender cómo estos componentes interactúan para manejar transacciones y consistencia de datos resultó fundamental para implementar correctamente el patrón de manejo transaccional adoptado por el servicio.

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
docker compose -f compose.yaml --env-file .env.example up -d
```
### 3. Apagar la infraestructura
Ejecute el siguiente comando para apagar la base de datos y la API:
```bash
docker compose -f compose.yaml --env-file .env.example down -v
```

## Integración Continua (CI)

### ¿Cómo funciona?
El proyecto incluye un pipeline automatizado mediante GitHub Actions (`.github/workflows/tests.yml`) que se dispara en cada **push** o **pull request** hacia la rama `main`. El flujo de trabajo consta de:

1. **Aprovisionamiento de Infraestructura Efímera:** Se levanta un *service container* de PostgreSQL 17 configurado con credenciales de prueba (`.env.test`). Se incluye un *healthcheck* para garantizar que la base de datos acepte conexiones antes de avanzar.
2. **Configuración del Entorno:** Se prepara el entorno Python y se instalan las dependencias declaradas en `requirements-test.txt`.
3. **Ejecución y Limpieza:** Se ejecuta `pytest` inyectando la variable `ENVIRONMENT=testing`. Gracias al fixture configurado en `tests/conftest.py`, las tablas se truncan automáticamente entre cada test, garantizando que no haya estado residual y evitando falsos positivos.

### Adaptación para producción
Para llevar este proyecto a un entorno productivo real, el enfoque cambiaría de una ejecución local (Docker Compose) a una arquitectura en la nube (*Cloud-Native*). Los elementos clave para adaptar el pipeline y la infraestructura serían:

* **Base de Datos Gestionada:** En lugar de usar un contenedor Docker efímero para la base de datos, se utilizaría un servicio en la nube (como Amazon RDS o Cloud SQL). Esto garantiza alta disponibilidad, copias de seguridad automáticas y asegura que los datos no se pierdan si el servidor de la aplicación se reinicia.
* **Gestión Segura de Secretos:** En producción no se utilizan archivos `.env` con contraseñas escritas en texto plano. Se emplearían herramientas como GitHub Secrets o AWS Parameter Store para inyectar las credenciales de la base de datos de forma encriptada directamente en la aplicación al momento de ejecutarse.
* **Publicación de la Imagen Docker (CD):** El flujo actual de GitHub Actions se ampliaría. Después de pasar los tests de forma exitosa, el pipeline tendría que empaquetar la aplicación en una imagen Docker y la subiría a un repositorio en la nube (como Elastic Container Registry o Docker Hub), dejándola lista para ser desplegada en el servidor productivo.
<!-- * **Migraciones de Base de Datos:** Actualmente, la aplicación crea las tablas desde cero al arrancar usando SQLAlchemy. En un entorno real, modificar la estructura de una tabla (ej. agregar una nueva columna) requiere cuidado para no borrar los datos existentes. Por ello, se debe integrar una herramienta como **Alembic**, que aplica actualizaciones incrementales y seguras al esquema de la base de datos como un paso previo al despliegue. -->

## Mejoras a la solución
Para convertir esta API en un producto listo para salir al mercado, la solución base debería robustecerse en los siguientes ejes:

- **Observabilidad y Monitoreo:** Extender los logs estructurados hacia las reglas de negocio e integrarlos con una plataforma externa de monitoreo como Datadog.

- **Autenticación y Autorización:** Actualmente, los endpoints asumen un userId provisto libremente. La mejora crítica sería implementar un sistema de identidad, como por ejemplo JWT, para garantizar que un usuario solo pueda leer y modificar su propio carrito.

- **Idempotencia Transaccional:** Al tratarse de un eCommerce, operaciones como el checkout o la reserva de stock requieren garantizar que un fallo de red no resulte en cobros o acciones duplicadas. Extender el uso de Idempotency Keys en las peticiones POST solucionaría este riesgo.

- **Paginación del Catálogo:** El endpoint de lectura de productos asume actualmente un volumen de datos manejable. Para un catálogo real, es imperativo implementar paginación (mediante offset/limit) para no saturar la memoria del servidor ni la base de datos.

## Adicionales

### Desafíos opcionales implementados
Se completaron de forma exitosa los requerimientos adicionales de la consigna:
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

### Ejecución de tests
La suite de pruebas (implementada con [pytest](https://docs.pytest.org/en/stable/)) se encuentra completamente dockerizada mediante [`compose.test.yml`](compose.test.yml). 

#### Con Docker (Recomendado)
Con un solo comando se levanta una base de datos efímera aislada, se instalan las dependencias de testing y se ejecutan las pruebas:
```bash
docker compose -f compose.test.yml --env-file .env.test up --build --abort-on-container-exit
```
Para eliminar los containers usar el comando:
```bash
docker compose -f compose.test.yml --env-file .env.test down -v
```

#### Localmente (Manual)
Si se prefiere ejecutar los tests sin Docker, se deben seguir los siguientes pasos:

1. **Crear y activar el entorno virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # En Linux/macOS
   # .venv\Scripts\activate  # En Windows
   ```

2. **Instalar dependencias:**
   Asegúrate de instalar tanto las dependencias base como las de testing:
   ```bash
   pip install -r requirements-test.txt
   ```

3. **Levantar la Base de Datos de Test:**
   Los tests locales necesitan una instancia de PostgreSQL. Ejecuta el siguiente comando para levantar únicamente la base de datos de pruebas en segundo plano:
   ```bash
   docker compose -f compose.test.yml --env-file .env.test up -d db_test
   ```

4. **Ejecutar Pytest:**
   ```bash
   pytest
   ```
   *Nota: Gracias a la configuración en `tests/conftest.py`, Pytest cargará automáticamente las variables de `.env.test` si el archivo existe.*

5. **Limpieza:**
   Para detener y eliminar la base de datos de pruebas después de los tests:
   ```bash
   docker compose -f compose.test.yml --env-file .env.test down
   ```

### CORRECCIÓN: Capacidad de Precios de Productos
El manejo de precios opera en tres capas con capacidades distintas (las dos primeras dependen de la desarrolladora, yo, y la última del cliente):

| Capa | Tipo | Capacidad Máxima | Rol |
| :--- | :--- | :--- | :--- |
| **Base de datos** | `Numeric(20, 2)` | Hasta 18 dígitos enteros (`999,999,999,999,999,999.99`) | Almacenamiento con margen de crecimiento |
| **Validación (DTO)** | `MAX_PRODUCT_PRICE` | Hasta 14 dígitos enteros (`99,999,999,999,999.99` = 16 dígitos totales) | Filtro de entrada |
| **Respuesta (JSON)** | `float` (IEEE 754) | ~15-16 dígitos significativos sin pérdida | Contrato de la API |

> **¿Por qué la base de datos tiene más capacidad que el DTO?**
> La base de datos usa `Numeric(20, 2)` intencionalmente como **margen de maniobra**, permitiendo que si en un futuro se decide aumentar el límite de precio (por ejemplo, migrando el contrato de la API a `string`), la base de datos ya esté preparada sin necesidad de ejecutar migraciones de esquema. La validación de entrada en los DTOs es la que impone el límite real.

#### ¿Qué se puede hacer?

- Crear productos con precios de hasta `99,999,999,999,999.99` (16 dígitos totales).
- Agregar dichos productos al carrito sin errores de desbordamiento (`CartItem.unit_price` también es `Numeric(20, 2)`).
- Recibir el precio como un número (`float`) en la respuesta JSON preservando la precisión completa.
- Aumentar el límite hasta 18 dígitos enteros en el futuro solo modificando `MAX_PRODUCT_PRICE`, **siempre que se migre el contrato de la API a `string`**.
- Implementar mecanismos de control de migraciones en los esquemas de las bases de datos
- Incluir algún seeder con datos que faciliten el setup de un entorno local de desarrollo
- Explorar arquitecturas internas del código duente como clean architecture

#### ¿Qué NO se puede hacer?

- Subir `MAX_PRODUCT_PRICE` por encima de 16 dígitos totales **mientras el contrato de la API devuelva `float`**. Pruebas realizadas con 18 dígitos demostraron que los clientes (librerías JSON) redondean `999,999,999,999,999,999.99` a `1,000,000,000,000,000,000.0`, corrompiendo el valor.
- Enviar el precio como un `string` en el request (ej. `"100.00"`). La validación estricta (`strict=True`) rechaza entradas que no sean numéricas.

<!-- > **Nota:** Si en el futuro se necesita soportar precios con más de 16 dígitos, se deberá migrar el contrato de respuesta a `string` y que los clientes interpreten el valor con tipos de alta precisión (`BigNumber`, `Decimal`, etc.). -->

### Migraciones de base de datos gestionadas con Alembic

Las migraciones se ejecutan **dentro del contenedor** de la API (que ya tiene Alembic instalado y con acceso a la base de datos).

**Generar una nueva migración** tras modificar los modelos de dominio (`app/domain/`):
```bash
docker compose --env-file .env.example exec api alembic revision --autogenerate -m "descripción del cambio"
```

**Aplicar las migraciones pendientes** a la base de datos:
```bash
docker compose --env-file .env.example exec api alembic upgrade head
```

> [!IMPORTANT]
> La infraestructura debe estar levantada (`up -d`) antes de ejecutar estos comandos. Las migraciones generadas dentro del contenedor se almacenan en `alembic/versions/`.
