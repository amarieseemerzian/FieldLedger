from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import entries, job_sites, people

app = FastAPI(title="FieldLedger API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(job_sites.router)
app.include_router(entries.router)
app.include_router(people.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
