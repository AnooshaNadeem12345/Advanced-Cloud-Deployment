"""
Alembic environment configuration for SQLModel integration.

This module configures Alembic to work with SQLModel models
and provides the migration execution context.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config, AsyncEngine
from sqlmodel import SQLModel

# Import all models here to ensure they are registered with SQLModel
# This is required for Alembic's autogenerate feature to detect models
from src.models import SQLModel as AppSQLModel  # noqa: F401

# Import models to register them with metadata
# Uncomment as models are created:
# from src.models.task import Task  # noqa: F401

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Add your model's MetaData object here for 'autogenerate' support
target_metadata = SQLModel.metadata


def get_url() -> str:
    """
    Get database URL from environment configuration.
    
    Reads the database URL from the .env file via pydantic-settings.
    
    Returns:
        str: Database URL for Alembic migrations.
    """
    from src.core.config import get_settings
    
    return get_settings().database_url


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.
    
    This configures the context with just a URL and not an Engine,
    though an Engine is acceptable here as well. By skipping the Engine
    creation we don't even need a DBAPI to be available.
    
    Calls to context.execute() here emit the given string to the script output.
    """
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,  # Enable batch mode for SQLite compatibility
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode.
    
    In this scenario we need to create an Engine and associate a
    connection with the context.
    """
    # Create async engine configuration
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = get_url()
    
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async def run_async_migrations(connection: AsyncEngine) -> None:
        """Execute migrations asynchronously."""
        async with connection.begin() as transaction:
            await connection.run_sync(
                lambda conn: context.configure(
                    connection=conn,
                    target_metadata=target_metadata,
                    render_as_batch=True,
                )
            )
            await connection.run_sync(lambda conn: context.run_migrations())
            await transaction.commit()

    async def main() -> None:
        """Main async entry point."""
        async with connectable.connect() as connection:
            await run_async_migrations(connection)
        await connectable.dispose()

    asyncio.run(main())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
