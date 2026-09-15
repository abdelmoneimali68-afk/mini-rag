from fastapi import FastAPI
from routes import base
from routes import data
from helpers.config import get_settings
from contextlib import asynccontextmanager
from motor.motor_asyncio import AsyncIOMotorClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...")
    settings = get_settings()
    app.mongo_conn = AsyncIOMotorClient(settings.MONGO_URI)
    app.db_client = app.mongo_conn[settings.MONGO_DB_NAME]
    
    yield

    print("Shutting down...")

    app.mongo_conn.close()



app=FastAPI(lifespan=lifespan, title=get_settings().APP_NAME, version=get_settings().APP_VERSION)

app.include_router(base.base_router)
app.include_router(data.data_router)





