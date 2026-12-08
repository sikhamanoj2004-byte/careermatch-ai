from fastapi import FastAPI
from backend.database import engine, Base

app = FastAPI()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
def home():
    return {"message": "Welcome to CareerMatch AI!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}