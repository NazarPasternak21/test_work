# ShipEngine Addresses (CRUD demo) — FastAPI Boilerplate-style

This repository is a small, self-contained demo that follows the Benav Labs FastAPI Boilerplate layout (src/app/api, src/app/core, src/app/models, src/app/schemas, src/app/crud) and implements a ShipEngine Addresses-inspired domain.

TECH STACK
- Async FastAPI application
- Async SQLAlchemy 2.0 with asyncpg driver
- PostgreSQL database
- ARQ with Redis for background jobs
- Alembic migrations
- Full end-to-end transactional flow

PROJECT GOAL
The goal of this project is to demonstrate:
- How to formalize an OpenAPI contract
- How to implement async CRUD microservice
- How to work with DB transactions
- How to persist validation results
- How to build background processing with ARQ
- How to organize project using FastAPI boilerplate structure

--------------------------------------------------------------------

PROJECT STRUCTURE

src/app/
 ├── api/            – routers and REST endpoints
 ├── core/           – configuration, database, dependencies
 ├── crud/           – data access layer
 ├── models/         – SQLAlchemy models
 ├── schemas/        – Pydantic schemas and contracts
 └── worker/         – ARQ background jobs

tests/               – end-to-end tests using real Postgres
migrations/          – Alembic migration scripts

--------------------------------------------------------------------

QUICK START WITH DOCKER

1. Prepare environment variables:

cp src/.env.example src/.env

2. Start application:

docker compose up --build

3. Apply migrations:

docker compose exec api alembic upgrade head

4. Open API documentation:

Swagger UI:
http://localhost:8000/docs

OpenAPI schema:
http://localhost:8000/openapi.json

--------------------------------------------------------------------

AVAILABLE API ENDPOINTS

CRUD ENDPOINTS

POST   /api/v1/addresses
Create new address

GET    /api/v1/addresses/{id}
Get address by ID

GET    /api/v1/addresses?limit=50&offset=0
List addresses with pagination

PUT    /api/v1/addresses/{id}
Update address

DELETE /api/v1/addresses/{id}
Delete address

POST   /api/v1/addresses/{id}/validate
Enqueue async validation job using ARQ

--------------------------------------------------------------------

SHIPENGINE-LIKE VALIDATION CONTRACT

POST /api/v1/shipengine/addresses/validate

- Accepts an array of addresses in ShipEngine format
- Returns array of validation results
- Results are persisted to table shipengine_address_validations

EXAMPLE REQUEST

[
  {
    "address_line1": "3800 N Lamar Blvd",
    "city_locality": "Austin",
    "state_province": "TX",
    "postal_code": "78756",
    "country_code": "US"
  }
]

EXAMPLE RESPONSE

[
  {
    "status": "verified",
    "original_address": {
      "address_line1": "3800 N Lamar Blvd",
      "city_locality": "Austin",
      "state_province": "TX",
      "postal_code": "78756",
      "country_code": "US"
    },
    "matched_address": null,
    "messages": []
  }
]

READ STORED VALIDATIONS

GET /api/v1/shipengine/address-validations
GET /api/v1/shipengine/address-validations/{validation_id}

--------------------------------------------------------------------

END-TO-END FLOW DESCRIPTION

1. Client sends request to FastAPI endpoint
2. Data is validated using Pydantic schemas
3. Data stored in PostgreSQL using async SQLAlchemy
4. Optional async validation triggered via ARQ and Redis
5. Validation result written back to DB inside transaction
6. Result available via REST API

--------------------------------------------------------------------

RUNNING TESTS

Tests use real PostgreSQL and Redis, not mocks.

RUN TESTS WITH DOCKER

docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
docker compose -f docker-compose.test.yml down -v

TEST FLOW

1. Start db_test and redis_test containers
2. Run alembic migrations
3. Execute pytest inside container

--------------------------------------------------------------------

RUN MANUALLY FOR POSTMAN

Start stack:

docker compose up --build

docker compose exec api alembic upgrade head

Open:

http://localhost:8000/docs

POST example:

POST http://localhost:8000/api/v1/addresses
Content-Type: application/json

Body:

{
  "name": "John Doe",
  "address_line1": "3800 N Lamar Blvd",
  "city_locality": "Austin",
  "state_province": "TX",
  "postal_code": "78756",
  "country_code": "US"
}

GET example:

GET http://localhost:8000/api/v1/addresses/{ID}

PUT example:

PUT http://localhost:8000/api/v1/addresses/{ID}

Body:

{
    "name": "Test Updated",
    "phone": null,
    "email": null,
    "company_name": null,
    "address_line1": "Main st 1",
    "address_line2": "Apt 12",
    "address_line3": null,
    "city_locality": "Lviv",
    "state_province": "Lviv",
    "postal_code": "79000",
    "country_code": "UA",
    "address_residential_indicator": "unknown",
    "id": "7f1cafa5-219e-47c5-b5f1-6b238d4dfd64",
    "validated": false,
    "validation_status": null,
    "created_at": "2026-02-02T18:05:06.510164Z",
    "updated_at": "2026-02-02T18:05:26.921544Z"
}

DELETE example:

DELETE http://localhost:8000/api/v1/addresses/{ID}

POST example:

POST http://localhost:8000/api/v1/shipengine/addresses/validate
Content-Type: application/json

Body:

[
  {
    "address_line1": "3800 N Lamar Blvd",
    "city_locality": "Austin",
    "state_province": "TX",
    "postal_code": "78756",
    "country_code": "US"
  }
]
