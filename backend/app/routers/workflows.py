from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..config import settings
from ..db import get_db
from ..models import Project, TargetEnvironment, WorkflowRun, WorkflowStage
from ..schemas import WorkflowResumeRequest, WorkflowRunDetailOut, WorkflowRunSummaryOut
from ..services.orchestrator import STAGE_BLUEPRINT, event_bus, launch_workflow_background

router = APIRouter(tags=["workflows"])
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


async def _load_run_detail(db: AsyncSession, run_id: str) -> WorkflowRunDetailOut:
    res = await db.execute(
        select(WorkflowRun)
        .options(
            selectinload(WorkflowRun.stages),
            selectinload(WorkflowRun.logs),
            selectinload(WorkflowRun.test_cases),
            selectinload(WorkflowRun.scripts),
            selectinload(WorkflowRun.execution_result),
            selectinload(WorkflowRun.qa_report),
        )
        .where(WorkflowRun.id == run_id)
    )
    run = res.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    return WorkflowRunDetailOut.model_validate(run)


@router.get("/api/workflows", response_model=list[WorkflowRunSummaryOut])
async def list_workflows(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(WorkflowRun).order_by(WorkflowRun.created_at.desc()))).scalars().all()
    return [WorkflowRunSummaryOut.model_validate(r) for r in rows]


@router.get("/api/workflows/{run_id}", response_model=WorkflowRunDetailOut)
async def get_workflow_run(run_id: str, db: AsyncSession = Depends(get_db)):
    return await _load_run_detail(db, run_id)


@router.post("/api/workflows", response_model=WorkflowRunDetailOut, status_code=status.HTTP_201_CREATED)
async def start_workflow(
    title: str = Form(""),
    project_id: str | None = Form(None),
    application_url: str | None = Form(None),
    environment_id: str | None = Form(None),
    target_scope: str = Form(""),
    requirements_file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
):
    clean_url = (application_url or "").strip() or None
    clean_env_id = (environment_id or "").strip() or None

    if clean_env_id and not clean_url:
        env = (
            await db.execute(select(TargetEnvironment).where(TargetEnvironment.id == clean_env_id))
        ).scalar_one_or_none()
        if not env:
            raise HTTPException(status_code=404, detail="Selected environment not found.")
        clean_url = env.base_url

    if clean_url and not clean_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Application URL must start with http:// or https://")

    req_filename: str | None = None
    req_rel_path: str | None = None

    run_code = f"WF_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:4].upper()}"

    if requirements_file and requirements_file.filename:
        ext = Path(requirements_file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported requirements format. Upload PDF, DOCX, TXT, or MD.",
            )
        uploads_dir = settings.requirements_dir / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(requirements_file.filename).name)
        dest = uploads_dir / f"{run_code}_{safe_name}"
        content = await requirements_file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded requirements document is empty.")
        dest.write_bytes(content)
        req_filename = requirements_file.filename
        req_rel_path = dest.relative_to(settings.resolved_project_root).as_posix()

    # If linked to a project and user didn't re-upload, inherit project inputs
    if project_id:
        proj = (await db.execute(select(Project).where(Project.id == project_id))).scalar_one_or_none()
        if not proj:
            raise HTTPException(status_code=404, detail="Project not found.")
        if not clean_url and proj.application_url:
            clean_url = proj.application_url
        if not clean_env_id and proj.environment_id:
            clean_env_id = proj.environment_id
        if not req_rel_path and proj.document_path:
            req_rel_path = proj.document_path
            req_filename = proj.document_name

    if not clean_url and not req_rel_path:
        raise HTTPException(
            status_code=400,
            detail="Provide an Application URL, a Requirements Document (PDF, DOCX, TXT, MD), or both.",
        )

    if clean_url and req_rel_path:
        testing_mode = "both"
    elif clean_url:
        testing_mode = "url"
    else:
        testing_mode = "document"

    derived_title = (
        title.strip()
        or (f"QA Run — {req_filename}" if req_filename and not clean_url else f"QA Run — {clean_url or req_filename}")
    )[:200]

    run = WorkflowRun(
        run_code=run_code,
        project_id=project_id or None,
        title=derived_title,
        testing_mode=testing_mode,
        status="queued",
        current_stage=1,
        application_url=clean_url,
        environment_id=clean_env_id,
        requirements_filename=req_filename,
        requirements_file_path=req_rel_path,
        target_scope=target_scope.strip(),
    )
    db.add(run)
    await db.flush()

    for stage_number, stage_key, stage_title, agent_name in STAGE_BLUEPRINT:
        db.add(
            WorkflowStage(
                run_id=run.id,
                stage_number=stage_number,
                stage_key=stage_key,
                title=stage_title,
                agent_name=agent_name,
                status="pending",
                progress_pct=0,
            )
        )

    await db.commit()
    detail = await _load_run_detail(db, run.id)

    # Automatically start all stages immediately
    launch_workflow_background(run.id, resume_from_execution=False)
    return detail


@router.post("/api/workflows/{run_id}/resume", response_model=WorkflowRunDetailOut)
async def resume_workflow_execution(
    run_id: str,
    payload: WorkflowResumeRequest,
    db: AsyncSession = Depends(get_db),
):
    run = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))).scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    if run.status != "awaiting_url":
        raise HTTPException(status_code=409, detail=f"Workflow run is in status '{run.status}', not 'awaiting_url'.")

    target_url = (payload.application_url or "").strip() or None
    env_id = (payload.environment_id or "").strip() or None
    if env_id and not target_url:
        env = (
            await db.execute(select(TargetEnvironment).where(TargetEnvironment.id == env_id))
        ).scalar_one_or_none()
        if not env:
            raise HTTPException(status_code=404, detail="Selected environment not found.")
        target_url = env.base_url

    if not target_url or not target_url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400,
            detail="A valid Application URL (http:// or https://) or configured environment is required before UI execution.",
        )

    run.application_url = target_url
    run.environment_id = env_id
    run.testing_mode = "both" if run.requirements_file_path else "url"
    await db.commit()

    launch_workflow_background(run.id, resume_from_execution=True)
    return await _load_run_detail(db, run.id)


@router.post("/api/workflows/{run_id}/regenerate-scripts", response_model=WorkflowRunDetailOut)
async def regenerate_workflow_scripts(
    run_id: str,
    db: AsyncSession = Depends(get_db),
):
    run = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))).scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    if run.status in {"queued", "running"}:
        raise HTTPException(status_code=409, detail="Workflow run is currently executing.")

    run.error_message = None
    await db.commit()
    launch_workflow_background(run.id, regenerate_scripts=True)
    return await _load_run_detail(db, run.id)


@router.websocket("/ws/workflows/{run_id}")
async def workflow_websocket(ws: WebSocket, run_id: str):
    await event_bus.connect(run_id, ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        event_bus.disconnect(run_id, ws)
    except Exception:
        event_bus.disconnect(run_id, ws)
