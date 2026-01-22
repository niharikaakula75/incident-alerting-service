from fastapi import FastAPI
from .db import Base, engine
from .routes import router
from .worker import run_worker_loop
import threading

app = FastAPI(title="Incident Alerting Service", version="1.0.0")

# Create tables
Base.metadata.create_all(bind=engine)

# API routes
app.include_router(router)

# Start a lightweight background worker thread (demo)
@app.on_event("startup")
def startup():
    t = threading.Thread(target=run_worker_loop, kwargs={"stop_after_seconds": None}, daemon=True)
    t.start()


@app.get("/health")
def health():
    return {"status": "ok"}
