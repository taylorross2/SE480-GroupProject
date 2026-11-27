from fastapi import FastAPI

from routers.auth import router as auth_router

app = FastAPI(title="Student Marketplace API")

app.include_router(auth_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
