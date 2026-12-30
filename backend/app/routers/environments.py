from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models import TargetEnvironment
from ..schemas import EnvironmentCreate, EnvironmentOut

router = APIRouter(prefix="/api/environments", tags=["environments"])


@router.get("", response_model=list[EnvironmentOut])
async def list_environments(db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(select(TargetEnvironment).order_by(TargetEnvironment.is_default.desc(), TargetEnvironment.created_at.asc()))
    ).scalars().all()
    return [EnvironmentOut.model_validate(r) for r in rows]


@router.post("", response_model=EnvironmentOut, status_code=status.HTTP_201_CREATED)
async def create_environment(payload: EnvironmentCreate, db: AsyncSession = Depends(get_db)):
    if not payload.base_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Environment base_url must start with http:// or https://")

    existing = (
        await db.execute(select(TargetEnvironment).where(TargetEnvironment.name == payload.name.strip()))
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"Environment '{payload.name}' already exists.")

    if payload.is_default:
        all_envs = (await db.execute(select(TargetEnvironment))).scalars().all()
        for env in all_envs:
            env.is_default = False

    env = TargetEnvironment(
        name=payload.name.strip(),
        base_url=payload.base_url.strip(),
        description=payload.description.strip(),
        is_default=payload.is_default,
    )
    db.add(env)
    await db.commit()
    await db.refresh(env)
    return EnvironmentOut.model_validate(env)


@router.delete("/{env_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_environment(env_id: str, db: AsyncSession = Depends(get_db)):
    env = (await db.execute(select(TargetEnvironment).where(TargetEnvironment.id == env_id))).scalar_one_or_none()
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found.")
    await db.delete(env)
    await db.commit()
