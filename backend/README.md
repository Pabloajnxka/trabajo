# Backend Python (FastAPI + MySQL)

Backend ligero en FastAPI para exponer los datos de viajes de Chile-Turismo.cl usando MySQL y SQLAlchemy 2. Incluye modelos, CRUD básicos y esquemas Pydantic listos para conectarse al frontend React.

## Stack y estructura
- FastAPI + Uvicorn para API HTTP.
- SQLAlchemy 2 + MySQL Connector; Alembic recomendado para migraciones.
- Pydantic Settings para cargar `.env`.

```
backend/
  app/
    config.py      # carga settings desde .env
    database.py    # engine y session
    models.py      # modelos SQLAlchemy (destinations, packages, bookings...)
    schemas.py     # DTOs Pydantic
    crud.py        # operaciones básicas
    main.py        # rutas FastAPI
  requirements.txt
  .env.example
  app/payments.py
```

## Setup rápido
1) Crear DB en MySQL (ajusta nombre si quieres):
   ```sql
   CREATE DATABASE travosy CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2) Copiar variables y editar credenciales:
   ```bash
   cd backend
   cp .env.example .env
   # editar DATABASE_URL, ej:
   # mysql+mysqlconnector://user:password@localhost:3306/travosy
   ```
3) Instalar dependencias y lanzar en modo dev:
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
4) Probar:
   ```bash
   curl http://localhost:8000/health
   ```

> `Base.metadata.create_all` está activo en `app/main.py` para desarrollo rápido. En producción cambia a Alembic (ver abajo).

## Endpoints iniciales
- `GET /health` ping.
- `POST /destinations`, `GET /destinations`
- `POST /packages`, `GET /packages`
- `POST /customers`
- `POST /bookings`, `GET /bookings`

Ejemplo creación rápida de paquete (mínimo):
```bash
curl -X POST http://localhost:8000/packages \
  -H "Content-Type: application/json" \
  -d '{"destination_id":1,"title":"Vizcachas Full Day","slug":"vizcachas-full-day","price_cents":5800000,"currency":"CLP","summary":"Tour de día completo.","images":[{"url":"https://cdn/tour.jpg","position":1}]}'
```

## Esquema de datos (resumen)
- `destinations`: nombre, país, ciudad, hero image, activo.
- `packages`: FK a destino, slug único, precio en centavos, disponibilidad, fechas, activo.
- `package_images`: galería ordenada por posición.
- `customers`: datos de contacto únicos por email.
- `bookings`: FK a package y customer, viajeros, status (`pending|confirmed|cancelled`), total en centavos, notas.

## Migrations con Alembic (opcional recomendado)
```bash
alembic init migrations
# en alembic.ini -> sqlalchemy.url = env DATABASE_URL
# en migrations/env.py -> import models, Base
alembic revision --autogenerate -m "init"
alembic upgrade head
```

## Prompt reutilizable (para generar/ajustar el proyecto)
Usa este prompt tal cual para regenerar o extender el backend en otro repo:

> Crea un backend en Python con FastAPI y SQLAlchemy 2 apuntando a MySQL. Estructura en `backend/app` con `config.py` (Pydantic Settings desde .env), `database.py` (engine + session), `models.py` (destinations, packages, package_images, customers, bookings con enum status), `schemas.py` (Pydantic), `crud.py` (operaciones básicas), `main.py` (rutas CRUD + health). Incluye `requirements.txt`, `.env.example` con `DATABASE_URL`, y notas para usar Alembic para migraciones. Exponer endpoints GET/POST para destinations, packages, bookings y customers, validando slug único y email único. Precio en centavos, status booking `pending|confirmed|cancelled`.
