from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..db import get_db
from ..models import Project
from ..schemas import ProjectOut

router = APIRouter(prefix="/api/projects", tags=["projects"])
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


@router.get("", response_model=list[ProjectOut])
async def list_projects(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Project).order_by(Project.created_at.desc()))).scalars().all()
    return [ProjectOut.model_validate(r) for r in rows]


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(project_id: str, db: AsyncSession = Depends(get_db)):
    row = (await db.execute(select(Project).where(Project.id == project_id))).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found.")
    return ProjectOut.model_validate(row)


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    name: str = Form(...),
    description: str = Form(""),
    input_source: str = Form(...),
    application_url: str | None = Form(None),
    environment_id: str | None = Form(None),
    requirements_file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
):
    clean_name = name.strip()
    if not clean_name:
        raise HTTPException(status_code=400, detail="Project name is required.")
    if input_source not in {"url", "document", "both"}:
        raise HTTPException(status_code=400, detail="input_source must be url, document, or both.")

    clean_url = (application_url or "").strip() or None
    if input_source in {"url", "both"} and not clean_url and not environment_id:
        raise HTTPException(status_code=400, detail="Application URL or environment is required.")
    if clean_url and not clean_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Application URL must start with http:// or https://")

    doc_name = None
    doc_path = None
    doc_size = None
    if requirements_file and requirements_file.filename:
        ext = Path(requirements_file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Supported formats: PDF, DOCX, TXT, MD.")
        uploads_dir = settings.requirements_dir / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(requirements_file.filename).name)
        dest = uploads_dir / f"proj_{uuid4().hex[:8]}_{safe_name}"
        content = await requirements_file.read()
        dest.write_bytes(content)
        doc_name = requirements_file.filename
        doc_path = dest.relative_to(settings.resolved_project_root).as_posix()
        doc_size = len(content)
    elif input_source in {"document", "both"}:
        raise HTTPException(status_code=400, detail="Requirements document file is required.")

    project = Project(
        name=clean_name,
        description=description.strip(),
        input_source=input_source,
        application_url=clean_url,
        environment_id=environment_id or None,
        document_name=doc_name,
        document_path=doc_path,
        document_size=doc_size,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return ProjectOut.model_validate(project)
