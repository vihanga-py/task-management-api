from fastapi import FastAPI
from app.routers import auth, task


app = FastAPI(title="Task Management API")

app.include_router(auth.router)
app.include_router(task.router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}