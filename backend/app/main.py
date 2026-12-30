from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from .config import settings
from .db import AsyncSessionLocal, Base, engine
from .models import TargetEnvironment
from .routers import environments, projects, system, workflows


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed one default SauceDemo test environment if none configured yet
    async with AsyncSessionLocal() as db:
        existing = (await db.execute(select(TargetEnvironment))).scalars().first()
        if not existing:
            db.add(
                TargetEnvironment(
                    name="SauceDemo Sandbox",
                    base_url="https://www.saucedemo.com",
                    description="Public SauceDemo e-commerce QA sandbox environment.",
                    is_default=True,
                )
            )
            await db.commit()
    yield


app = FastAPI(
    title="AI QA Agent System API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system.router)
app.include_router(environments.router)
app.include_router(projects.router)
app.include_router(workflows.router)

# Serve archived Playwright HTML reports, screenshots, traces, and generated reports
settings.test_results_dir.mkdir(parents=True, exist_ok=True)
settings.reports_dir.mkdir(parents=True, exist_ok=True)
settings.requirements_dir.mkdir(parents=True, exist_ok=True)

app.mount(
    "/artifacts/test-results",
    StaticFiles(directory=str(settings.test_results_dir)),
    name="test-results-artifacts",
)
app.mount(
    "/artifacts/reports",
    StaticFiles(directory=str(settings.reports_dir)),
    name="reports-artifacts",
)
app.mount(
    "/artifacts/requirements",
    StaticFiles(directory=str(settings.requirements_dir)),
    name="requirements-artifacts",
)
