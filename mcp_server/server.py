from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from docx import Document as DocxDocument
from mcp.server.mcpserver import MCPServer
from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = PROJECT_ROOT / ".github" / "agents"
REQUIREMENTS_DIR = PROJECT_ROOT / "requirements"
TEST_CASES_DIR = PROJECT_ROOT / "test-cases"
TEST_SCRIPTS_DIR = PROJECT_ROOT / "test-scripts"
TEST_RESULTS_DIR = PROJECT_ROOT / "test-results"
REPORTS_DIR = PROJECT_ROOT / "reports"
INSPECT_SCRIPT = Path(__file__).resolve().parent / "inspect-app.cjs"

PROTECTED_TEST_CASE_FILES = {
    "User_Login_Test_Cases.md",
    "User_Registration_Test_Cases.md",
    "Inventory_Test_Cases.md",
}
PROTECTED_SCRIPT_REL_PATHS = {
    "package.json",
    "package-lock.json",
    "playwright.config.ts",
    "tsconfig.json",
    "run-qa-execution.cjs",
    "verify-qa-execution.cjs",
    "README.md",
    "pages/LoginPage.ts",
    "test-data/loginUsers.ts",
    "ui/login.spec.ts",
}

mcp = MCPServer("ai-qa-agent-mcp")


def _safe_resolve_under(base_dir: Path, rel_path: str) -> Path:
    candidate = (base_dir / rel_path).resolve()
    base_resolved = base_dir.resolve()
    if candidate != base_resolved and base_resolved not in candidate.parents:
        raise ValueError(f"Path '{rel_path}' escapes base directory '{base_dir}'.")
    return candidate


def _rel_posix(path: Path) -> str:
    return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()


@mcp.tool()
def read_agent_definitions() -> dict[str, Any]:
    """Read the existing QA orchestrator and specialist agent markdown definitions verbatim."""
    expected = [
        "qa-orchestrator.agent.md",
        "test-case-generator.agent.md",
        "test-script-generator.agent.md",
        "test-analysis.agent.md",
    ]
    definitions: dict[str, str] = {}
    missing: list[str] = []
    for filename in expected:
        path = AGENTS_DIR / filename
        if path.exists():
            definitions[filename] = path.read_text(encoding="utf-8")
        else:
            missing.append(filename)
    return {
        "agents_dir": _rel_posix(AGENTS_DIR),
        "loaded_files": list(definitions.keys()),
        "missing_files": missing,
        "definitions": definitions,
    }


@mcp.tool()
def list_existing_qa_artifacts() -> dict[str, Any]:
    """List existing requirements, test cases, Playwright scripts, execution folders, and reports."""
    def _list_files(root: Path) -> list[str]:
        if not root.exists():
            return []
        items: list[str] = []
        for entry in sorted(root.rglob("*")):
            if any(part in {"node_modules", "playwright-report", "test-results", ".git"} for part in entry.parts):
                continue
            if entry.is_file() and entry.name != ".gitkeep":
                items.append(_rel_posix(entry))
        return items

    execution_folders: list[str] = []
    if TEST_RESULTS_DIR.exists():
        execution_folders = sorted(
            entry.name
            for entry in TEST_RESULTS_DIR.iterdir()
            if entry.is_dir() and entry.name.startswith("QA_EXEC_")
        )

    page_object_sources = []
    pages_dir = TEST_SCRIPTS_DIR / "pages"
    if pages_dir.exists():
        for page_path in sorted(pages_dir.glob("*.ts"))[:8]:
            page_object_sources.append(
                {
                    "relative_path": _rel_posix(page_path),
                    "content": page_path.read_text(encoding="utf-8")[:12000],
                }
            )

    return {
        "requirements": _list_files(REQUIREMENTS_DIR),
        "test_cases": _list_files(TEST_CASES_DIR),
        "test_scripts": _list_files(TEST_SCRIPTS_DIR),
        "page_object_sources": page_object_sources,
        "execution_archives": execution_folders,
        "reports": _list_files(REPORTS_DIR),
    }


@mcp.tool()
def extract_requirements_document(file_path: str) -> dict[str, Any]:
    """Extract text from a PDF, DOCX, TXT, or MD requirements document."""
    target = Path(file_path)
    if not target.is_absolute():
        target = _safe_resolve_under(PROJECT_ROOT, file_path)
    else:
        target = target.resolve()
        if PROJECT_ROOT.resolve() not in target.parents:
            raise ValueError("Requirements file must reside inside the project workspace.")

    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"Requirements file not found: {target}")

    ext = target.suffix.lower()
    extracted_text = ""
    metadata: dict[str, Any] = {"extension": ext, "size_bytes": target.stat().st_size}

    if ext in {".txt", ".md"}:
        extracted_text = target.read_text(encoding="utf-8", errors="replace")
    elif ext == ".pdf":
        reader = PdfReader(str(target))
        pages: list[str] = []
        for idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"--- Page {idx} ---\n{text.strip()}")
        metadata["page_count"] = len(reader.pages)
        extracted_text = "\n\n".join(pages)
    elif ext == ".docx":
        doc = DocxDocument(str(target))
        parts: list[str] = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                if any(cells):
                    parts.append(" | ".join(cells))
        metadata["paragraph_count"] = len(doc.paragraphs)
        metadata["table_count"] = len(doc.tables)
        extracted_text = "\n".join(parts)
    else:
        raise ValueError(f"Unsupported requirements file format '{ext}'. Supported: .pdf, .docx, .txt, .md")

    cleaned = extracted_text.strip()
    return {
        "file_path": _rel_posix(target),
        "file_name": target.name,
        "metadata": metadata,
        "character_count": len(cleaned),
        "text": cleaned,
    }


@mcp.tool()
def inspect_application_url(url: str, run_code: str = "") -> dict[str, Any]:
    """Inspect a live web application using headless Playwright Chromium and return observed DOM/UI metadata."""
    if not re.match(r"^https?://", url.strip(), re.IGNORECASE):
        raise ValueError("Application URL must start with http:// or https://")

    screenshot_arg = ""
    if run_code:
        safe_slug = re.sub(r"[^A-Za-z0-9_-]", "_", run_code)
        screenshot_file = REQUIREMENTS_DIR / "inspections" / f"{safe_slug}_landing.png"
        screenshot_arg = str(screenshot_file)

    cmd = ["node", str(INSPECT_SCRIPT), url.strip()]
    if screenshot_arg:
        cmd.append(screenshot_arg)

    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    stdout = proc.stdout.strip()
    if not stdout:
        return {
            "ok": False,
            "requested_url": url,
            "error": proc.stderr.strip() or f"Inspector exited with code {proc.returncode}",
        }
    try:
        return json.loads(stdout.splitlines()[-1])
    except json.JSONDecodeError:
        return {
            "ok": False,
            "requested_url": url,
            "error": f"Failed to parse inspector output: {stdout[:500]}",
        }


@mcp.tool()
def write_test_cases(
    run_code: str,
    module_slug: str,
    markdown_content: str,
    structured_cases: list[dict[str, Any]],
) -> dict[str, Any]:
    """Validate unique test case IDs and persist generated Markdown + JSON test cases without overwriting legacy files."""
    if not structured_cases:
        raise ValueError("structured_cases cannot be empty.")

    seen_ids: set[str] = set()
    for tc in structured_cases:
        tc_id = str(tc.get("tc_id", "")).strip()
        if not tc_id:
            raise ValueError("Every test case must include a non-empty tc_id.")
        if tc_id in seen_ids:
            raise ValueError(f"Duplicate test case ID detected: {tc_id}")
        seen_ids.add(tc_id)

    TEST_CASES_DIR.mkdir(parents=True, exist_ok=True)
    safe_module = re.sub(r"[^A-Za-z0-9_-]", "_", module_slug).strip("_") or "Generated"
    safe_run = re.sub(r"[^A-Za-z0-9_-]", "_", run_code).strip("_")

    md_filename = f"{safe_module}_{safe_run}_Test_Cases.md"
    json_filename = f"{safe_module}_{safe_run}_Test_Cases.json"
    if md_filename in PROTECTED_TEST_CASE_FILES:
        raise ValueError(f"Refusing to overwrite protected test case file: {md_filename}")

    md_path = TEST_CASES_DIR / md_filename
    json_path = TEST_CASES_DIR / json_filename

    md_path.write_text(markdown_content.rstrip() + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(structured_cases, indent=2) + "\n", encoding="utf-8")

    return {
        "total_test_cases": len(structured_cases),
        "unique_ids": len(seen_ids),
        "markdown_file": _rel_posix(md_path),
        "json_file": _rel_posix(json_path),
    }


@mcp.tool()
def write_playwright_scripts(
    run_code: str,
    files: list[dict[str, str]],
) -> dict[str, Any]:
    """Write generated Playwright TypeScript files into test-scripts/ safely and run `npx tsc --noEmit`."""
    if not files:
        raise ValueError("No files supplied to write_playwright_scripts.")

    written_files: list[str] = []
    for item in files:
        rel_path = item.get("relative_path", "").replace("\\", "/").lstrip("/")
        content = item.get("content", "")
        if not rel_path or not content:
            raise ValueError("Each script entry requires relative_path and non-empty content.")
        if rel_path in PROTECTED_SCRIPT_REL_PATHS:
            raise ValueError(f"Refusing to overwrite protected framework file: {rel_path}")
        if not any(rel_path.startswith(prefix) for prefix in ("pages/", "test-data/", "ui/", "api/")):
            raise ValueError(f"Generated scripts must live under pages/, test-data/, ui/, or api/: {rel_path}")

        target = _safe_resolve_under(TEST_SCRIPTS_DIR, rel_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.rstrip() + "\n", encoding="utf-8")
        written_files.append(_rel_posix(target))

    npx_cmd = "npx.cmd" if os.name == "nt" else "npx"
    tsc_proc = subprocess.run(
        [npx_cmd, "tsc", "--noEmit"],
        cwd=str(TEST_SCRIPTS_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )

    return {
        "run_code": run_code,
        "written_files": written_files,
        "typecheck_passed": tsc_proc.returncode == 0,
        "typecheck_exit_code": tsc_proc.returncode,
        "typecheck_stdout": tsc_proc.stdout.strip(),
        "typecheck_stderr": tsc_proc.stderr.strip(),
    }


@mcp.tool()
def delete_playwright_scripts(relative_paths: list[str]) -> dict[str, Any]:
    """Delete uncompiled temporary generated scripts on Stage 3 failure, never touching protected files."""
    deleted: list[str] = []
    for raw_rel in relative_paths:
        rel_path = raw_rel.replace("\\", "/").lstrip("/")
        if rel_path.startswith("test-scripts/"):
            rel_path = rel_path[len("test-scripts/") :]
        if not rel_path or rel_path in PROTECTED_SCRIPT_REL_PATHS:
            continue
        target = _safe_resolve_under(TEST_SCRIPTS_DIR, rel_path)
        if target.exists() and target.is_file():
            target.unlink()
            deleted.append(_rel_posix(target))
    return {"deleted_files": deleted}


@mcp.tool()
def execute_playwright_suite(
    spec_relative_path: str,
    target_url: str = "",
) -> dict[str, Any]:
    """Execute Playwright tests strictly through the existing `test-scripts/run-qa-execution.cjs` wrapper."""
    clean_spec = spec_relative_path.replace("\\", "/").lstrip("/")
    if not clean_spec:
        raise ValueError("spec_relative_path is required.")
    if clean_spec.startswith("test-scripts/"):
        clean_spec = clean_spec[len("test-scripts/"):]

    spec_file = _safe_resolve_under(TEST_SCRIPTS_DIR, clean_spec)
    if not spec_file.exists():
        raise FileNotFoundError(f"Playwright spec file not found: {spec_file}")

    existing_dirs = set()
    if TEST_RESULTS_DIR.exists():
        existing_dirs = {
            entry.name
            for entry in TEST_RESULTS_DIR.iterdir()
            if entry.is_dir() and entry.name.startswith("QA_EXEC_")
        }

    env = os.environ.copy()
    env.pop("QA_EXECUTION_ID", None)
    if target_url.strip():
        env["QA_TARGET_URL"] = target_url.strip()

    proc = subprocess.run(
        ["node", "run-qa-execution.cjs", clean_spec],
        cwd=str(TEST_SCRIPTS_DIR),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )

    current_dirs = set()
    if TEST_RESULTS_DIR.exists():
        current_dirs = {
            entry.name
            for entry in TEST_RESULTS_DIR.iterdir()
            if entry.is_dir() and entry.name.startswith("QA_EXEC_")
        }
    new_dirs = sorted(current_dirs - existing_dirs)
    qa_execution_id = new_dirs[-1] if new_dirs else None

    return {
        "qa_execution_id": qa_execution_id,
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "spec_relative_path": clean_spec,
        "target_url": target_url.strip() or None,
    }


@mcp.tool()
def read_execution_evidence(execution_id: str) -> dict[str, Any]:
    """Read verified execution.json, results.json, .last-run.json, HTML report path, and test-output artifacts."""
    if not re.match(r"^QA_EXEC_\d{8}_\d{3,}$", execution_id.strip()):
        raise ValueError(f"Invalid execution_id: {execution_id}")

    exec_root = _safe_resolve_under(TEST_RESULTS_DIR, execution_id.strip())
    if not exec_root.exists():
        raise FileNotFoundError(f"Execution directory not found: {exec_root}")

    execution_meta_path = exec_root / "execution.json"
    results_json_path = exec_root / "results.json"
    last_run_path = exec_root / "test-output" / ".last-run.json"
    html_report_path = exec_root / "playwright-report" / "index.html"

    execution_meta = (
        json.loads(execution_meta_path.read_text(encoding="utf-8"))
        if execution_meta_path.exists()
        else None
    )
    results_json = (
        json.loads(results_json_path.read_text(encoding="utf-8"))
        if results_json_path.exists()
        else None
    )
    last_run = (
        json.loads(last_run_path.read_text(encoding="utf-8"))
        if last_run_path.exists()
        else None
    )

    evidence_files: list[str] = []
    for candidate in (execution_meta_path, results_json_path, last_run_path, html_report_path):
        if candidate.exists():
            evidence_files.append(_rel_posix(candidate))

    test_output_dir = exec_root / "test-output"
    if test_output_dir.exists():
        for artifact in sorted(test_output_dir.rglob("*")):
            if artifact.is_file() and artifact.name != ".last-run.json":
                evidence_files.append(_rel_posix(artifact))

    return {
        "execution_id": execution_id.strip(),
        "execution_json": execution_meta,
        "results_json": results_json,
        "last_run_json": last_run,
        "results_file": _rel_posix(results_json_path) if results_json_path.exists() else None,
        "html_report": _rel_posix(html_report_path) if html_report_path.exists() else None,
        "evidence_files": evidence_files,
    }


@mcp.tool()
def write_qa_reports(
    execution_id: str,
    run_code: str,
    analysis_markdown: str,
    consolidated_json_str: str,
    consolidated_markdown: str,
    update_latest_consolidated: bool = True,
) -> dict[str, Any]:
    """Validate and save run-scoped and latest QA analysis and consolidated reports under reports/."""
    parsed_json = json.loads(consolidated_json_str)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_prefix = re.sub(r"[^A-Za-z0-9_-]", "_", execution_id or run_code).strip("_")

    analysis_path = REPORTS_DIR / f"{safe_prefix}_Test_Analysis_Report.md"
    run_consolidated_json_path = REPORTS_DIR / f"{safe_prefix}_QA_Consolidated_Results.json"
    run_consolidated_md_path = REPORTS_DIR / f"{safe_prefix}_QA_Consolidated_Report.md"

    analysis_path.write_text(analysis_markdown.rstrip() + "\n", encoding="utf-8")
    formatted_json = json.dumps(parsed_json, indent=2) + "\n"
    run_consolidated_json_path.write_text(formatted_json, encoding="utf-8")
    run_consolidated_md_path.write_text(consolidated_markdown.rstrip() + "\n", encoding="utf-8")

    output_paths = {
        "analysis_report": _rel_posix(analysis_path),
        "run_consolidated_json": _rel_posix(run_consolidated_json_path),
        "run_consolidated_md": _rel_posix(run_consolidated_md_path),
    }

    if update_latest_consolidated:
        latest_json_path = REPORTS_DIR / "QA_Consolidated_Results.json"
        latest_md_path = REPORTS_DIR / "QA_Consolidated_Report.md"
        latest_json_path.write_text(formatted_json, encoding="utf-8")
        latest_md_path.write_text(consolidated_markdown.rstrip() + "\n", encoding="utf-8")
        output_paths["latest_consolidated_json"] = _rel_posix(latest_json_path)
        output_paths["latest_consolidated_md"] = _rel_posix(latest_md_path)

    return output_paths


@mcp.resource("qa://agents/summary")
def agents_summary_resource() -> str:
    """Summary of available QA agent definitions in .github/agents/."""
    data = read_agent_definitions()
    return json.dumps(
        {"agents_dir": data["agents_dir"], "loaded_files": data["loaded_files"], "missing_files": data["missing_files"]},
        indent=2,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
