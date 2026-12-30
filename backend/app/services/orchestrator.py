from __future__ import annotations

import asyncio
import json
import re
from datetime import datetime, timezone
from typing import Any

from fastapi import WebSocket
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..db import AsyncSessionLocal
from ..models import (
    AutomationScript,
    ExecutionResult,
    GeneratedTestCase,
    QAReport,
    WorkflowLog,
    WorkflowRun,
    WorkflowStage,
)
from .llm_client import LLMClient
from .mcp_bridge import call_mcp_tool
from .report_formatter import (
    build_consolidated_outputs,
    parse_playwright_results,
    render_analysis_markdown,
    render_test_cases_markdown,
)


STAGE_BLUEPRINT = [
    (1, "analyze_inputs", "Analyse Application & Extract Requirements", "Requirements & App Inspector"),
    (2, "generate_test_cases", "Generate Test Cases", "Test Case Generator"),
    (3, "generate_scripts", "Generate Playwright TypeScript Scripts", "Test Script Generator"),
    (4, "execute_tests", "Execute Playwright Tests", "Playwright Execution Runner"),
    (5, "analyze_results", "Analyse Execution Results", "Test Analysis Agent"),
    (6, "consolidated_report", "Generate Consolidated QA Report", "QA Orchestrator"),
]

UNSUPPORTED_PLAYWRIGHT_METHODS = (
    "addValue",
    "clearValue",
    "doubleClick",
    "findElement",
    "findElements",
    "getText",
    "getValue",
    "isDisplayed",
    "isExisting",
    "isSelected",
    "moveTo",
    "selectByAttribute",
    "selectByVisibleText",
    "sendKeys",
    "setValue",
    "submit",
    "waitForClickable",
    "waitForDisplayed",
    "waitForEnabled",
    "waitForExist",
)

_UNSUPPORTED_METHOD_PATTERN = re.compile(
    r"\.\s*(?P<method>" + "|".join(map(re.escape, UNSUPPORTED_PLAYWRIGHT_METHODS)) + r")\s*\("
)
_WAIT_FOR_EXIST_PATTERN = re.compile(r"\.waitForExist\s*\(\s*(?P<options>\{[^{}]*\})?\s*\)")
_WAIT_FOR_ASSERTION_CHAIN_PATTERN = re.compile(
    r"(?:await\s+)?(?P<locator>(?:this\.)?[A-Za-z_$]\w*(?:\.[A-Za-z_$]\w*)*)"
    r"\.waitFor\(\s*\{\s*state\s*:\s*['\"](?:visible|hidden|attached|detached)['\"]"
    r"\s*(?:,\s*[^{}]*)?\}\s*\)\s*(?P<negative>\.\s*not)?\s*\.\s*"
    r"(?P<matcher>toBeVisible|toBeHidden|toBeAttached|toHaveText|toContainText|toHaveValue|toBeEnabled|toBeDisabled)"
    r"\(\s*(?P<arguments>[^()]*)\s*\)"
)
_EXPECT_TEXT_CONTENT_CHAIN_PATTERN = re.compile(
    r"expect\((?P<actual>.*?)\)\s*\.textContent\(\)\s*\.toBe\((?P<expected>[^;]*?)\)",
    re.DOTALL,
)
_UNSUPPORTED_SELECTOR_PATTERN = re.compile(r"(?<![\w$])(?P<method>\$\$?)(?=\s*\()")
_SELENIUM_BY_PATTERN = re.compile(r"\bBy\.(?:css|xpath|id|name|className|tagName|linkText|partialLinkText)\b")
_SCRIPT_IMPORT_PATTERN = re.compile(r"(?:from\s*|import\s*\(\s*)['\"]([^'\"]+)['\"]")
_PAGE_LOCATOR_ACTION_PATTERN = re.compile(
    r"(?P<page>(?:this\.)?page)\.(?P<method>"
    r"fill|type|click|dblclick|check|uncheck|hover|focus|blur|press|"
    r"selectOption|setInputFiles|tap|dispatchEvent"
    r")\s*\("
)


class WorkflowEventBus:
    """In-memory WebSocket fan-out per workflow run_id."""

    def __init__(self) -> None:
        self._subscribers: dict[str, set[WebSocket]] = {}

    async def connect(self, run_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._subscribers.setdefault(run_id, set()).add(ws)

    def disconnect(self, run_id: str, ws: WebSocket) -> None:
        subs = self._subscribers.get(run_id)
        if subs:
            subs.discard(ws)
            if not subs:
                self._subscribers.pop(run_id, None)

    async def emit(self, run_id: str, event_type: str, payload: dict[str, Any]) -> None:
        subs = list(self._subscribers.get(run_id, set()))
        if not subs:
            return
        message = json.dumps({"type": event_type, "run_id": run_id, "payload": payload}, default=str)
        for ws in subs:
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(run_id, ws)


event_bus = WorkflowEventBus()
_active_tasks: dict[str, asyncio.Task[None]] = {}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return slug[:40] or "Workflow"


async def _add_log(
    run_id: str,
    stage_key: str,
    agent_name: str,
    message: str,
    level: str = "info",
) -> None:
    async with AsyncSessionLocal() as db:
        entry = WorkflowLog(
            run_id=run_id,
            stage_key=stage_key,
            agent_name=agent_name,
            level=level,
            message=message,
        )
        db.add(entry)
        await db.commit()
        await db.refresh(entry)
        await event_bus.emit(
            run_id,
            "log",
            {
                "id": entry.id,
                "stage_key": entry.stage_key,
                "agent_name": entry.agent_name,
                "level": entry.level,
                "message": entry.message,
                "created_at": entry.created_at.isoformat(),
            },
        )


async def _update_stage(
    run_id: str,
    stage_number: int,
    status: str,
    progress_pct: int,
    summary_json: dict[str, Any] | None = None,
    error_message: str | None = None,
) -> None:
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(WorkflowStage).where(
                WorkflowStage.run_id == run_id,
                WorkflowStage.stage_number == stage_number,
            )
        )
        stage = res.scalar_one()
        previous_status = stage.status
        stage.status = status
        stage.progress_pct = progress_pct
        if summary_json is not None:
            stage.summary_json = summary_json
        if error_message is not None:
            stage.error_message = error_message
        if status == "running":
            if previous_status != "running":
                stage.started_at = _utc_now()
            stage.finished_at = None
            stage.error_message = None
        if status in {"completed", "failed", "skipped"}:
            stage.finished_at = _utc_now()

        run_res = await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))
        run = run_res.scalar_one()
        run.current_stage = stage_number
        await db.commit()

        await event_bus.emit(
            run_id,
            "stage_update",
            {
                "stage_number": stage.stage_number,
                "stage_key": stage.stage_key,
                "agent_name": stage.agent_name,
                "status": stage.status,
                "progress_pct": stage.progress_pct,
                "summary_json": stage.summary_json,
                "error_message": stage.error_message,
            },
        )


async def _skip_pending_stages(run_id: str, failed_stage_number: int) -> None:
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(WorkflowStage)
            .where(
                WorkflowStage.run_id == run_id,
                WorkflowStage.stage_number > failed_stage_number,
                WorkflowStage.status == "pending",
            )
            .order_by(WorkflowStage.stage_number)
        )
        stages = res.scalars().all()
        for stage in stages:
            stage.status = "skipped"
            stage.error_message = f"Not run because stage {failed_stage_number} failed."
            stage.finished_at = _utc_now()
        await db.commit()

    for stage in stages:
        await event_bus.emit(
            run_id,
            "stage_update",
            {
                "stage_number": stage.stage_number,
                "stage_key": stage.stage_key,
                "agent_name": stage.agent_name,
                "status": stage.status,
                "progress_pct": stage.progress_pct,
                "summary_json": stage.summary_json,
                "error_message": stage.error_message,
            },
        )


async def _set_run_status(
    run_id: str,
    status: str,
    error_message: str | None = None,
    qa_execution_id: str | None = None,
) -> None:
    async with AsyncSessionLocal() as db:
        res = await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))
        run = res.scalar_one()
        run.status = status
        if error_message is not None:
            run.error_message = error_message
        if qa_execution_id is not None:
            run.qa_execution_id = qa_execution_id
        if status == "running" and run.started_at is None:
            run.started_at = _utc_now()
        if status in {"completed", "partially_completed", "failed"}:
            run.finished_at = _utc_now()
        await db.commit()

    await event_bus.emit(
        run_id,
        "run_status",
        {
            "status": status,
            "error_message": error_message,
            "qa_execution_id": qa_execution_id,
        },
    )


def launch_workflow_background(
    run_id: str,
    resume_from_execution: bool = False,
    regenerate_scripts: bool = False,
) -> None:
    task = asyncio.create_task(
        _execute_pipeline(
            run_id,
            resume_from_execution=resume_from_execution,
            regenerate_scripts=regenerate_scripts,
        )
    )
    _active_tasks[run_id] = task
    task.add_done_callback(lambda _: _active_tasks.pop(run_id, None))


async def _execute_pipeline(
    run_id: str,
    resume_from_execution: bool = False,
    regenerate_scripts: bool = False,
) -> None:
    llm = LLMClient()
    current_stage = 1
    current_key = "analyze_inputs"
    current_agent = "QA Orchestrator"

    try:
        await _set_run_status(run_id, "running", error_message=None)

        async with AsyncSessionLocal() as db:
            res = await db.execute(
                select(WorkflowRun)
                .options(selectinload(WorkflowRun.test_cases), selectinload(WorkflowRun.scripts))
                .where(WorkflowRun.id == run_id)
            )
            run = res.scalar_one()

        # Load existing QA agent definitions via the unified MCP server
        agent_defs_payload = await call_mcp_tool("read_agent_definitions")
        definitions: dict[str, str] = agent_defs_payload.get("definitions", {})
        await _add_log(
            run_id,
            "analyze_inputs" if not resume_from_execution else "execute_tests",
            "QA Orchestrator",
            f"Loaded QA agent definitions via MCP: {', '.join(agent_defs_payload.get('loaded_files', []))}.",
        )

        extracted_context: dict[str, Any] = run.extracted_context_json or {}
        cases_list: list[dict[str, Any]] = []
        test_case_files: list[str] = []
        written_scripts: list[dict[str, Any]] = []
        manual_only_cases: list[dict[str, Any]] = []

        if not resume_from_execution and not regenerate_scripts:
            # -----------------------------------------------------------------
            # STAGE 1: Analyse application and/or extract requirements
            # -----------------------------------------------------------------
            current_stage, current_key, current_agent = 1, "analyze_inputs", "Requirements & App Inspector"
            await _update_stage(run_id, 1, "running", 15)
            await _add_log(run_id, current_key, current_agent, "Starting input inspection and extraction via MCP.")

            doc_extraction: dict[str, Any] | None = None
            app_observation: dict[str, Any] | None = None

            if run.requirements_file_path:
                await _add_log(run_id, current_key, current_agent, f"Extracting requirements from {run.requirements_filename}.")
                doc_extraction = await call_mcp_tool(
                    "extract_requirements_document",
                    {"file_path": run.requirements_file_path},
                )
                await _add_log(
                    run_id,
                    current_key,
                    current_agent,
                    f"Extracted {doc_extraction.get('character_count', 0)} characters from {run.requirements_filename}.",
                )

            if run.application_url:
                await _add_log(run_id, current_key, current_agent, f"Inspecting live application URL: {run.application_url}")
                app_observation = await call_mcp_tool(
                    "inspect_application_url",
                    {"url": run.application_url, "run_code": run.run_code},
                )
                if not app_observation.get("ok"):
                    raise RuntimeError(
                        f"Application inspection failed for {run.application_url}: {app_observation.get('error', 'Unknown error')}"
                    )
                await _add_log(
                    run_id,
                    current_key,
                    current_agent,
                    f"Inspected '{app_observation.get('title', 'Page')}' — found {len(app_observation.get('inputs', []))} inputs, {len(app_observation.get('buttons', []))} buttons, {len(app_observation.get('links', []))} links.",
                )

            await _update_stage(run_id, 1, "running", 65)
            compact_obs_s1 = _compact_dom_for_prompt(app_observation)
            stage1_prompt = (
                "Analyse ONLY the supplied requirements document and/or observed DOM snapshot below. "
                "Do not invent features, endpoints, or business rules not present in the sources.\n\n"
                f"Testing mode: {run.testing_mode}\n"
                f"Target scope: {run.target_scope or 'Full accessible scope'}\n\n"
                f"Document Extraction JSON:\n{json.dumps(doc_extraction, indent=2)[:4000] if doc_extraction else 'None'}\n\n"
                f"Live Application Inspection JSON:\n{json.dumps(compact_obs_s1, indent=2)[:4500] if compact_obs_s1 else 'None'}\n\n"
                "Return strict JSON with keys:\n"
                "{\n"
                '  "summary": "concise factual summary",\n'
                '  "module_slug": "Short descriptive PascalCase name derived from the app or document (e.g. Login, Checkout, Inventory)",\n'
                '  "modules": ["list of identified modules"],\n'
                '  "functional_requirements": ["list of concrete requirements or observed flows"],\n'
                '  "discrepancies": ["any conflicts between requirements and observed UI, or empty"],\n'
                '  "gaps": [{"issue": "...", "impact": "..."}]\n'
                "}"
            )
            extracted_summary = await llm.generate_json(
                system_prompt=(
                    "You are the QA Requirements & Application Inspector following qa-orchestrator.agent.md.\n"
                    "Ground every field strictly in the provided inputs. Never fabricate details."
                ),
                user_prompt=stage1_prompt,
            )
            raw_slug = str(extracted_summary.get("module_slug") or "").strip()
            generic_slugs = {
                "",
                "shortpascalorsnakeslug",
                "module_slug",
                "modulename",
                "appmodule",
                "appfeature",
                "workflow",
                "example",
            }
            if raw_slug.lower() in generic_slugs or "pascal" in raw_slug.lower():
                fallback_name = (
                    (run.requirements_filename or "").rsplit(".", 1)[0]
                    or run.title
                    or "Workflow"
                )
                raw_slug = re.sub(r"(?i)sample|requirements|qa_run|qa_workflow", "", fallback_name).strip(" _-") or fallback_name
            extracted_context = {
                "summary": extracted_summary.get("summary", ""),
                "module_slug": _slugify(raw_slug),
                "modules": extracted_summary.get("modules") or ["Core Application"],
                "functional_requirements": extracted_summary.get("functional_requirements") or [],
                "discrepancies": extracted_summary.get("discrepancies") or [],
                "gaps": extracted_summary.get("gaps") or [],
                "document_extraction": {
                    "file_name": doc_extraction.get("file_name") if doc_extraction else None,
                    "character_count": doc_extraction.get("character_count") if doc_extraction else 0,
                    "excerpt": (doc_extraction.get("text") or "")[:3000] if doc_extraction else "",
                },
                "application_observation": app_observation,
            }

            async with AsyncSessionLocal() as db:
                r = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))).scalar_one()
                r.extracted_context_json = extracted_context
                await db.commit()

            await _update_stage(
                run_id,
                1,
                "completed",
                100,
                summary_json={
                    "modules": extracted_context["modules"],
                    "requirements_count": len(extracted_context["functional_requirements"]),
                    "gaps_count": len(extracted_context["gaps"]),
                    "inspected_url": app_observation.get("final_url") if app_observation else None,
                },
            )
            await event_bus.emit(run_id, "context_ready", extracted_context)
            await _add_log(run_id, current_key, current_agent, "Stage 1 completed.", level="success")

            # -----------------------------------------------------------------
            # STAGE 2: Generate positive, negative, boundary & functional cases
            # -----------------------------------------------------------------
            current_stage, current_key, current_agent = 2, "generate_test_cases", "Test Case Generator"
            await _update_stage(run_id, 2, "running", 20)
            await _add_log(run_id, current_key, current_agent, "Applying test-case-generator.agent.md rules.")

            tc_agent_instructions = definitions.get("test-case-generator.agent.md", "")[:3000]
            tc_prefix = f"TC_{_slugify(extracted_context['module_slug']).upper()[:8]}"
            tc_context = {k: v for k, v in extracted_context.items() if k != "application_observation"}
            stage2_prompt = (
                "Generate comprehensive test cases covering Positive, Negative, Boundary Value, Validation, "
                "and Functional scenarios strictly grounded in the extracted context below.\n"
                f"Use unique sequential IDs starting with `{tc_prefix}_001`, `{tc_prefix}_002`, etc.\n"
                "Generate between 6 and 8 high-signal, non-duplicate test cases covering positive, negative, "
                "boundary, and functional categories.\n\n"
                f"Extracted Context:\n{json.dumps(tc_context, indent=2)[:4500]}\n\n"
                "Return strict JSON:\n"
                "{\n"
                '  "test_cases": [\n'
                "    {\n"
                f'      "tc_id": "{tc_prefix}_001",\n'
                '      "module": "Module Name",\n'
                '      "scenario": "Short scenario title",\n'
                '      "description": "Detailed test description",\n'
                '      "preconditions": "Initial state",\n'
                '      "steps": "1. Step one\\n2. Step two",\n'
                '      "test_data": "Concrete inputs",\n'
                '      "expected_result": "Observable measurable result",\n'
                '      "priority": "High|Medium|Low",\n'
                '      "test_type": "Positive, Functional | Negative, Validation | Boundary Value | etc.",\n'
                '      "source": "Requirement-based | Application-observation-based | Both"\n'
                "    }\n"
                "  ]\n"
                "}"
            )
            tc_response = await llm.generate_json(
                system_prompt=f"Follow these specialist instructions strictly:\n\n{tc_agent_instructions}",
                user_prompt=stage2_prompt,
            )
            raw_cases = tc_response.get("test_cases") or []
            if not raw_cases:
                raise RuntimeError("Test Case Generator produced zero test cases.")

            seen_tc_ids: set[str] = set()
            for idx, item in enumerate(raw_cases, start=1):
                tc_id = str(item.get("tc_id") or f"{tc_prefix}_{idx:03d}").strip()
                if tc_id in seen_tc_ids:
                    tc_id = f"{tc_prefix}_{idx:03d}"
                seen_tc_ids.add(tc_id)
                cases_list.append(
                    {
                        "tc_id": tc_id,
                        "module": str(item.get("module") or extracted_context["modules"][0]),
                        "scenario": str(item.get("scenario") or f"Scenario {idx}"),
                        "description": str(item.get("description") or item.get("scenario") or ""),
                        "preconditions": str(item.get("preconditions") or ""),
                        "steps": str(item.get("steps") or ""),
                        "test_data": str(item.get("test_data") or ""),
                        "expected_result": str(item.get("expected_result") or ""),
                        "priority": str(item.get("priority") or "Medium"),
                        "test_type": str(item.get("test_type") or "Functional"),
                        "source": str(
                            item.get("source")
                            or (
                                "Both"
                                if run.testing_mode == "both"
                                else "Application-observation-based"
                                if run.application_url
                                else "Requirement-based"
                            )
                        ),
                    }
                )

            tc_markdown = render_test_cases_markdown(
                title=run.title,
                testing_mode=run.testing_mode,
                extracted_context=extracted_context,
                cases=cases_list,
            )
            tc_write_res = await call_mcp_tool(
                "write_test_cases",
                {
                    "run_code": run.run_code,
                    "module_slug": extracted_context["module_slug"],
                    "markdown_content": tc_markdown,
                    "structured_cases": cases_list,
                },
            )
            test_case_files = [tc_write_res["markdown_file"], tc_write_res["json_file"]]

            async with AsyncSessionLocal() as db:
                for tc in cases_list:
                    db.add(
                        GeneratedTestCase(
                            run_id=run_id,
                            artifact_path=tc_write_res["markdown_file"],
                            **tc,
                        )
                    )
                await db.commit()

            await _update_stage(
                run_id,
                2,
                "completed",
                100,
                summary_json={
                    "total_test_cases": len(cases_list),
                    "files": test_case_files,
                },
            )
            await event_bus.emit(
                run_id,
                "test_cases_ready",
                {"test_cases": cases_list, "files": test_case_files},
            )
            await _add_log(
                run_id,
                current_key,
                current_agent,
                f"Generated {len(cases_list)} unique test cases -> {tc_write_res['markdown_file']}",
                level="success",
            )

            # -----------------------------------------------------------------
            # STAGE 3: Generate Playwright TypeScript automation scripts
            # -----------------------------------------------------------------
            current_stage, current_key, current_agent = 3, "generate_scripts", "Test Script Generator"
            await _update_stage(run_id, 3, "running", 20)
            await _add_log(run_id, current_key, current_agent, "Inspecting existing test-scripts/ framework via MCP.")
            existing_artifacts = await call_mcp_tool("list_existing_qa_artifacts")

            written_scripts, manual_only_cases = await _generate_and_validate_scripts(
                run_id=run_id,
                run_code=run.run_code,
                application_url=run.application_url,
                extracted_context=extracted_context,
                cases_list=cases_list,
                existing_artifacts=existing_artifacts,
                script_agent_instructions=definitions.get("test-script-generator.agent.md", ""),
                llm=llm,
            )

            await _update_stage(
                run_id,
                3,
                "completed",
                100,
                summary_json={
                    "scripts": [s["file_path"] for s in written_scripts],
                    "manual_only_cases": manual_only_cases,
                    "typecheck_passed": all(bool(s.get("typecheck_passed")) for s in written_scripts),
                },
            )
            await event_bus.emit(
                run_id,
                "scripts_ready",
                {"scripts": written_scripts, "manual_only_cases": manual_only_cases},
            )
            await _add_log(
                run_id,
                current_key,
                current_agent,
                f"Generated {len(written_scripts)} TypeScript files and verified `tsc --noEmit`.",
                level="success",
            )

            # Requirements-Only Gate before UI execution
            if not run.application_url:
                await _update_stage(
                    run_id,
                    4,
                    "awaiting_url",
                    0,
                    summary_json={"reason": "Application URL or configured environment required before UI execution."},
                )
                await _set_run_status(run_id, "awaiting_url")
                await _add_log(
                    run_id,
                    "execute_tests",
                    "QA Orchestrator",
                    "Paused before Stage 4: Provide an Application URL or select a configured environment to run Playwright UI tests.",
                    level="warning",
                )
                return
        elif regenerate_scripts:
            # Regenerate Stage 3 scripts from persisted Stage 1 context & Stage 2 test cases
            async with AsyncSessionLocal() as db:
                res = await db.execute(
                    select(WorkflowRun)
                    .options(selectinload(WorkflowRun.test_cases), selectinload(WorkflowRun.scripts))
                    .where(WorkflowRun.id == run_id)
                )
                run = res.scalar_one()
                if not run.test_cases:
                    raise RuntimeError("Cannot regenerate scripts: no test cases exist for this run.")
                cases_list = [
                    {
                        "tc_id": c.tc_id,
                        "module": c.module,
                        "scenario": c.scenario,
                        "description": c.description,
                        "preconditions": c.preconditions,
                        "steps": c.steps,
                        "test_data": c.test_data,
                        "expected_result": c.expected_result,
                        "priority": c.priority,
                        "test_type": c.test_type,
                        "source": c.source,
                    }
                    for c in run.test_cases
                ]
                test_case_files = sorted({c.artifact_path for c in run.test_cases if c.artifact_path})
                old_script_paths = [s.file_path for s in run.scripts]
                for existing_script in run.scripts:
                    await db.delete(existing_script)
                await db.commit()

            if old_script_paths:
                await call_mcp_tool("delete_playwright_scripts", {"relative_paths": old_script_paths})

            current_stage, current_key, current_agent = 3, "generate_scripts", "Test Script Generator"
            await _update_stage(run_id, 3, "running", 20, error_message=None)
            await _add_log(run_id, current_key, current_agent, "Regenerating Playwright TypeScript scripts via MCP.")
            existing_artifacts = await call_mcp_tool("list_existing_qa_artifacts")

            written_scripts, manual_only_cases = await _generate_and_validate_scripts(
                run_id=run_id,
                run_code=run.run_code,
                application_url=run.application_url,
                extracted_context=extracted_context,
                cases_list=cases_list,
                existing_artifacts=existing_artifacts,
                script_agent_instructions=definitions.get("test-script-generator.agent.md", ""),
                llm=llm,
            )

            await _update_stage(
                run_id,
                3,
                "completed",
                100,
                summary_json={
                    "scripts": [s["file_path"] for s in written_scripts],
                    "manual_only_cases": manual_only_cases,
                    "typecheck_passed": all(bool(s.get("typecheck_passed")) for s in written_scripts),
                },
            )
            await event_bus.emit(
                run_id,
                "scripts_ready",
                {"scripts": written_scripts, "manual_only_cases": manual_only_cases},
            )
            await _add_log(
                run_id,
                current_key,
                current_agent,
                f"Regenerated {len(written_scripts)} TypeScript files and verified `tsc --noEmit`.",
                level="success",
            )

            if not run.application_url:
                await _update_stage(
                    run_id,
                    4,
                    "awaiting_url",
                    0,
                    summary_json={"reason": "Application URL or configured environment required before UI execution."},
                )
                await _set_run_status(run_id, "awaiting_url")
                await _add_log(
                    run_id,
                    "execute_tests",
                    "QA Orchestrator",
                    "Paused before Stage 4: Provide an Application URL or select a configured environment to run Playwright UI tests.",
                    level="warning",
                )
                return
        else:
            # Resuming after user supplied URL/environment
            async with AsyncSessionLocal() as db:
                res = await db.execute(
                    select(WorkflowRun)
                    .options(selectinload(WorkflowRun.test_cases), selectinload(WorkflowRun.scripts))
                    .where(WorkflowRun.id == run_id)
                )
                run = res.scalar_one()
                cases_list = [
                    {
                        "tc_id": c.tc_id,
                        "module": c.module,
                        "scenario": c.scenario,
                        "description": c.description,
                        "preconditions": c.preconditions,
                        "steps": c.steps,
                        "test_data": c.test_data,
                        "expected_result": c.expected_result,
                        "priority": c.priority,
                        "test_type": c.test_type,
                        "source": c.source,
                    }
                    for c in run.test_cases
                ]
                test_case_files = sorted({c.artifact_path for c in run.test_cases if c.artifact_path})
                written_scripts = [
                    {
                        "file_path": s.file_path,
                        "file_role": s.file_role,
                        "mapped_tc_ids": s.mapped_tc_ids,
                        "typecheck_passed": s.typecheck_passed,
                        "content": s.content,
                    }
                    for s in run.scripts
                ]

            # Inspect newly supplied URL and refresh Playwright scripts against real DOM before executing
            if run.application_url:
                await _add_log(
                    run_id,
                    "execute_tests",
                    "Requirements & App Inspector",
                    f"Inspecting newly supplied Application URL before execution: {run.application_url}",
                )
                app_observation = await call_mcp_tool(
                    "inspect_application_url",
                    {"url": run.application_url, "run_code": run.run_code},
                )
                if not app_observation.get("ok"):
                    raise RuntimeError(
                        f"Application inspection failed for {run.application_url}: {app_observation.get('error', 'Unknown error')}"
                    )
                extracted_context["application_observation"] = app_observation
                async with AsyncSessionLocal() as db:
                    r = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))).scalar_one()
                    r.extracted_context_json = extracted_context
                    # Replace generated scripts with live-DOM grounded scripts before execution
                    for existing_script in (await db.execute(select(AutomationScript).where(AutomationScript.run_id == run_id))).scalars():
                        await db.delete(existing_script)
                    await db.commit()

                existing_artifacts = await call_mcp_tool("list_existing_qa_artifacts")
                written_scripts, manual_only_cases = await _generate_and_validate_scripts(
                    run_id=run_id,
                    run_code=run.run_code,
                    application_url=run.application_url,
                    extracted_context=extracted_context,
                    cases_list=cases_list,
                    existing_artifacts=existing_artifacts,
                    script_agent_instructions=definitions.get("test-script-generator.agent.md", ""),
                    llm=llm,
                )
                await event_bus.emit(
                    run_id,
                    "scripts_ready",
                    {"scripts": written_scripts, "manual_only_cases": manual_only_cases},
                )

        # -----------------------------------------------------------------
        # STAGE 4: Execute tests via existing Playwright wrapper
        # -----------------------------------------------------------------
        current_stage, current_key, current_agent = 4, "execute_tests", "Playwright Execution Runner"
        await _update_stage(run_id, 4, "running", 20)
        spec_entry = next((s for s in written_scripts if s["file_role"] == "spec"), None)
        if not spec_entry:
            raise RuntimeError("No Playwright spec file was generated to execute.")

        spec_rel = spec_entry["file_path"]
        if spec_rel.startswith("test-scripts/"):
            spec_rel = spec_rel[len("test-scripts/") :]

        await _add_log(
            run_id,
            current_key,
            current_agent,
            f"Executing `node run-qa-execution.cjs {spec_rel}` against {run.application_url}.",
        )
        exec_raw = await call_mcp_tool(
            "execute_playwright_suite",
            {"spec_relative_path": spec_rel, "target_url": run.application_url or ""},
        )
        qa_execution_id = exec_raw.get("qa_execution_id")
        if not qa_execution_id:
            raise RuntimeError(
                f"Playwright wrapper did not reserve a QA_EXECUTION_ID. stderr={exec_raw.get('stderr', '')}"
            )

        await _add_log(
            run_id,
            current_key,
            current_agent,
            f"Playwright run {qa_execution_id} finished with exit code {exec_raw.get('exit_code')}. Collecting evidence...",
        )
        evidence = await call_mcp_tool("read_execution_evidence", {"execution_id": qa_execution_id})
        metrics = parse_playwright_results(evidence.get("results_json"))
        metrics["observed_inputs"] = (
            (extracted_context.get("application_observation") or {}).get("inputs") or []
        )

        if exec_raw.get("exit_code") != 0 and _is_repairable_runtime_failure(metrics):
            await _add_log(
                run_id,
                current_key,
                current_agent,
                f"Run {qa_execution_id} has automation-specific locator/API failures. "
                "Attempting one evidence-grounded repair; the original execution archive will be retained.",
                level="warning",
            )
            original_scripts = [dict(item) for item in written_scripts]
            repaired_scripts = await _repair_runtime_script_bundle(
                run_code=run.run_code,
                written_scripts=written_scripts,
                cases_list=cases_list,
                app_observation=extracted_context.get("application_observation"),
                metrics=metrics,
                script_agent_instructions=definitions.get("test-script-generator.agent.md", ""),
                llm=llm,
            )
            repaired_files = [
                {
                    "relative_path": (
                        item["file_path"][len("test-scripts/") :]
                        if item["file_path"].startswith("test-scripts/")
                        else item["file_path"]
                    ),
                    "content": item["content"],
                }
                for item in repaired_scripts
                if item["file_role"] in {"page_object", "test_data", "spec"}
            ]
            repair_check = await call_mcp_tool(
                "write_playwright_scripts",
                {"run_code": run.run_code, "files": repaired_files},
            )
            if not repair_check.get("typecheck_passed"):
                restored = await call_mcp_tool(
                    "write_playwright_scripts",
                    {
                        "run_code": run.run_code,
                        "files": [
                            {
                                "relative_path": (
                                    item["file_path"][len("test-scripts/") :]
                                    if item["file_path"].startswith("test-scripts/")
                                    else item["file_path"]
                                ),
                                "content": item["content"],
                            }
                            for item in original_scripts
                            if item["file_role"] in {"page_object", "test_data", "spec"}
                        ],
                    },
                )
                if not restored.get("typecheck_passed"):
                    raise RuntimeError(
                        "Runtime repair failed TypeScript validation and the previously validated scripts "
                        "could not be restored."
                    )
                await _add_log(
                    run_id,
                    current_key,
                    current_agent,
                    "Runtime repair was rejected because `tsc --noEmit` failed; restored the previously "
                    "validated scripts and retained the original execution result.",
                    level="warning",
                )
            else:
                written_scripts = repaired_scripts
                async with AsyncSessionLocal() as db:
                    for script in written_scripts:
                        res = await db.execute(
                            select(AutomationScript).where(
                                AutomationScript.run_id == run_id,
                                AutomationScript.file_path == script["file_path"],
                            )
                        )
                        record = res.scalar_one_or_none()
                        if record is None:
                            raise RuntimeError(
                                f"Cannot persist runtime-repaired script; missing record for {script['file_path']}."
                            )
                        record.content = script["content"]
                        record.typecheck_passed = True
                    await db.commit()

                retry_raw = await call_mcp_tool(
                    "execute_playwright_suite",
                    {"spec_relative_path": spec_rel, "target_url": run.application_url or ""},
                )
                retry_execution_id = retry_raw.get("qa_execution_id")
                if not retry_execution_id:
                    raise RuntimeError(
                        "Playwright wrapper did not reserve a retry archive. "
                        f"stderr={retry_raw.get('stderr', '')}"
                    )
                await _add_log(
                    run_id,
                    current_key,
                    current_agent,
                    f"Typechecked repaired scripts and started retained retry archive {retry_execution_id}.",
                )
                retry_evidence = await call_mcp_tool(
                    "read_execution_evidence",
                    {"execution_id": retry_execution_id},
                )
                retry_metrics = parse_playwright_results(retry_evidence.get("results_json"))
                retry_metrics["observed_inputs"] = metrics["observed_inputs"]
                await _add_log(
                    run_id,
                    current_key,
                    current_agent,
                    f"Runtime repair retry {retry_execution_id} finished with exit code "
                    f"{retry_raw.get('exit_code')}: {retry_metrics['passed']}/{retry_metrics['total']} passed.",
                    level="success" if retry_raw.get("exit_code") == 0 else "warning",
                )
                exec_raw = retry_raw
                qa_execution_id = retry_execution_id
                evidence = retry_evidence
                metrics = retry_metrics

        async with AsyncSessionLocal() as db:
            db.add(
                ExecutionResult(
                    run_id=run_id,
                    qa_execution_id=qa_execution_id,
                    total=metrics["total"],
                    passed=metrics["passed"],
                    failed=metrics["failed"],
                    skipped=metrics["skipped"],
                    flaky=metrics["flaky"],
                    pass_rate=metrics["pass_rate"],
                    duration_seconds=metrics["duration_seconds"],
                    exit_code=exec_raw.get("exit_code"),
                    results_json_path=evidence.get("results_file"),
                    html_report_path=evidence.get("html_report"),
                    evidence_files=evidence.get("evidence_files", []),
                    test_outcomes=metrics["test_outcomes"],
                    raw_results_json=evidence.get("results_json"),
                )
            )
            r = (await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))).scalar_one()
            r.qa_execution_id = qa_execution_id
            await db.commit()

        await _update_stage(
            run_id,
            4,
            "completed",
            100,
            summary_json={
                "qa_execution_id": qa_execution_id,
                "total": metrics["total"],
                "passed": metrics["passed"],
                "failed": metrics["failed"],
                "skipped": metrics["skipped"],
                "pass_rate": metrics["pass_rate"],
                "html_report": evidence.get("html_report"),
            },
        )
        await event_bus.emit(
            run_id,
            "execution_ready",
            {
                "qa_execution_id": qa_execution_id,
                **metrics,
                "results_json_path": evidence.get("results_file"),
                "html_report_path": evidence.get("html_report"),
                "evidence_files": evidence.get("evidence_files", []),
            },
        )
        await _add_log(
            run_id,
            current_key,
            current_agent,
            f"Execution complete ({qa_execution_id}): {metrics['passed']}/{metrics['total']} passed ({metrics['pass_rate']}%).",
            level="success" if metrics["failed"] == 0 else "warning",
        )

        # -----------------------------------------------------------------
        # STAGE 5: Analyse actual execution results
        # -----------------------------------------------------------------
        current_stage, current_key, current_agent = 5, "analyze_results", "Test Analysis Agent"
        await _update_stage(run_id, 5, "running", 25)
        await _add_log(run_id, current_key, current_agent, "Analysing Playwright results using test-analysis.agent.md.")

        analysis_prompt = (
            "Analyse the ACTUAL Playwright execution outcomes below. Never invent failures, defects, or root causes.\n"
            "If all tests passed, confirm zero failures and identify real coverage gaps or automation improvements.\n"
            "If any test failed, classify each failure accurately (Application defect | Automation script defect | Locator issue | Test data issue | Environment issue | Inconclusive).\n\n"
            f"Execution ID: {qa_execution_id}\n"
            f"Metrics: {json.dumps({k: v for k, v in metrics.items() if k != 'test_outcomes'}, indent=2)}\n"
            f"Per-Test Outcomes:\n{json.dumps(metrics['test_outcomes'], indent=2)[:8000]}\n"
            f"Evidence Files:\n{json.dumps(evidence.get('evidence_files', []), indent=2)}\n\n"
            "Return strict JSON:\n"
            "{\n"
            '  "executive_summary": "concise evidence-based summary",\n'
            '  "confirmed_defects": ["list of confirmed defects or empty"],\n'
            '  "suspected_defects": ["list of suspected defects or empty"],\n'
            '  "automation_issues": ["list of script/locator issues observed or empty"],\n'
            '  "failure_analysis": [\n'
            "    {\n"
            '      "tc_id": "TC_...",\n'
            '      "classification": "Locator issue | Application defect | ...",\n'
            '      "observed_issue": "...",\n'
            '      "root_cause": "...",\n'
            '      "confidence": "High | Medium | Low",\n'
            '      "recommended_action": "..."\n'
            "    }\n"
            "  ],\n"
            '  "coverage_gaps": ["real gaps observed"],\n'
            '  "automation_quality_notes": "concise evaluation of POM, locators, assertions",\n'
            '  "recommendations": ["concrete improvements"],\n'
            '  "final_assessment": "overall QA readiness assessment"\n'
            "}"
        )
        analysis_data = await llm.generate_json(
            system_prompt=f"Follow these specialist instructions strictly:\n\n{definitions.get('test-analysis.agent.md', '')[:3000]}",
            user_prompt=analysis_prompt,
        )
        analysis_md = render_analysis_markdown(
            run_code=run.run_code,
            qa_execution_id=qa_execution_id,
            application_url=run.application_url,
            requirements_filename=run.requirements_filename,
            metrics=metrics,
            analysis_data=analysis_data,
            evidence_files=evidence.get("evidence_files", []),
        )
        await _update_stage(
            run_id,
            5,
            "completed",
            100,
            summary_json={
                "confirmed_defects": len(analysis_data.get("confirmed_defects") or []),
                "automation_issues": len(analysis_data.get("automation_issues") or []),
                "coverage_gaps": len(analysis_data.get("coverage_gaps") or []),
            },
        )
        await _add_log(run_id, current_key, current_agent, "Execution analysis completed.", level="success")

        # -----------------------------------------------------------------
        # STAGE 6: Generate consolidated QA report
        # -----------------------------------------------------------------
        current_stage, current_key, current_agent = 6, "consolidated_report", "QA Orchestrator"
        await _update_stage(run_id, 6, "running", 35)
        await _add_log(run_id, current_key, current_agent, "Evaluating end-to-end workflow and generating consolidated reports via MCP.")

        eval_prompt = (
            "Evaluate the completed 6-stage QA workflow across the 5 dimensions required by qa-orchestrator.agent.md.\n"
            f"Test cases generated: {len(cases_list)}\n"
            f"Scripts generated: {[s['file_path'] for s in written_scripts]}\n"
            f"Execution metrics: {json.dumps({k: v for k, v in metrics.items() if k != 'test_outcomes'})}\n"
            f"Analysis findings: {json.dumps(analysis_data, indent=2)[:4000]}\n\n"
            "Return strict JSON:\n"
            "{\n"
            '  "test_case_quality": {"status": "...", "notes": "..."},\n'
            '  "automation_quality": {"status": "...", "notes": "..."},\n'
            '  "execution_quality": {"status": "...", "notes": "..."},\n'
            '  "analysis_quality": {"status": "...", "notes": "..."},\n'
            '  "workflow_quality": {"status": "completed", "stages_completed": 6, "notes": "..."},\n'
            '  "overall_assessment": "concise factual assessment",\n'
            '  "key_findings": ["bullet 1", "bullet 2", "bullet 3"]\n'
            "}"
        )
        evaluation = await llm.generate_json(
            system_prompt="You are the QA Orchestrator evaluating workflow quality strictly from observed evidence.",
            user_prompt=eval_prompt,
        )

        preliminary_output_files = [
            *test_case_files,
            *[s["file_path"] for s in written_scripts],
            *evidence.get("evidence_files", []),
            f"reports/{qa_execution_id}_Test_Analysis_Report.md",
            f"reports/{qa_execution_id}_QA_Consolidated_Results.json",
            f"reports/{qa_execution_id}_QA_Consolidated_Report.md",
            "reports/QA_Consolidated_Results.json",
            "reports/QA_Consolidated_Report.md",
        ]
        consolidated_json, consolidated_md = build_consolidated_outputs(
            run_code=run.run_code,
            qa_execution_id=qa_execution_id,
            testing_mode=run.testing_mode,
            application_url=run.application_url,
            requirements_filename=run.requirements_filename,
            workflow_status="completed",
            test_cases=cases_list,
            test_case_files=test_case_files,
            scripts=written_scripts,
            manual_only_cases=manual_only_cases,
            metrics=metrics,
            results_file=evidence.get("results_file"),
            html_report=evidence.get("html_report"),
            evidence_files=evidence.get("evidence_files", []),
            analysis_report_path=f"reports/{qa_execution_id}_Test_Analysis_Report.md",
            analysis_data=analysis_data,
            evaluation=evaluation,
            output_files=preliminary_output_files,
        )

        report_paths = await call_mcp_tool(
            "write_qa_reports",
            {
                "execution_id": qa_execution_id,
                "run_code": run.run_code,
                "analysis_markdown": analysis_md,
                "consolidated_json_str": json.dumps(consolidated_json),
                "consolidated_markdown": consolidated_md,
                "update_latest_consolidated": True,
            },
        )

        async with AsyncSessionLocal() as db:
            db.add(
                QAReport(
                    run_id=run_id,
                    analysis_report_path=report_paths.get("analysis_report"),
                    consolidated_json_path=report_paths.get("run_consolidated_json"),
                    consolidated_md_path=report_paths.get("run_consolidated_md"),
                    analysis_markdown=analysis_md,
                    consolidated_markdown=consolidated_md,
                    consolidated_json=consolidated_json,
                )
            )
            await db.commit()

        await _update_stage(
            run_id,
            6,
            "completed",
            100,
            summary_json=report_paths,
        )
        await event_bus.emit(
            run_id,
            "report_ready",
            {
                **report_paths,
                "analysis_markdown": analysis_md,
                "consolidated_markdown": consolidated_md,
                "consolidated_json": consolidated_json,
            },
        )
        await _set_run_status(run_id, "completed", qa_execution_id=qa_execution_id)
        await _add_log(
            run_id,
            current_key,
            current_agent,
            f"Consolidated QA report generated -> {report_paths.get('run_consolidated_md')}",
            level="success",
        )

    except Exception as exc:
        err_msg = str(exc)
        await _add_log(run_id, current_key, current_agent, f"Stage failed: {err_msg}", level="error")
        await _update_stage(run_id, current_stage, "failed", 0, error_message=err_msg)
        await _skip_pending_stages(run_id, current_stage)
        await _set_run_status(run_id, "failed", error_message=err_msg)


def _extract_ts_code(raw: str) -> str:
    text = raw.strip()
    match = re.search(r"```(?:typescript|ts)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text


def _repair_wait_for_exist(code: str) -> str:
    """Translate WDIO's existence wait to Playwright's attached-state locator wait."""

    def replace(match: re.Match[str]) -> str:
        options = match.group("options")
        if not options:
            return ".waitFor({ state: 'attached' })"

        body = options[1:-1].strip()
        timeout = re.fullmatch(r"timeout\s*:\s*([^,]+)", body)
        if not timeout:
            return match.group(0)
        return f".waitFor({{ state: 'attached', timeout: {timeout.group(1).strip()} }})"

    return _WAIT_FOR_EXIST_PATTERN.sub(replace, code)


def _repair_wait_for_assertion_chains(code: str) -> str:
    """Use Playwright expect matchers instead of chaining assertions on Locator.waitFor()."""
    return _WAIT_FOR_ASSERTION_CHAIN_PATTERN.sub(
        lambda match: (
            f"await expect({match.group('locator')})"
            f"{match.group('negative') or ''}.{match.group('matcher')}({match.group('arguments')})"
        ),
        code,
    )


def _repair_expect_text_content_chains(code: str) -> str:
    """Convert locator text assertions accidentally chained from expect() into Playwright matchers."""

    def replace(match: re.Match[str]) -> str:
        locator = match.group("actual").strip()
        if locator.startswith("await "):
            locator = locator[6:].strip()
        if locator.endswith(".textContent()"):
            locator = locator[: -len(".textContent()")].strip()
        return f"await expect({locator}).toHaveText({match.group('expected')})"

    return _EXPECT_TEXT_CONTENT_CHAIN_PATTERN.sub(replace, code)


def _repair_page_object_page_references(code: str) -> str:
    return re.sub(r"(?<![\w.])page\.", "this.page.", code)


def _repair_page_locator_actions(code: str, locator_names: set[str]) -> str:
    """Call Locator actions directly instead of passing Locator objects as Page selectors."""
    replacements: list[tuple[int, int, str]] = []

    for match in _PAGE_LOCATOR_ACTION_PATTERN.finditer(code):
        open_paren = match.end() - 1
        args: list[str] = []
        arg_start = open_paren + 1
        paren_depth = 1
        bracket_depth = 0
        brace_depth = 0
        quote: str | None = None
        escaped = False
        close_paren: int | None = None

        for index in range(arg_start, len(code)):
            char = code[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
                continue
            if char in {"'", '"', "`"}:
                quote = char
            elif char == "(":
                paren_depth += 1
            elif char == ")":
                paren_depth -= 1
                if paren_depth == 0:
                    args.append(code[arg_start:index].strip())
                    close_paren = index
                    break
            elif char == "[":
                bracket_depth += 1
            elif char == "]":
                bracket_depth -= 1
            elif char == "{":
                brace_depth += 1
            elif char == "}":
                brace_depth -= 1
            elif char == "," and paren_depth == 1 and bracket_depth == 0 and brace_depth == 0:
                args.append(code[arg_start:index].strip())
                arg_start = index + 1

        if close_paren is None or not args:
            continue

        locator = args[0]
        locator_match = re.fullmatch(
            r"(?:(?:[A-Za-z_$]\w*)\.)?([A-Za-z_$]\w*)",
            locator,
        )
        if not locator_match or locator_match.group(1) not in locator_names:
            continue

        method = match.group("method")
        locator_method = "pressSequentially" if method == "type" else method
        if method in {"fill", "type"} and len(args) < 2:
            continue
        remaining_args = args[1:]
        replacement = f"{locator}.{locator_method}({', '.join(remaining_args)})"
        replacements.append((match.start(), close_paren + 1, replacement))

    for start, end, replacement in reversed(replacements):
        code = code[:start] + replacement + code[end:]
    return code


def _find_unsupported_playwright_methods(code: str) -> list[str]:
    """Return WebdriverIO/Selenium APIs and selector helpers that are not Playwright APIs."""
    unsupported = {match.group("method") for match in _UNSUPPORTED_METHOD_PATTERN.finditer(code)}
    unsupported.update(match.group("method") for match in _UNSUPPORTED_SELECTOR_PATTERN.finditer(code))
    if re.search(r"\.waitFor\s*\([^)]*\)\s*\.\s*(?:not|toBe\w+|toHave\w+)", code):
        unsupported.add("assertion chained to Locator.waitFor()")
    if _SELENIUM_BY_PATTERN.search(code):
        unsupported.add("Selenium By locators")
    for match in _SCRIPT_IMPORT_PATTERN.finditer(code):
        module = match.group(1).lower()
        if module == "webdriverio" or module.startswith("@wdio/") or module.startswith("selenium-webdriver"):
            unsupported.add(f"framework import {match.group(1)}")
    return sorted(unsupported)


def _repair_made_progress(previous: str, repaired: str) -> bool:
    return re.sub(r"\s+", "", previous) != re.sub(r"\s+", "", repaired)


def _validation_error_fingerprint(error: str) -> str:
    diagnostic_lines = [
        line for line in error.splitlines() if re.search(r"\berror TS\d+:", line)
    ]
    text = "\n".join(diagnostic_lines) if diagnostic_lines else error
    normalized = re.sub(r"\(\d+\s*,\s*\d+\)", "(#,#)", text)
    normalized = re.sub(r":\d+:\d+", ":#:#", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


def _extract_pom_interface(pom_code: str) -> str:
    """Extract public readonly Locator properties and async method signatures from generated POM."""
    props = re.findall(r"^\s*readonly\s+([a-zA-Z_]\w*)\s*:\s*Locator\s*;", pom_code, re.MULTILINE)
    methods = re.findall(
        r"^\s*(?:async\s+)?([a-zA-Z_]\w*\s*\([^)]*\)\s*(?::\s*[^{]+)?)\s*\{",
        pom_code,
        re.MULTILINE,
    )
    methods = [m.strip() for m in methods if not m.strip().startswith("constructor")]
    return (
        f"Public Locator properties: {', '.join(props) if props else 'none'}\n"
        "Public methods (MUST pass exact argument counts):\n"
        + ("\n".join(f"- {m}" for m in methods) if methods else "- open(): Promise<void>")
    )


def _sanitize_ts_files(pom_code: str, spec_code: str) -> tuple[str, str]:
    """Fix deterministic LLM Playwright-TypeScript quirks before tsc --noEmit."""
    # 1. Ensure POM imports `expect` if it uses `expect(...)`, and never imports `page` as value
    if "expect(" in pom_code:
        if re.search(r"import\s+type\s+\{", pom_code):
            pom_code = re.sub(
                r"import\s+type\s+\{\s*([^}]+)\s*\}\s+from\s+['\"]@playwright/test['\"];?",
                lambda m: (
                    "import { expect, "
                    + ", ".join(
                        f"type {p.strip()}"
                        for p in m.group(1).split(",")
                        if p.strip() and p.strip() != "expect"
                    )
                    + " } from '@playwright/test';"
                ),
                pom_code,
                count=1,
            )
        elif not re.search(r"import\s+\{[^}]*\bexpect\b", pom_code):
            pom_code = "import { expect } from '@playwright/test';\n" + pom_code

    # 2. Strip invalid `@playwright/test` value imports (e.g. `page`, `Page`, `Locator`) in spec
    def _clean_pw_spec_import(match: re.Match[str]) -> str:
        items = [part.strip() for part in match.group(1).split(",") if part.strip()]
        valid = [item for item in items if item in {"test", "expect"} or item.startswith("type ")]
        if "test" not in valid:
            valid.append("test")
        if "expect" not in valid:
            valid.insert(0, "expect")
        return f"import {{ {', '.join(dict.fromkeys(valid))} }} from '@playwright/test';"

    if re.search(r"import\s+\{[^}]+\}\s+from\s+['\"]@playwright/test['\"];?", spec_code):
        spec_code = re.sub(
            r"import\s+\{([^}]+)\}\s+from\s+['\"]@playwright/test['\"];?",
            _clean_pw_spec_import,
            spec_code,
            count=1,
        )
    else:
        spec_code = "import { expect, test } from '@playwright/test';\n" + spec_code

    # 3. Fix incorrect access to private `page` property on POM instances -> use Playwright fixture `page`
    spec_code = re.sub(r"expect\(\s*[a-zA-Z_]\w*\.page\s*\)", "expect(page)", spec_code)
    spec_code = re.sub(r"\b([a-zA-Z_]\w*)\.page\.", "page.", spec_code)
    spec_code = re.sub(r"expect\(\s*(?:pom|pageObject|loginPage)\s*\)\.toHaveURL", "expect(page).toHaveURL", spec_code)

    # 4. Ensure `test(..., async ({ page }) =>` provides `{ page }` fixture whenever `page` is used
    spec_code = re.sub(
        r"test\(\s*(['\"`][^'\"`]+['\"`])\s*,\s*async\s*\(\s*\)\s*=>",
        r"test(\1, async ({ page }) =>",
        spec_code,
    )

    return pom_code, spec_code


def _compact_dom_for_prompt(app_obs: dict[str, Any] | None) -> dict[str, Any] | None:
    if not app_obs:
        return None
    return {
        "title": app_obs.get("title"),
        "final_url": app_obs.get("final_url"),
        "http_status": app_obs.get("http_status"),
        "forms": app_obs.get("forms") or [],
        "headings": (app_obs.get("headings") or [])[:10],
        "inputs": app_obs.get("inputs") or [],
        "selects": app_obs.get("selects") or [],
        "buttons": app_obs.get("buttons") or [],
        "links": (app_obs.get("links") or [])[:15],
        "alerts": app_obs.get("alerts") or [],
        "alert_elements": app_obs.get("alert_elements") or [],
        "visible_text_excerpt": (app_obs.get("visible_text_excerpt") or "")[:4000],
    }


def _dom_value(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value or "").lower())


def _parse_ts_string_argument(arguments: str) -> str | None:
    match = re.match(r"""\s*(['"])(.*?)\1""", arguments, re.DOTALL)
    if not match:
        return None
    return match.group(2).replace(r"\'", "'").replace(r"\"", '"')


def _find_near_miss_dom_locators(pom_code: str, app_obs: dict[str, Any] | None) -> list[str]:
    """Detect generated input selectors that differ only from an observed control's identifier."""
    if not app_obs:
        return []

    input_fields = app_obs.get("inputs") or []
    locators = re.finditer(
        r"this\.(?P<property>[A-Za-z_$]\w*)\s*=\s*(?:this\.)?page\."
        r"(?P<method>getByPlaceholder|getByLabel|locator)\((?P<arguments>[^;\n]+)\);",
        pom_code,
    )
    issues: list[str] = []
    for locator in locators:
        args = locator.group("arguments")
        value = _parse_ts_string_argument(args)
        if not value:
            continue

        candidates: set[str] = set()
        if locator.group("method") == "getByPlaceholder":
            candidates = {
                str(field.get("placeholder"))
                for field in input_fields
                if field.get("placeholder")
            }
        elif locator.group("method") == "getByLabel":
            candidates = {
                str(candidate)
                for field in input_fields
                for candidate in (field.get("labelText"), field.get("ariaLabel"))
                if candidate
            }
        else:
            attr = re.search(
                r"""(?:name|id|placeholder|data-test|data-testid)\s*=\s*['"]([^'"]+)['"]""",
                value,
            )
            if not attr:
                continue
            attr_name = re.search(r"([\w-]+)\s*=", value)
            key_map = {
                "name": "name",
                "id": "id",
                "placeholder": "placeholder",
                "data-test": "dataTest",
                "data-testid": "dataTestId",
            }
            observed_key = key_map.get(attr_name.group(1)) if attr_name else None
            if observed_key:
                candidates = {
                    str(field.get(observed_key))
                    for field in input_fields
                    if field.get(observed_key)
                }

        normalized_target = _dom_value(value if locator.group("method") != "locator" else attr.group(1))
        near_matches = sorted(
            candidate
            for candidate in candidates
            if _dom_value(candidate) == normalized_target and candidate != (
                value if locator.group("method") != "locator" else attr.group(1)
            )
        )
        if near_matches:
            issues.append(
                f"{locator.group('property')} uses {value!r}, but observed DOM evidence contains "
                f"{', '.join(repr(item) for item in near_matches)}."
            )
    return issues


def _generated_bundle_issues(
    files_payload: list[dict[str, Any]],
    expected_tc_ids: list[str],
    app_obs: dict[str, Any] | None,
) -> dict[str, list[str]]:
    """Validate cross-file contracts that TypeScript's widened index signatures cannot catch."""
    issues_by_file: dict[str, list[str]] = {}
    by_role = {item["file_role"]: item for item in files_payload}
    pom = by_role.get("page_object")
    data = by_role.get("test_data")
    spec = by_role.get("spec")

    for item in files_payload:
        unsupported = _find_unsupported_playwright_methods(item["content"])
        if unsupported:
            issues_by_file.setdefault(item["relative_path"], []).append(
                "Unsupported Playwright APIs: " + ", ".join(unsupported)
            )

    if not (pom and data and spec):
        return issues_by_file

    pom_code = pom["content"]
    data_code = data["content"]
    spec_code = spec["content"]

    locator_properties = set(
        re.findall(r"^\s*readonly\s+([A-Za-z_$]\w*)\s*:\s*Locator\s*;", pom_code, re.MULTILINE)
    )
    assigned_properties = set(re.findall(r"\bthis\.([A-Za-z_$]\w*)\s*=", pom_code))
    missing_assignments = sorted(locator_properties - assigned_properties)
    if not locator_properties or missing_assignments:
        detail = (
            f"Page Object Locator properties are not initialized: {', '.join(missing_assignments)}."
            if missing_assignments
            else "Page Object must declare and initialize typed Locator properties."
        )
        issues_by_file.setdefault(pom["relative_path"], []).append(detail)

    data_ids = set(
        re.findall(r"""^\s*['"]?(TC_[A-Z0-9_]+)['"]?\s*:""", data_code, re.MULTILINE)
    )
    referenced_ids = set(re.findall(r"\btestData(?:\.|\[\s*['\"])(TC_[A-Z0-9_]+)", spec_code))
    data_fields_by_id = {
        case_id: set(re.findall(r"\b([A-Za-z_$]\w*)\s*:", body))
        for case_id, body in re.findall(
            r"""['"]?(TC_[A-Z0-9_]+)['"]?\s*:\s*\{([^{}]*)\}""",
            data_code,
            re.DOTALL,
        )
    }
    expected_ids = set(expected_tc_ids)
    if not re.search(r"export\s+const\s+testData\s*=\s*\{", data_code):
        issues_by_file.setdefault(data["relative_path"], []).append(
            "Export testData as an inferred object literal (not a widened Record index signature) "
            "so TypeScript can validate its exact fields."
        )
    if not re.search(r"\}\s*as\s+const\s*;?\s*$", data_code.strip()):
        issues_by_file.setdefault(data["relative_path"], []).append(
            "End the testData object with `as const` to preserve exact case and field types."
        )
    if data_ids != expected_ids:
        issues_by_file.setdefault(data["relative_path"], []).append(
            f"Test-data case IDs must exactly match the cases; missing={sorted(expected_ids - data_ids)}, "
            f"extra={sorted(data_ids - expected_ids)}."
        )
    if referenced_ids != expected_ids:
        issues_by_file.setdefault(spec["relative_path"], []).append(
            f"Spec test-data references must cover the exact case IDs; "
            f"missing={sorted(expected_ids - referenced_ids)}, extra={sorted(referenced_ids - expected_ids)}."
        )
    invalid_data_fields = sorted(
        {
            f"{case_id}.{field}"
            for case_id, field in re.findall(
                r"\btestData\.(TC_[A-Z0-9_]+)\.([A-Za-z_$]\w*)",
                spec_code,
            )
            if field not in data_fields_by_id.get(case_id, set())
        }
    )
    if invalid_data_fields:
        issues_by_file.setdefault(spec["relative_path"], []).append(
            "Spec references fields absent from the matching test-data entry: "
            + ", ".join(invalid_data_fields)
            + "."
        )

    title_ids = set(
        re.findall(
            r"""test(?:\.skip|\.only)?\s*\(\s*['"`](TC_[A-Z0-9_]+)\s*[-–]""",
            spec_code,
        )
    )
    if title_ids != expected_ids:
        issues_by_file.setdefault(spec["relative_path"], []).append(
            f"Spec test titles must preserve the exact case IDs; "
            f"missing={sorted(expected_ids - title_ids)}, extra={sorted(title_ids - expected_ids)}."
        )

    locator_issues = _find_near_miss_dom_locators(pom_code, app_obs)
    if locator_issues:
        issues_by_file.setdefault(pom["relative_path"], []).extend(locator_issues)
    return issues_by_file


def _is_repairable_runtime_failure(metrics: dict[str, Any]) -> bool:
    failed = [item for item in metrics.get("test_outcomes", []) if item.get("status") == "failed"]
    if not failed:
        return False
    repairable_patterns = (
        r"waiting for locator\(",
        r"strict mode violation",
        r"(?:is not a function|not a function)",
        r"unknown engine",
        r"unsupported.*(?:method|api)",
    )
    return all(
        any(re.search(pattern, str(item.get("error_message") or ""), re.IGNORECASE) for pattern in repairable_patterns)
        for item in failed
    )


async def _repair_runtime_script_bundle(
    run_code: str,
    written_scripts: list[dict[str, Any]],
    cases_list: list[dict[str, Any]],
    app_observation: dict[str, Any] | None,
    metrics: dict[str, Any],
    script_agent_instructions: str,
    llm: LLMClient,
) -> list[dict[str, Any]]:
    candidate = [dict(item) for item in written_scripts]
    by_role = {item["file_role"]: item for item in candidate}
    page_object = by_role.get("page_object")
    spec = by_role.get("spec")
    if not page_object or not spec:
        raise RuntimeError("Runtime repair requires the generated Page Object and spec.")

    failed_outcomes = [
        {
            "tc_id": item.get("tc_id"),
            "title": item.get("title"),
            "error": str(item.get("error_message") or "")[:1200],
        }
        for item in metrics.get("test_outcomes", [])
        if item.get("status") == "failed"
    ]
    dom_context = json.dumps(_compact_dom_for_prompt(app_observation), indent=2)
    repaired_pom = _extract_ts_code(
        await llm.generate_text(
            system_prompt=(
                "You are repairing a generated Playwright Page Object after a confirmed locator/API runtime failure. "
                "Use only the supplied observed DOM, preserve the existing typed POM contract, and return the complete "
                "TypeScript file in one fenced block. Do not edit assertions, requirements, or test data.\n\n"
                f"Project agent requirements:\n{script_agent_instructions}"
            ),
            user_prompt=(
                f"Workflow: {run_code}\nObserved DOM evidence:\n{dom_context}\n"
                f"Failed execution evidence:\n{json.dumps(failed_outcomes, indent=2)}\n"
                f"Current Page Object:\n```typescript\n{page_object['content']}\n```"
            ),
        )
    )
    if not _repair_made_progress(page_object["content"], repaired_pom):
        raise RuntimeError("Runtime repair made no progress in the Page Object; the same failure will not be retried.")

    _, current_spec = _sanitize_ts_files(repaired_pom, spec["content"])
    locator_names = set(
        re.findall(r"^\s*readonly\s+([A-Za-z_$]\w*)\s*:\s*Locator\s*;", repaired_pom, re.MULTILINE)
    )
    api_summary = _extract_pom_interface(repaired_pom)
    repaired_spec = _extract_ts_code(
        await llm.generate_text(
            system_prompt=(
                "You are repairing a generated Playwright TypeScript spec after a confirmed automation-specific "
                "runtime failure. Use the supplied Page Object signatures and observed DOM. Preserve every test case "
                "ID, expected result, assertion meaning, and test-data value. Return the complete file in one fenced block.\n\n"
                f"Project agent requirements:\n{script_agent_instructions}"
            ),
            user_prompt=(
                f"Workflow: {run_code}\nObserved DOM evidence:\n{dom_context}\n"
                f"Failed execution evidence:\n{json.dumps(failed_outcomes, indent=2)}\n"
                f"Test cases:\n{json.dumps(cases_list, indent=2)}\n"
                f"Page Object API:\n{api_summary}\n"
                f"Test data (read-only):\n```typescript\n{by_role['test_data']['content']}\n```\n"
                f"Current spec:\n```typescript\n{current_spec}\n```"
            ),
        )
    )
    repaired_pom, repaired_spec = _sanitize_ts_files(repaired_pom, repaired_spec)
    repaired_pom = _repair_page_object_page_references(repaired_pom)
    repaired_spec = _repair_page_locator_actions(repaired_spec, locator_names)

    page_object["content"] = repaired_pom
    spec["content"] = repaired_spec
    for item in candidate:
        if item["file_role"] == "page_object":
            item["content"] = _repair_wait_for_exist(item["content"])
        elif item["file_role"] == "spec":
            item["content"] = _repair_wait_for_exist(item["content"])
            item["content"] = _repair_wait_for_assertion_chains(item["content"])
            item["content"] = _repair_expect_text_content_chains(item["content"])

    original_by_role = {item["file_role"]: item["content"] for item in written_scripts}
    if not _repair_made_progress(page_object["content"], original_by_role["page_object"]) and not _repair_made_progress(
        spec["content"], original_by_role["spec"]
    ):
        raise RuntimeError("Runtime repair did not change the generated bundle; the same failure will not be retried.")

    bundle_for_validation = [
        {
            **item,
            "relative_path": (
                item["file_path"][len("test-scripts/") :]
                if item["file_path"].startswith("test-scripts/")
                else item["file_path"]
            ),
        }
        for item in candidate
    ]
    issues = _generated_bundle_issues(
        bundle_for_validation,
        [str(case["tc_id"]) for case in cases_list],
        app_observation,
    )
    if issues:
        raise RuntimeError(
            "Runtime repair did not pass generated-bundle validation: "
            + "; ".join(f"{path}: {messages}" for path, messages in issues.items())
        )
    return candidate


async def _generate_and_validate_scripts(
    run_id: str,
    run_code: str,
    application_url: str | None,
    extracted_context: dict[str, Any],
    cases_list: list[dict[str, Any]],
    existing_artifacts: dict[str, Any],
    script_agent_instructions: str,
    llm: LLMClient,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    raw_slug = str(extracted_context.get("module_slug") or "").strip()
    if not raw_slug or "pascal" in raw_slug.lower() or raw_slug.lower() in {"module_slug", "modulename", "appmodule", "workflow"}:
        raw_slug = "SauceDemo"
    slug = _slugify(raw_slug)
    run_suffix = _slugify(run_code)
    pom_rel = f"pages/{slug}_{run_suffix}Page.ts"
    data_rel = f"test-data/{slug.lower()}_{run_suffix.lower()}Data.ts"
    spec_rel = f"ui/{slug.lower()}_{run_suffix.lower()}.spec.ts"
    pom_class = f"{slug}{run_suffix}Page"
    pom_import = f"../pages/{slug}_{run_suffix}Page"
    data_import = f"../test-data/{slug.lower()}_{run_suffix.lower()}Data"

    compact_obs = _compact_dom_for_prompt(extracted_context.get("application_observation"))
    compact_cases = [
        {
            "tc_id": c["tc_id"],
            "module": c.get("module"),
            "scenario": c.get("scenario"),
            "description": c.get("description"),
            "preconditions": c.get("preconditions"),
            "steps": c.get("steps"),
            "test_data": c.get("test_data"),
            "expected_result": c.get("expected_result"),
            "test_type": c.get("test_type"),
            "source": c.get("source"),
        }
        for c in cases_list
    ]
    if not application_url or not compact_obs:
        return [], [
            {
                "tc_id": str(case["tc_id"]),
                "reason": "No inspected application DOM is available; UI automation remains blocked until locator evidence is supplied.",
            }
            for case in cases_list
        ]

    existing_page_objects = existing_artifacts.get("page_object_sources") or []
    existing_pom_context = "\n\n".join(
        f"Read-only reference `{item.get('relative_path')}`:\n```typescript\n"
        f"{str(item.get('content') or '')[:5000]}\n```"
        for item in existing_page_objects[:6]
    ) or "No existing Page Object source was reported."
    sys_prompt = (
        "You are a Senior Playwright TypeScript Engineer following test-script-generator.agent.md.\n"
        f"Repository script-generator instructions:\n{script_agent_instructions.strip()}\n\n"
        "Existing Playwright Page Objects are read-only architectural references; do not overwrite or edit them. "
        "Follow their Page/Locator ownership, constructor, typed method, and assertion patterns.\n"
        "Output ONLY valid TypeScript code inside a single ```typescript code block. No extra prose.\n"
        "Strict Playwright & TypeScript rules:\n"
        "1. In spec files, import ONLY `{ expect, test }` from `'@playwright/test'` — NEVER import `page` from `'@playwright/test'`. Receive `page` via `async ({ page }) => { ... }`.\n"
        "2. In Page Object files, declare `readonly` Locator properties WITHOUT initializers, and assign ALL of them INSIDE `constructor(private readonly page: Page) { ... }`.\n"
        "3. In spec files, NEVER access `pom.page` (it is private). Use `pom`'s public Locator properties/methods or the test callback's `page` fixture directly.\n"
        "4. Every POM method call MUST pass ALL required arguments with matching types.\n"
        "5. Use only Playwright APIs. For locator waits use `locator.waitFor({ state: 'attached' })` for DOM existence or `locator.waitFor({ state: 'visible' })` when visibility is required; use `expect(locator).toBeVisible()` for a visibility assertion.\n"
        "6. `locator.waitFor()` returns `Promise<void>`: NEVER chain `.not`, `.toBeVisible()`, or another matcher onto it. Use `await expect(locator).not.toBeVisible()` for a negative visibility assertion, or `locator.waitFor({ state: 'hidden' })` when only waiting for disappearance.\n"
        "7. Assertion matchers belong to `expect(locator)`: write `await expect(locator).toHaveText(value)`, never `expect(locator).textContent().toBe(value)`.\n"
        "8. In Page Object methods use the instance member `this.page`, never an unbound `page` identifier.\n"
        "9. NEVER shadow imported identifiers (`const caseData = testData.TC_...`, never `const testData = ...`).\n"
        "10. Never add `.ts` extensions to relative imports.\n"
        "11. Never emit WebdriverIO or Selenium APIs, imports, selectors, or syntax. Unsupported methods include "
        + ", ".join(UNSUPPORTED_PLAYWRIGHT_METHODS)
        + ", `$`, `$$`, and Selenium `By.*` locators. Use Playwright equivalents: `setValue` -> `fill`, "
        "`addValue` -> `pressSequentially`, `clearValue` -> `clear`, `getText` -> `innerText`, "
        "`getValue` -> `inputValue`, `isDisplayed` -> `isVisible`, `findElement`/`findElements` -> "
        "`locator`/`getByRole`, `sendKeys` -> `fill`/`press`, and `waitForDisplayed` -> "
        "`waitFor({ state: 'visible' })`.\n"
        "12. Page selector APIs such as `page.fill(selector, value)` and `page.click(selector)` require a string selector, "
        "never a Locator. When using a POM Locator, call `pom.usernameInput.fill(value)`, "
        "`pom.submitButton.click()`, or the corresponding Locator method directly.\n"
        "13. Use only locator evidence present in the supplied inspected DOM. Do not copy example selectors unless "
        "the observed DOM contains matching evidence. If a later workflow state has not been inspected, do not guess "
        "its selectors; preserve the case as blocked/manual-only rather than inventing a locator.\n"
        "14. Keep test data fields exactly typed from the generated test-data literal. Never assume every case has "
        "username/password fields, never pass a whole case-data object to a string parameter, and never turn "
        "descriptions such as 'Valid username' into fabricated credentials.\n"
        "15. The generated POM is the API contract: call only its actual public methods with their exact signatures. "
        "Do not replace a POM method call with a different positional argument mapping."
    )

    await _add_log(run_id, "generate_scripts", "Test Script Generator", f"Generating Page Object {pom_rel}...")
    pom_raw = await llm.generate_text(
        system_prompt=sys_prompt,
        user_prompt=(
            f"Create Playwright Page Object file `{pom_rel}` exporting class `{pom_class}`.\n"
            f"Target URL: {application_url or 'UNSPECIFIED (goto "/")'}\n"
            f"Observed DOM:\n{json.dumps(compact_obs, indent=2) if compact_obs else 'None; do not invent locators, mark UI cases manual-only.'}\n"
            f"Existing Page Object examples (read-only):\n{existing_pom_context}\n"
            f"Test cases to support:\n{json.dumps(compact_cases, indent=2)}\n\n"
            "Follow the existing Page Object structure, but choose each locator only from inspected DOM evidence. "
            "Do not use a generic selector template. Export the requested class, use typed readonly Locator "
            "properties initialized in `constructor(private readonly page: Page)`, and implement "
            "`async open(): Promise<void>` using the target URL. Every locator value must be traceable to the "
            "observed DOM; if evidence is missing, leave the affected case blocked instead of guessing."
        ),
    )
    pom_code = _extract_ts_code(pom_raw)
    pom_api_summary = _extract_pom_interface(pom_code)
    pom_locators = re.findall(
        r"^\s*readonly\s+([a-zA-Z_]\w*)\s*:\s*Locator\s*;",
        pom_code,
        re.MULTILINE,
    )
    pom_spec_api_summary = (
        f"{pom_api_summary}\n"
        "Use these exact property names and method signatures; do not invent, omit, or reorder arguments."
    )

    await _add_log(run_id, "generate_scripts", "Test Script Generator", f"Generating test data module {data_rel}...")
    data_raw = await llm.generate_text(
        system_prompt=sys_prompt,
        user_prompt=(
            f"Create TypeScript test data file `{data_rel}` exporting an exact object literal:\n"
            "`export const testData = { ... } as const;`\n"
            f"POM API that tests will call:\n{pom_api_summary}\n\n"
            f"Test cases:\n{json.dumps(compact_cases, indent=2)}\n\n"
            "Strict requirements:\n"
            "- Include one entry for every exact `tc_id` shown above; do not rename, omit, or invent IDs.\n"
            "- Map each case's `test_data` into separate, semantically named fields only when the source explicitly "
            "identifies each value. Preserve source text that gives only placeholders or abstract values.\n"
            "- Never add username/password or other fields merely because another case has them.\n"
            "- Never invent credentials or concrete values. Values may come from supplied test data or explicit "
            "observed application text and must remain traceable to that source.\n"
            "- Preserve exact field types with `as const`; do not widen the object to `Record<string, ...>`.\n"
            "- Keep it self-contained with no imports."
        ),
    )
    data_code = _extract_ts_code(data_raw)

    await _add_log(run_id, "generate_scripts", "Test Script Generator", f"Generating Playwright spec {spec_rel}...")
    spec_system_prompt = (
        sys_prompt
        + "\nFor the spec, use generated Page Object methods only when their exact signatures support the case. "
        "Otherwise use its listed Locator properties and the Playwright `page` fixture."
    )
    spec_raw = await llm.generate_text(
        system_prompt=spec_system_prompt,
        user_prompt=(
            f"Create Playwright test spec `{spec_rel}` covering these test cases:\n"
            f"{json.dumps(compact_cases, indent=2)}\n\n"
            f"POM API available to the spec:\n{pom_spec_api_summary}\n\n"
            f"Available test data in `{data_import}`:\n```typescript\n{data_code}\n```\n\n"
            "Strict requirements (like existing ui/login.spec.ts):\n"
            "- Line 1 MUST be exactly: `import { expect, test } from '@playwright/test';` (NEVER import `page`!)\n"
            f"- `import {{ {pom_class} }} from '{pom_import}';`\n"
            f"- `import {{ testData }} from '{data_import}';`\n"
            "- For each case, access `testData` with that case's exact `tc_id` and only fields actually present in its typed data object.\n"
            "- When interacting with a POM Locator, call the Locator directly (for example `await pom.usernameInput.fill(value)`); "
            "never pass it to `page.fill`, `page.click`, or other Page selector methods, which require selector strings.\n"
            "- Receive `page` from Playwright's test callback: `test('TC_... - ...', async ({ page }) => { ... });`\n"
            f"- Instantiate `const pom = new {pom_class}(page);` and call `await pom.open();`.\n"
            "- NEVER access `pom.page` (it is private). Use `page` directly for `expect(page).toHaveURL(...)` or `page.locator(...)`, or use `pom`'s public Locator properties.\n"
            "- Use Page Object methods when they represent the case action; pass the exact argument names, types, "
            "and order shown in its API. Otherwise use public Locator properties.\n"
            "- Never call `pom.page` or invent custom Page Object method calls."
        ),
    )
    spec_code = _extract_ts_code(spec_raw)
    pom_code, spec_code = _sanitize_ts_files(pom_code, spec_code)
    spec_code = _repair_page_locator_actions(spec_code, set(pom_locators))

    mapped_ids = [c["tc_id"] for c in compact_cases]
    files_payload = [
        {"relative_path": pom_rel, "file_role": "page_object", "mapped_tc_ids": [], "content": pom_code},
        {"relative_path": data_rel, "file_role": "test_data", "mapped_tc_ids": [], "content": data_code},
        {"relative_path": spec_rel, "file_role": "spec", "mapped_tc_ids": mapped_ids, "content": spec_code},
    ]
    manual_only: list[dict[str, Any]] = []

    # Repair known framework leakage before writing, then validate each generated file and the project.
    # Never leave uncompiled scripts on disk if validation fails permanently.
    write_res: dict[str, Any] = {}
    seen_validation_errors: set[str] = set()
    try:
        for attempt in range(3):
            files_payload[0]["content"], files_payload[2]["content"] = _sanitize_ts_files(
                files_payload[0]["content"],
                files_payload[2]["content"],
            )
            pom_locators = re.findall(
                r"^\s*readonly\s+([a-zA-Z_]\w*)\s*:\s*Locator\s*;",
                files_payload[0]["content"],
                re.MULTILINE,
            )
            files_payload[2]["content"] = _repair_page_locator_actions(
                files_payload[2]["content"],
                set(pom_locators),
            )
            repairs_applied: list[str] = []
            for file_item in files_payload:
                original_content = file_item["content"]
                file_item["content"] = _repair_wait_for_exist(original_content)
                file_item["content"] = _repair_wait_for_assertion_chains(file_item["content"])
                file_item["content"] = _repair_expect_text_content_chains(file_item["content"])
                if file_item["file_role"] == "page_object":
                    file_item["content"] = _repair_page_object_page_references(file_item["content"])
                if file_item["content"] != original_content and "waitForExist" not in file_item["content"]:
                    repairs_applied.append(file_item["relative_path"])
            if repairs_applied:
                await _add_log(
                    run_id,
                    "generate_scripts",
                    "Test Script Generator",
                    "Replaced unsupported waitForExist() calls with Playwright Locator.waitFor({ state: 'attached' }) in "
                    + ", ".join(repairs_applied)
                    + ".",
                )

            validation_issues = _generated_bundle_issues(
                files_payload,
                mapped_ids,
                extracted_context.get("application_observation"),
            )
            if validation_issues:
                tsc_err = "Generated bundle preflight validation failed:\n" + "\n".join(
                    f"{path}: {'; '.join(messages)}"
                    for path, messages in validation_issues.items()
                )
                write_res = {"typecheck_passed": False}
            else:
                mcp_files = [{"relative_path": f["relative_path"], "content": f["content"]} for f in files_payload]
                write_res = await call_mcp_tool(
                    "write_playwright_scripts",
                    {"run_code": run_code, "files": mcp_files},
                )
                if write_res.get("typecheck_passed"):
                    break
                tsc_err = (write_res.get("typecheck_stdout") or "") + "\n" + (write_res.get("typecheck_stderr") or "")

            await _add_log(
                run_id,
                "generate_scripts",
                "Test Script Generator",
                f"Script validation attempt {attempt + 1} failed; repairing the affected generated file:\n{tsc_err[:500]}",
                level="warning",
            )
            fingerprint = _validation_error_fingerprint(tsc_err)
            if fingerprint in seen_validation_errors:
                raise RuntimeError(
                    "Generated script repair repeated the same validation error; "
                    f"the unchanged failure will not be retried: {tsc_err[:800]}"
                )
            seen_validation_errors.add(fingerprint)
            if attempt == 2:
                raise RuntimeError(f"Generated Playwright TypeScript failed `tsc --noEmit`: {tsc_err[:800]}")

            pom_api_summary = _extract_pom_interface(files_payload[0]["content"])
            target_paths = set(validation_issues)
            if not target_paths:
                target_paths = {
                    item["relative_path"]
                    for item in files_payload
                    if item["relative_path"] in tsc_err
                }
            if not target_paths:
                raise RuntimeError(
                    "Could not map TypeScript validation errors to a generated file; scripts were not accepted."
                )
            for file_item in files_payload:
                if file_item["relative_path"] in target_paths:
                    previous_content = file_item["content"]
                    repair_system_prompt = (
                        spec_system_prompt if file_item["file_role"] == "spec" else sys_prompt
                    )
                    repaired_raw = await llm.generate_text(
                        system_prompt=repair_system_prompt,
                        user_prompt=(
                            f"Repair the root cause of every validation error in `{file_item['relative_path']}`. "
                            "Return ONLY the complete corrected file inside ```typescript. Do not repeat unchanged code.\n\n"
                            f"TypeScript errors:\n{tsc_err[:2200]}\n\n"
                            "Never use WebdriverIO or Selenium APIs. For existence waits use "
                            "`locator.waitFor({ state: 'attached' })`; for visibility waits use "
                            "`locator.waitFor({ state: 'visible' })` or `expect(locator).toBeVisible()`. "
                            "Playwright Page selector methods like `page.fill(selector, value)` and "
                            "`page.click(selector)` take selector strings, never Locator objects; use "
                            "`locator.fill(value)` or `locator.click()` for POM Locator properties. "
                            "Never chain a matcher onto `locator.waitFor()`; it returns `Promise<void>`. "
                            "Use `await expect(locator).toHaveText(value)`, not `expect(locator).textContent().toBe(value)`. "
                            "Within a Page Object use `this.page`, not an unbound `page`.\n\n"
                            f"POM API available to the spec:\n{pom_spec_api_summary}\n\n"
                            f"Page Object `{pom_class}` ({pom_rel}):\n```typescript\n{files_payload[0]['content']}\n```\n\n"
                            f"Test Data ({data_rel}):\n```typescript\n{files_payload[1]['content']}\n```\n\n"
                            f"Current `{file_item['relative_path']}`:\n```typescript\n{file_item['content']}\n```"
                        ),
                    )
                    repaired_content = _extract_ts_code(repaired_raw)
                    if file_item["file_role"] == "page_object":
                        repaired_content, spec_code = _sanitize_ts_files(repaired_content, files_payload[2]["content"])
                        files_payload[2]["content"] = spec_code
                    elif file_item["file_role"] == "spec":
                        pom_code, repaired_content = _sanitize_ts_files(files_payload[0]["content"], repaired_content)
                        files_payload[0]["content"] = pom_code
                    repaired_content = _repair_wait_for_exist(repaired_content)
                    repaired_content = _repair_wait_for_assertion_chains(repaired_content)
                    repaired_content = _repair_expect_text_content_chains(repaired_content)
                    if file_item["file_role"] == "page_object":
                        repaired_content = _repair_page_object_page_references(repaired_content)
                    elif file_item["file_role"] == "spec":
                        repaired_content = _repair_page_locator_actions(
                            repaired_content,
                            set(pom_locators),
                        )
                    if not _repair_made_progress(previous_content, repaired_content):
                        raise RuntimeError(
                            f"Generator made no progress repairing {file_item['relative_path']}; "
                            "the same invalid TypeScript will not be retried."
                        )
                    file_item["content"] = repaired_content
            pom_code = files_payload[0]["content"]
            pom_api_summary = _extract_pom_interface(pom_code)
            pom_locators = re.findall(
                r"^\s*readonly\s+([a-zA-Z_]\w*)\s*:\s*Locator\s*;",
                pom_code,
                re.MULTILINE,
            )
            pom_spec_api_summary = (
                f"{pom_api_summary}\n"
                "Use these exact property names and method signatures; do not invent, omit, or reorder arguments."
            )
    except Exception:
        await call_mcp_tool(
            "delete_playwright_scripts",
            {"relative_paths": [f["relative_path"] for f in files_payload]},
        )
        raise

    if not write_res.get("typecheck_passed"):
        await call_mcp_tool(
            "delete_playwright_scripts",
            {"relative_paths": [f["relative_path"] for f in files_payload]},
        )
        raise RuntimeError("Playwright TypeScript validation did not pass.")

    typecheck_ok = bool(write_res.get("typecheck_passed"))
    saved_records: list[dict[str, Any]] = []
    async with AsyncSessionLocal() as db:
        for item in files_payload:
            rel_full = f"test-scripts/{item['relative_path'].lstrip('/')}"
            rec = AutomationScript(
                run_id=run_id,
                file_path=rel_full,
                file_role=item["file_role"],
                mapped_tc_ids=item["mapped_tc_ids"],
                typecheck_passed=typecheck_ok,
                content=item["content"],
            )
            db.add(rec)
            saved_records.append(
                {
                    "file_path": rel_full,
                    "file_role": rec.file_role,
                    "mapped_tc_ids": rec.mapped_tc_ids,
                    "typecheck_passed": typecheck_ok,
                    "content": rec.content,
                }
            )
        await db.commit()

    return saved_records, manual_only
