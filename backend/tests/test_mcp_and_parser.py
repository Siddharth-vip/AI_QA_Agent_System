import json
from pathlib import Path
import pytest

from app.services.mcp_bridge import call_mcp_tool, list_mcp_tools
from app.services.report_formatter import (
    build_consolidated_outputs,
    parse_playwright_results,
    render_analysis_markdown,
)


@pytest.mark.asyncio
async def test_mcp_server_lists_and_reads_agents():
    tools = await list_mcp_tools()
    names = {t["name"] for t in tools}
    assert {
        "read_agent_definitions",
        "list_existing_qa_artifacts",
        "extract_requirements_document",
        "inspect_application_url",
        "write_test_cases",
        "write_playwright_scripts",
        "execute_playwright_suite",
        "read_execution_evidence",
        "write_qa_reports",
    }.issubset(names)

    agents = await call_mcp_tool("read_agent_definitions")
    assert "qa-orchestrator.agent.md" in agents["loaded_files"]
    assert "test-case-generator.agent.md" in agents["loaded_files"]
    assert "test-script-generator.agent.md" in agents["loaded_files"]
    assert "test-analysis.agent.md" in agents["loaded_files"]


@pytest.mark.asyncio
async def test_mcp_preserves_existing_artifacts():
    artifacts = await call_mcp_tool("list_existing_qa_artifacts")
    assert "test-cases/User_Login_Test_Cases.md" in artifacts["test_cases"]
    assert "test-scripts/ui/login.spec.ts" in artifacts["test_scripts"]
    assert any(
        item["relative_path"] == "test-scripts/pages/LoginPage.ts"
        and "class LoginPage" in item["content"]
        for item in artifacts["page_object_sources"]
    )
    assert "QA_EXEC_20261228_001" in artifacts["execution_archives"]


def test_parse_existing_playwright_results():
    results_path = Path(__file__).resolve().parents[2] / "test-results" / "QA_EXEC_20261228_001" / "results.json"
    raw = json.loads(results_path.read_text(encoding="utf-8"))
    parsed = parse_playwright_results(raw)
    assert parsed["total"] == 24
    assert parsed["passed"] == 24
    assert parsed["failed"] == 0
    assert parsed["pass_rate"] == 100.0


def test_reports_take_failure_status_from_playwright_results():
    metrics = {
        "total": 1,
        "passed": 0,
        "failed": 1,
        "skipped": 0,
        "flaky": 0,
        "pass_rate": 0.0,
        "duration_seconds": 30.0,
        "observed_inputs": [
            {"name": "user-name"},
            {"name": "password"},
        ],
        "test_outcomes": [
            {
                "tc_id": "TC_LOGIN_001",
                "title": "TC_LOGIN_001 - Valid login",
                "status": "failed",
                "duration_ms": 30000,
                "error_message": "locator.fill timed out for locator('input[name=\"username\"]')",
            }
        ],
    }
    analysis_data = {"failure_analysis": [], "coverage_gaps": ["TC_LOGIN_001"]}

    analysis_report = render_analysis_markdown(
        run_code="WF_TEST",
        qa_execution_id="QA_EXEC_TEST",
        application_url="https://example.test",
        requirements_filename="requirements.pdf",
        metrics=metrics,
        analysis_data=analysis_data,
        evidence_files=[],
    )
    consolidated_json, consolidated_report = build_consolidated_outputs(
        run_code="WF_TEST",
        qa_execution_id="QA_EXEC_TEST",
        testing_mode="both",
        application_url="https://example.test",
        requirements_filename="requirements.pdf",
        workflow_status="completed",
        test_cases=[{"tc_id": "TC_LOGIN_001", "module": "Login"}],
        test_case_files=["test-cases/login.json"],
        scripts=[],
        manual_only_cases=[],
        metrics=metrics,
        results_file="test-results/QA_EXEC_TEST/results.json",
        html_report=None,
        evidence_files=[],
        analysis_report_path="reports/QA_EXEC_TEST_Analysis.md",
        analysis_data=analysis_data,
        evaluation={
            "workflow_quality": {"status": "completed"},
            "execution_quality": {},
            "key_findings": ["No failed tests were found."],
        },
        output_files=[],
    )

    assert "No test failures were recorded" not in analysis_report
    assert "No failed tests observed" not in consolidated_report
    assert 'input[name="username"]' in analysis_report
    assert "does not match inspected input names: password, user-name" in analysis_report
    assert 'input[name="username"]' in consolidated_report
    assert "TC_LOGIN_001" in consolidated_report
    assert consolidated_json["stages"]["test_analysis"]["coverage_gaps"] == []
