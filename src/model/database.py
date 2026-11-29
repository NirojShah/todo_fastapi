import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from pymongo import AsyncMongoClient

# Hook into Uvicorn's pre-configured logger
logger = logging.getLogger("uvicorn")

MONGODB_URI = os.getenv("MONGODB_URL", "mongodb://localhost:27017")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize the client and attach to app state
    app.mongodb_client = AsyncMongoClient(MONGODB_URI)
    app.database = app.mongodb_client["my_database"]
    
    # Verify connection
    await app.database.command("ping")
    logger.info("Connected to MongoDB!")
    
    yield
    
    # Shutdown: Close the client connection
    await app.mongodb_client.close()
    logger.info("Closed MongoDB connection.")

def getModel(request: Request):
    return request.app.database