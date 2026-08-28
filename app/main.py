from fastapi import FastAPI
import os
import platform
import time

app = FastAPI(
    title="Orbital Mission Service",
    description="Demo service for the Orbital DevOps Platform",
    version="1.0.0",
)

START_TIME = time.time()


@app.get("/")
def root():
    return {
        "service": "orbital-mission-service",
        "message": "Orbital Mission Service is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "orbital-mission-service"
    }


@app.get("/ready")
def ready():
    return {
        "status": "ready"
    }


@app.get("/mission")
def mission():
    return {
        "mission": "Sentinel",
        "status": "operational",
        "environment": os.getenv("APP_ENV", "development")
    }


@app.get("/system")
def system():
    return {
        "hostname": platform.node(),
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }