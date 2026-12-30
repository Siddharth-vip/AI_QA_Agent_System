import json
from pathlib import Path
from uuid import uuid4
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db import AsyncSessionLocal, Base, engine
from app.main import app
from app.models import WorkflowRun, WorkflowStage
from app.services.orchestrator import STAGE_BLUEPRINT, _execute_pipeline


@pytest.mark.asyncio
async def test_workflow_validation_rejects_empty_submission():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/workflows", data={"title": "Empty"})
        assert resp.status_code == 400
        assert "Application URL" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_agents_and_artifacts_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        agents_resp = await client.get("/api/agents")
        assert agents_resp.status_code == 200
        filenames = {a["filename"] for a in agents_resp.json()["agents"]}
        assert "qa-orchestrator.agent.md" in filenames
        assert "test-case-generator.agent.md" in filenames
        assert "test-script-generator.agent.md" in filenames
        assert "test-analysis.agent.md" in filenames

        art_resp = await client.get("/api/artifacts")
        assert art_resp.status_code == 200
        assert "test-scripts/ui/login.spec.ts" in art_resp.json()["test_scripts"]


@pytest.mark.asyncio
async def test_failed_stage_skips_unstarted_stages_and_records_error():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        run = WorkflowRun(
            run_code=f"WF_TEST_{uuid4().hex[:8].upper()}",
            title="Failure state regression",
            testing_mode="document",
            target_scope="",
        )
        db.add(run)
        await db.flush()
        run_id = run.id
        for stage_number, stage_key, title, agent_name in STAGE_BLUEPRINT:
            db.add(
                WorkflowStage(
                    run_id=run_id,
                    stage_number=stage_number,
                    stage_key=stage_key,
                    title=title,
                    agent_name=agent_name,
                    status="pending",
                    progress_pct=0,
                )
            )
        await db.commit()

    try:
        with patch(
            "app.services.orchestrator.call_mcp_tool",
            new=AsyncMock(side_effect=RuntimeError("MCP unavailable")),
        ):
            await _execute_pipeline(run_id)

        async with AsyncSessionLocal() as db:
            res = await db.execute(
                select(WorkflowRun)
                .options(selectinload(WorkflowRun.stages))
                .where(WorkflowRun.id == run_id)
            )
            failed_run = res.scalar_one()
            assert failed_run.status == "failed"
            assert failed_run.error_message == "MCP unavailable"
            assert [stage.status for stage in failed_run.stages] == [
                "failed",
                "skipped",
                "skipped",
                "skipped",
                "skipped",
                "skipped",
            ]
            assert all(
                stage.error_message == "Not run because stage 1 failed."
                for stage in failed_run.stages[1:]
            )
    finally:
        async with AsyncSessionLocal() as db:
            run = await db.get(WorkflowRun, run_id)
            if run is not None:
                await db.delete(run)
                await db.commit()
