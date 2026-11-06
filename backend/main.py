from fastapi import FastAPI

app = FastAPI(title="Student Marketplace API")

@app.get("/health")
def health_check():
    return {"status": "ok"}
