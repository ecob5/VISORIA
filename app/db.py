import os

from sqlalchemy import (
    URL,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    create_engine,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB

engine = create_engine(
    URL.create(
        "postgresql+pg8000",
        username="postgres",
        password=os.environ["POSTGRES_PASSWORD"],
        host="127.0.0.1",
        port=55432,
        database="inspectai",
    ),
    pool_pre_ping=True,
)
metadata = MetaData()
products = Table(
    "products",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String, nullable=False),
)
recipes = Table(
    "recipes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("product_id", ForeignKey("products.id"), nullable=False),
    Column("version", Integer, nullable=False),
    Column("rules", JSONB, nullable=False),
    UniqueConstraint("product_id", "version"),
)
inspections = Table(
    "inspections",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("recipe_id", ForeignKey("recipes.id"), nullable=False),
    Column(
        "created_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    Column("report", JSONB, nullable=False),
)
