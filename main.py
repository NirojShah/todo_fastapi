from fastapi import FastAPI
import uvicorn
from src.model.database import lifespan
from src.todo.todorouter import router as todo_router

app = FastAPI(lifespan=lifespan)
app.include_router(todo_router)

@app.get("/")
def serverStatus():
    return {
        "server": "running",
        "message": "healthy"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", port=5100, reload=True)
