"""API de inventario para practicar CI/CD."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app import db

MESSAGE = "Inventario de material informático"


@asynccontextmanager
async def lifespan(_app):
    """Prepara la base de datos antes de atender peticiones."""
    db.initialize()
    yield


app = FastAPI(title="Inventario DAW", lifespan=lifespan)


@app.get("/")
def home():
    x = "no se usa para nada"
    return {
        "mensaje": MESSAGE,
        "version": os.environ.get("APP_VERSION", "local"),
    }


@app.get("/status")
def status():
    if not db.ready():
        raise HTTPException(
            status_code=503, detail="Base de datos no disponible"
        )
    return {"status": "ok", "database": "ok"}


@app.get("/productos")
def products():
    return db.list_products()


@app.get("/productos/{product_id}")
def product(product_id: int):
    result = db.find_product(product_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return result
