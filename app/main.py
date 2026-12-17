from time import perf_counter

from fastapi import FastAPI, HTTPException
from sqlalchemy import func, select

from .db import engine, inspections, products, recipes
from .detector import Detector, SimulatedDetector
from .rules import Model, Name, Observation, Recipe, evaluate

app = FastAPI(title="InspectAI — simulation only")


class Product(Model):
    name: Name


def fetch(conn, table, key, lock=False):
    query = select(table).where(table.c.id == key)
    if lock:
        query = query.with_for_update()
    row = conn.execute(query).mappings().first()
    if not row:
        raise HTTPException(404, "Record not found")
    return dict(row)


def save(conn, table, **values):
    return dict(
        conn.execute(table.insert().values(**values).returning(table)).mappings().one()
    )


@app.post("/products", status_code=201)
def create_product(product: Product):
    with engine.begin() as conn:
        return save(conn, products, name=product.name)


@app.post("/products/{product_id}/recipes", status_code=201)
def publish(product_id: int, recipe: Recipe):
    with engine.begin() as conn:
        fetch(conn, products, product_id, lock=True)
        latest = conn.scalar(
            select(func.max(recipes.c.version)).where(
                recipes.c.product_id == product_id
            )
        )
        return save(
            conn,
            recipes,
            product_id=product_id,
            version=(latest or 0) + 1,
            rules=recipe.model_dump(),
        )


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    with engine.connect() as conn:
        return fetch(conn, recipes, recipe_id)


def inspect_recipe(row, detector: Detector):
    start = perf_counter()
    observation = detector.detect()
    result = evaluate(Recipe.model_validate(row["rules"]), observation)
    return dict(
        **result,
        product_id=row["product_id"],
        recipe_version=row["version"],
        model=detector.model,
        model_version=detector.version,
        observation=observation.model_dump(),
        processing_ms=(perf_counter() - start) * 1000,
    )


@app.post("/recipes/{recipe_id}/simulations", status_code=201)
def simulate(recipe_id: int, fixture: Observation):
    with engine.begin() as conn:
        row = fetch(conn, recipes, recipe_id)
        return save(
            conn,
            inspections,
            recipe_id=recipe_id,
            report=inspect_recipe(row, SimulatedDetector(fixture)),
        )


@app.get("/inspections/{inspection_id}")
def get_inspection(inspection_id: int):
    with engine.connect() as conn:
        return fetch(conn, inspections, inspection_id)
