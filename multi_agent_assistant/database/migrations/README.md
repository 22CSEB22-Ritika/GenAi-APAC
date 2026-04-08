# Database Migrations

This directory is for Alembic database migrations.

## Setup Alembic

```bash
# Initialize Alembic (run once)
alembic init database/migrations

# After making model changes, create migration
alembic revision --autogenerate -m "description of changes"

# Apply migrations
alembic upgrade head
```

## Configuration

See `alembic.ini` in the project root for configuration.
