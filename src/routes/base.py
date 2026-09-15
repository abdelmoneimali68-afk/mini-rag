from fastapi import FastAPI, APIRouter, Depends
from helpers.config import get_settings, Settings



base_router = APIRouter(
    prefix="/api"
)


@base_router.get("/")
async def welcome(app_settings : Settings = Depends(get_settings)):
    app_name = app_settings.APP_NAME
    app_version = app_settings.APP_VERSION
    return {"message": f"Welcome to mini RAG system using FastAPI!, APP name is {app_name} and its version is {app_version}"}