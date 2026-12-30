from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class EnvironmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    base_url: str = Field(..., min_length=4, max_length=500)
    description: str = ""
    is_default: bool = False


class EnvironmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    base_url: str
    description: str
    is_default: bool
    created_at: datetime


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    input_source: str
    application_url: str | None = None
    environment_id: str | None = None
    document_name: str | None = None
    document_size: int | None = None
    created_at: datetime


class WorkflowStageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    stage_number: int
    stage_key: str
    title: str
    agent_name: str
    status: str
    progress_pct: int
    summary_json: dict[str, Any] | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class WorkflowLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage_key: str
    agent_name: str
    level: str
    message: str
    created_at: datetime


class TestCaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tc_id: str
    module: str
    scenario: str
    description: str
    preconditions: str
    steps: str
    test_data: str
    expected_result: str
    priority: str
    test_type: str
    source: str
    artifact_path: str | None = None


class AutomationScriptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_path: str
    file_role: str
    mapped_tc_ids: list[str]
    typecheck_passed: bool | None = None
    content: str
    created_at: datetime


class ExecutionResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    qa_execution_id: str
    total: int
    passed: int
    failed: int
    skipped: int
    flaky: int
    pass_rate: float
    duration_seconds: float | None = None
    exit_code: int | None = None
    results_json_path: str | None = None
    html_report_path: str | None = None
    evidence_files: list[str]
    test_outcomes: list[dict[str, Any]]
    created_at: datetime


class QAReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    analysis_report_path: str | None = None
    consolidated_json_path: str | None = None
    consolidated_md_path: str | None = None
    analysis_markdown: str
    consolidated_markdown: str
    consolidated_json: dict[str, Any] | None = None
    created_at: datetime


class WorkflowRunSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    run_code: str
    project_id: str | None = None
    title: str
    testing_mode: str
    status: str
    current_stage: int
    application_url: str | None = None
    environment_id: str | None = None
    requirements_filename: str | None = None
    target_scope: str
    qa_execution_id: str | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime


class WorkflowRunDetailOut(WorkflowRunSummaryOut):
    extracted_context_json: dict[str, Any] | None = None
    stages: list[WorkflowStageOut] = []
    logs: list[WorkflowLogOut] = []
    test_cases: list[TestCaseOut] = []
    scripts: list[AutomationScriptOut] = []
    execution_result: ExecutionResultOut | None = None
    qa_report: QAReportOut | None = None


class WorkflowResumeRequest(BaseModel):
    application_url: str | None = None
    environment_id: str | None = None


class DashboardSummaryOut(BaseModel):
    total_projects: int
    total_runs: int
    total_test_cases: int
    total_executions: int
    overall_pass_rate: float
    recent_runs: list[WorkflowRunSummaryOut]
    trends: list[dict[str, Any]]
    distribution: list[dict[str, Any]]
