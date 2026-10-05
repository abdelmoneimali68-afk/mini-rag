from fastapi import FastAPI
from routes import base
from routes import data , nlp
from helpers.config import get_settings
from contextlib import asynccontextmanager
from motor.motor_asyncio import AsyncIOMotorClient
from stores.llm.LLMProviderFactory import LLMProviderFactory
from stores.vectordb.VectorDBProviderFactory import VectorDBProviderFactory
from stores.llm.templates.template_parser import TemplateParser


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...")
    settings = get_settings()
    app.mongo_conn = AsyncIOMotorClient(settings.MONGO_URI)
    app.db_client = app.mongo_conn[settings.MONGO_DB_NAME]

    llm_provider_factory = LLMProviderFactory(settings)
    vector_db_provider_factor = VectorDBProviderFactory(config=settings)

    # generation model
    app.generation_model = llm_provider_factory.create(provider_type=settings.GENERATION_BACKED)
    app.generation_model.set_generation_model(settings.GENERATION_MODEL_ID)

    # embedding model
    app.embedding_model = llm_provider_factory.create(provider_type=settings.EMBEDING_BACKEND)
    app.embedding_model.set_embedding_model(settings.EMBDEDING_MODEL_ID, embeding_size=settings.EMBEDING_MODEL_size)

    # qdrant vector db client   
    app.vector_db_client = vector_db_provider_factor.create(settings.VECTOR_DB_BACKEND)
    
    app.vector_db_client.connect()

    app.template_parser = TemplateParser(language=settings.DEFAULT_RAG_LANGUAGE)


    yield

    print("Shutting down...")

    app.mongo_conn.close()
    app.vector_db_client.disconnect()



app=FastAPI(lifespan=lifespan, title=get_settings().APP_NAME, version=get_settings().APP_VERSION)


app.include_router(base.base_router)
app.include_router(data.data_router)
app.include_router(nlp.nlp_router)




