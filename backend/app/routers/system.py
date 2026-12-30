from __future__ import annotations

from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_db
from ..models import ExecutionResult, GeneratedTestCase, Project, WorkflowRun
from ..schemas import DashboardSummaryOut, WorkflowRunSummaryOut
from ..services.llm_client import LLMClient
from ..services.mcp_bridge import call_mcp_tool, list_mcp_tools

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    db_ok = False
    db_error = None
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        db_error = str(exc)

    llm_status = await LLMClient().check_health()

    mcp_tools = []
    mcp_error = None
    try:
        mcp_tools = await list_mcp_tools()
    except Exception as exc:
        mcp_error = str(exc)

    return {
        "status": "ok" if db_ok and not mcp_error else "degraded",
        "database": {"connected": db_ok, "error": db_error},
        "llm": llm_status,
        "mcp_server": {"connected": mcp_error is None, "tools": mcp_tools, "error": mcp_error},
    }


@router.get("/agents")
async def get_agents():
    defs = await call_mcp_tool("read_agent_definitions")
    raw_defs: dict[str, str] = defs.get("definitions", {})
    agents = []
    meta = {
        "qa-orchestrator.agent.md": ("QA Workflow Orchestrator", "Coordinates all 6 stages end-to-end and consolidates final reports."),
        "test-case-generator.agent.md": ("Test Case Generator", "Designs positive, negative, boundary, validation, and functional test cases."),
        "test-script-generator.agent.md": ("Test Script Generator", "Converts approved test cases into Playwright TypeScript POM automation."),
        "test-analysis.agent.md": ("Test Analysis Agent", "Analyses Playwright execution JSON, screenshots, traces, and classifies failures."),
    }
    for filename, content in raw_defs.items():
        title, role = meta.get(filename, (filename, "QA Agent"))
        agents.append(
            {
                "filename": filename,
                "title": title,
                "role": role,
                "content": content,
                "char_count": len(content),
            }
        )
    return {"agents_dir": defs.get("agents_dir"), "agents": agents}


@router.get("/artifacts")
async def get_existing_artifacts():
    return await call_mcp_tool("list_existing_qa_artifacts")


@router.get("/dashboard/summary", response_model=DashboardSummaryOut)
async def dashboard_summary(db: AsyncSession = Depends(get_db)):
    total_projects = (await db.execute(select(func.count()).select_from(Project))).scalar_one()
    total_runs = (await db.execute(select(func.count()).select_from(WorkflowRun))).scalar_one()
    total_test_cases = (await db.execute(select(func.count()).select_from(GeneratedTestCase))).scalar_one()
    total_executions = (await db.execute(select(func.count()).select_from(ExecutionResult))).scalar_one()

    exec_rows = (await db.execute(select(ExecutionResult))).scalars().all()
    total_passed = sum(e.passed for e in exec_rows)
    total_failed = sum(e.failed for e in exec_rows)
    total_skipped = sum(e.skipped for e in exec_rows)
    total_flaky = sum(e.flaky for e in exec_rows)
    total_cases_executed = sum(e.total for e in exec_rows)
    overall_pass_rate = (
        round(((total_passed + total_flaky) / total_cases_executed) * 100, 1)
        if total_cases_executed > 0
        else 0.0
    )

    recent_runs_rows = (
        await db.execute(select(WorkflowRun).order_by(WorkflowRun.created_at.desc()).limit(8))
    ).scalars().all()

    by_day: dict[str, dict[str, int]] = defaultdict(lambda: {"passed": 0, "failed": 0, "skipped": 0})
    for e in exec_rows:
        day_label = e.created_at.strftime("%b %d")
        by_day[day_label]["passed"] += e.passed
        by_day[day_label]["failed"] += e.failed
        by_day[day_label]["skipped"] += e.skipped

    trends = [{"day": day, **counts} for day, counts in list(by_day.items())[-7:]]
    distribution = [
        {"name": "Passed", "value": total_passed, "color": "#596fe2"},
        {"name": "Failed", "value": total_failed, "color": "#f07474"},
        {"name": "Skipped", "value": total_skipped, "color": "#f5b84b"},
        {"name": "Flaky", "value": total_flaky, "color": "#a7b0c1"},
    ]

    return DashboardSummaryOut(
        total_projects=total_projects,
        total_runs=total_runs,
        total_test_cases=total_test_cases,
        total_executions=total_executions,
        overall_pass_rate=overall_pass_rate,
        recent_runs=[WorkflowRunSummaryOut.model_validate(r) for r in recent_runs_rows],
        trends=trends,
        distribution=distribution,
    )
