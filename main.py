from fastapi import FastAPI
import uvicorn
from src.model.database import lifespan

app = FastAPI(lifespan=lifespan)

@app.get("/")
def serverStatus():
    return {
        "server": "running",
        "message": "healthy"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", port=5100, reload=True)
