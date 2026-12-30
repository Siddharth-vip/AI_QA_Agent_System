from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any


def parse_playwright_results(results_json: dict[str, Any] | None) -> dict[str, Any]:
    """Deterministically parse Playwright JSON report into exact counts and per-test outcomes."""
    if not results_json:
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "flaky": 0,
            "pass_rate": 0.0,
            "duration_seconds": None,
            "test_outcomes": [],
        }

    outcomes: list[dict[str, Any]] = []

    def walk_suite(suite: dict[str, Any], file_hint: str = "") -> None:
        current_file = suite.get("file") or file_hint
        for spec in suite.get("specs", []):
            spec_title = spec.get("title", "")
            spec_file = spec.get("file") or current_file
            spec_line = spec.get("line")
            tc_match = re.search(r"\b(TC_[A-Z0-9_]+)\b", spec_title)
            tc_id = tc_match.group(1) if tc_match else None

            for test_entry in spec.get("tests", []):
                results = test_entry.get("results", [])
                outcome_status = test_entry.get("status", "")
                final_result = results[-1] if results else {}
                raw_status = final_result.get("status") or outcome_status or "unknown"

                if outcome_status == "flaky":
                    normalized = "flaky"
                elif outcome_status == "skipped" or raw_status == "skipped":
                    normalized = "skipped"
                elif raw_status == "passed" or outcome_status == "expected":
                    normalized = "passed"
                else:
                    normalized = "failed"

                error_messages: list[str] = []
                for res in results:
                    err = res.get("error") or {}
                    if err.get("message"):
                        error_messages.append(err["message"])
                    for multi_err in res.get("errors", []):
                        if isinstance(multi_err, dict) and multi_err.get("message"):
                            error_messages.append(multi_err["message"])

                attachments = []
                for res in results:
                    for att in res.get("attachments", []):
                        if att.get("path"):
                            attachments.append(
                                {
                                    "name": att.get("name", "attachment"),
                                    "contentType": att.get("contentType", ""),
                                    "path": att.get("path", ""),
                                }
                            )

                total_duration_ms = sum(int(r.get("duration", 0) or 0) for r in results)
                outcomes.append(
                    {
                        "tc_id": tc_id,
                        "title": spec_title,
                        "project_name": test_entry.get("projectName", "chromium"),
                        "status": normalized,
                        "raw_status": raw_status,
                        "retries": max(0, len(results) - 1),
                        "duration_ms": total_duration_ms,
                        "file": spec_file,
                        "line": spec_line,
                        "error_message": "\n".join(dict.fromkeys(error_messages)) if error_messages else None,
                        "attachments": attachments,
                    }
                )

        for child in suite.get("suites", []):
            walk_suite(child, current_file)

    for top_suite in results_json.get("suites", []):
        walk_suite(top_suite)

    total = len(outcomes)
    passed = sum(1 for item in outcomes if item["status"] == "passed")
    flaky = sum(1 for item in outcomes if item["status"] == "flaky")
    skipped = sum(1 for item in outcomes if item["status"] == "skipped")
    failed = sum(1 for item in outcomes if item["status"] == "failed")
    pass_rate = round(((passed + flaky) / total) * 100, 2) if total > 0 else 0.0

    stats = results_json.get("stats", {})
    duration_ms = stats.get("duration")
    if duration_ms is None:
        duration_ms = sum(item["duration_ms"] for item in outcomes)
    duration_seconds = round(float(duration_ms) / 1000.0, 2) if duration_ms is not None else None

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "flaky": flaky,
        "pass_rate": pass_rate,
        "duration_seconds": duration_seconds,
        "test_outcomes": outcomes,
    }


def _execution_failures(metrics: dict[str, Any]) -> list[dict[str, str]]:
    inspected_input_names = sorted(
        {
            str(field.get("name"))
            for field in metrics.get("observed_inputs", [])
            if field.get("name")
        }
    )
    failures: list[dict[str, str]] = []
    for outcome in metrics.get("test_outcomes", []):
        if outcome.get("status") != "failed":
            continue
        issue = re.sub(
            r"\s+",
            " ",
            re.sub(
                r"\x1b\[[0-?]*[ -/]*[@-~]",
                "",
                str(outcome.get("error_message") or "Playwright marked the test as failed."),
            ),
        )
        selector_match = re.search(r"""input\[name=['"]([^'"]+)['"]\]""", issue)
        classification = "Execution failure"
        root_cause = "Not determined from the recorded execution evidence."
        recommended_action = "Review the linked test failure context and trace."
        if selector_match and inspected_input_names and selector_match.group(1) not in inspected_input_names:
            classification = "Locator issue"
            root_cause = (
                f"Generated selector input[name='{selector_match.group(1)}'] does not match inspected "
                f"input names: {', '.join(inspected_input_names)}."
            )
            recommended_action = "Generate locators from the inspected DOM and navigate to the page containing each field."
        failures.append(
            {
                "tc_id": str(outcome.get("tc_id") or outcome.get("title") or "UNMAPPED"),
                "title": str(outcome.get("title") or ""),
                "classification": classification,
                "observed_issue": issue[:400],
                "root_cause": root_cause,
                "confidence": "High" if classification == "Locator issue" else "Not assessed",
                "recommended_action": recommended_action,
            }
        )
    return failures


def _validated_coverage_gaps(metrics: dict[str, Any], analysis_data: dict[str, Any]) -> list[str]:
    executed_ids = {
        str(outcome.get("tc_id"))
        for outcome in metrics.get("test_outcomes", [])
        if outcome.get("tc_id")
    }
    return [
        str(gap)
        for gap in analysis_data.get("coverage_gaps", [])
        if str(gap).strip() not in executed_ids
    ]


def render_test_cases_markdown(
    title: str,
    testing_mode: str,
    extracted_context: dict[str, Any],
    cases: list[dict[str, Any]],
) -> str:
    positive_count = sum(1 for c in cases if "positive" in str(c.get("test_type", "")).lower())
    negative_count = sum(1 for c in cases if "negative" in str(c.get("test_type", "")).lower())
    boundary_count = sum(1 for c in cases if "boundary" in str(c.get("test_type", "")).lower())
    modules = extracted_context.get("modules") or sorted({str(c.get("module", "General")) for c in cases})
    gaps = extracted_context.get("gaps") or []

    lines = [
        f"# {title} — Manual Test Cases",
        "",
        "## Requirement & Input Summary",
        "",
        f"- **Testing Mode**: {testing_mode}",
        f"- **Summary**: {extracted_context.get('summary', 'Generated from supplied inputs.')}",
        "",
        "## Modules Identified",
        "",
        *[f"- {mod}" for mod in modules],
        "",
        "## Test Cases",
        "",
        "| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]

    def esc(val: Any) -> str:
        return str(val or "").replace("|", "\\|").replace("\n", "<br>").strip()

    for tc in cases:
        lines.append(
            "| "
            + " | ".join(
                [
                    esc(tc.get("tc_id")),
                    esc(tc.get("module")),
                    esc(tc.get("scenario")),
                    esc(tc.get("description")),
                    esc(tc.get("preconditions")),
                    esc(tc.get("steps")),
                    esc(tc.get("test_data")),
                    esc(tc.get("expected_result")),
                    esc(tc.get("priority")),
                    esc(tc.get("test_type")),
                    esc(tc.get("source")),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Test Coverage Totals",
            "",
            f"- Total test cases: **{len(cases)}**",
            f"- Positive test cases: **{positive_count}**",
            f"- Negative test cases: **{negative_count}**",
            f"- Boundary test cases: **{boundary_count}**",
            "",
            "## Missing or Ambiguous Requirements",
            "",
        ]
    )
    if gaps:
        lines.extend(["| Gap ID | Description | Impact |", "|---|---|---|"])
        for idx, gap in enumerate(gaps, start=1):
            if isinstance(gap, dict):
                lines.append(
                    f"| GAP_{idx:03d} | {esc(gap.get('issue') or gap.get('description') or gap)} | {esc(gap.get('impact', 'Requires clarification'))} |"
                )
            else:
                lines.append(f"| GAP_{idx:03d} | {esc(gap)} | Requires clarification |")
    else:
        lines.append("- None explicitly flagged from the provided inputs.")

    return "\n".join(lines) + "\n"


def render_analysis_markdown(
    run_code: str,
    qa_execution_id: str,
    application_url: str | None,
    requirements_filename: str | None,
    metrics: dict[str, Any],
    analysis_data: dict[str, Any],
    evidence_files: list[str],
) -> str:
    total = metrics["total"]
    passed = metrics["passed"]
    failed = metrics["failed"]
    skipped = metrics["skipped"]
    flaky = metrics["flaky"]
    pass_pct = f"{metrics['pass_rate']:.2f}%"
    fail_pct = f"{(failed / total * 100):.2f}%" if total else "0.00%"
    skip_pct = f"{(skipped / total * 100):.2f}%" if total else "0.00%"

    lines = [
        f"# Test Execution Analysis Report — {qa_execution_id}",
        "",
        "## 1. Executive Summary",
        "",
        f"- **Workflow Run**: `{run_code}`",
        f"- **Execution ID**: `{qa_execution_id}`",
        f"- **Application URL**: {application_url or 'N/A'}",
        f"- **Requirements Document**: {requirements_filename or 'None'}",
        f"- **Outcome**: {passed}/{total} passed ({pass_pct}), {failed} failed, {skipped} skipped, {flaky} flaky.",
        "",
        f"{analysis_data.get('executive_summary', '')}",
        "",
        "## 2. Analysis Scope and Sources",
        "",
        *[f"- `{path}`" for path in evidence_files],
        "",
        "## 3. Test Execution Summary & 4. Execution Statistics",
        "",
        "| Metric | Value | Percentage |",
        "|---|---:|---:|",
        f"| Total Tests | {total} | 100.00% |",
        f"| Passed | {passed} | {pass_pct} |",
        f"| Failed | {failed} | {fail_pct} |",
        f"| Skipped | {skipped} | {skip_pct} |",
        f"| Flaky | {flaky} | {(flaky / total * 100):.2f}% |" if total else "| Flaky | 0 | 0.00% |",
        f"| Duration (seconds) | {metrics.get('duration_seconds') or 0} | - |",
        "",
        "## 5. Test Case Execution Results",
        "",
        "| Test Case ID | Test Name | Status | Duration (ms) | Error / Remarks |",
        "|---|---|---|---:|---|",
    ]
    for item in metrics["test_outcomes"]:
        err = re.sub(
            r"\x1b\[[0-?]*[ -/]*[@-~]",
            "",
            str(item.get("error_message") or "OK"),
        ).replace("|", "\\|").replace("\n", " ")[:180]
        lines.append(
            f"| {item.get('tc_id') or 'UNMAPPED'} | {str(item.get('title', '')).replace('|', '\\|')} | {item.get('status')} | {item.get('duration_ms', 0)} | {err} |"
        )

    lines.extend(["", "## 6. Failure Analysis & 7. Root Cause Analysis", ""])
    failures = _execution_failures(metrics)
    if failures:
        lines.extend(
            [
                "| Test Case ID | Classification | Observed Issue | Probable Root Cause | Confidence | Recommended Action |",
                "|---|---|---|---|---|---|",
            ]
        )
        for f in failures:
            issue = f["observed_issue"].replace("|", "\\|")
            lines.append(
                f"| {f['tc_id']} | {f['classification']} | {issue} "
                f"| {f['root_cause']} | {f['confidence']} | {f['recommended_action']} |"
            )
    else:
        lines.append("No test failures were recorded in this execution.")

    lines.extend(["", "## 8. Test Coverage Analysis", ""])
    executed_ids = sorted(
        {str(outcome["tc_id"]) for outcome in metrics["test_outcomes"] if outcome.get("tc_id")}
    )
    lines.extend(["Executed test cases: " + (", ".join(executed_ids) if executed_ids else "No mapped test cases.")])
    for gap in _validated_coverage_gaps(metrics, analysis_data) or ["No additional coverage gaps recorded."]:
        lines.append(f"- {gap}")

    lines.extend(["", "## 9. Automation Quality Analysis", ""])
    lines.append(str(analysis_data.get("automation_quality_notes", "Evaluated against Page Object Model, locator stability, and data separation standards.")))

    lines.extend(["", "## 10. Recommendations", ""])
    for rec in analysis_data.get("recommendations") or []:
        lines.append(f"- {rec}")

    lines.extend(["", "## 11. Final QA Assessment", "", str(analysis_data.get("final_assessment", ""))])
    return "\n".join(lines) + "\n"


def build_consolidated_outputs(
    run_code: str,
    qa_execution_id: str,
    testing_mode: str,
    application_url: str | None,
    requirements_filename: str | None,
    workflow_status: str,
    test_cases: list[dict[str, Any]],
    test_case_files: list[str],
    scripts: list[dict[str, Any]],
    manual_only_cases: list[dict[str, Any]],
    metrics: dict[str, Any],
    results_file: str | None,
    html_report: str | None,
    evidence_files: list[str],
    analysis_report_path: str | None,
    analysis_data: dict[str, Any],
    evaluation: dict[str, Any],
    output_files: list[str],
) -> tuple[dict[str, Any], str]:
    now_iso = datetime.now(timezone.utc).isoformat()
    modules_covered = sorted({str(tc.get("module", "General")) for tc in test_cases})
    execution_failures = _execution_failures(metrics)
    coverage_gaps = _validated_coverage_gaps(metrics, analysis_data)
    executed_test_case_ids = sorted(
        {str(outcome["tc_id"]) for outcome in metrics["test_outcomes"] if outcome.get("tc_id")}
    )
    consolidated_json: dict[str, Any] = {
        "execution_id": qa_execution_id,
        "workflow_run_code": run_code,
        "execution_date": now_iso,
        "project": "AI_QA_Agent_System",
        "input_details": {
            "requirements_file": requirements_filename,
            "application_url": application_url,
            "testing_mode": testing_mode,
        },
        "workflow_status": workflow_status,
        "stages": {
            "test_case_generation": {
                "status": "completed" if test_cases else "failed",
                "total_test_cases": len(test_cases),
                "output_files": test_case_files,
                "modules_covered": modules_covered,
            },
            "automation_generation": {
                "status": "completed" if scripts else "failed",
                "scripts_generated": [s["file_path"] for s in scripts if s.get("file_role") != "manual_only"],
                "manual_only_cases": manual_only_cases,
            },
            "test_execution": {
                "status": "completed" if results_file else "failed",
                "total": metrics["total"],
                "passed": metrics["passed"],
                "failed": metrics["failed"],
                "skipped": metrics["skipped"],
                "flaky": metrics["flaky"],
                "pass_rate": metrics["pass_rate"],
                "duration_seconds": metrics["duration_seconds"],
                "results_file": results_file,
                "html_report": html_report,
                "evidence_files": evidence_files,
            },
            "test_analysis": {
                "status": "completed" if analysis_report_path else "failed",
                "analysis_report": analysis_report_path,
                "confirmed_defects": analysis_data.get("confirmed_defects", []),
                "suspected_defects": analysis_data.get("suspected_defects", []),
                "automation_issues": analysis_data.get("automation_issues", []),
                "coverage_gaps": coverage_gaps,
                "recommendations": analysis_data.get("recommendations", []),
                "execution_failures": execution_failures,
            },
        },
        "workflow_evaluation": {
            "test_case_quality": evaluation.get("test_case_quality", {}),
            "automation_quality": evaluation.get("automation_quality", {}),
            "execution_quality": {
                **evaluation.get("execution_quality", {}),
                "status": "completed" if results_file else "failed",
                "notes": (
                    f"Playwright recorded {metrics['passed']}/{metrics['total']} passed, "
                    f"{metrics['failed']} failed, {metrics['skipped']} skipped, and {metrics['flaky']} flaky."
                ),
            },
            "analysis_quality": evaluation.get("analysis_quality", {}),
            "workflow_quality": evaluation.get("workflow_quality", {}),
            "overall_assessment": evaluation.get("overall_assessment", analysis_data.get("final_assessment", "")),
        },
        "summary": {
            "overall_status": "passed" if metrics["total"] > 0 and metrics["failed"] == 0 else "attention_required",
            "key_findings": [
                f"{metrics['passed']} of {metrics['total']} tests passed ({metrics['pass_rate']}%)",
                f"{metrics['failed']} failed, {metrics['skipped']} skipped, {metrics['flaky']} flaky",
                f"{len(test_cases)} test cases generated across {len(modules_covered)} module(s)",
            ],
        },
        "output_files": output_files,
    }

    md_lines = [
        "# QA Consolidated Report",
        "",
        "## 1. Project Information",
        "",
        f"- **Project**: AI_QA_Agent_System",
        f"- **Workflow Run**: `{run_code}`",
        f"- **Execution ID**: `{qa_execution_id}`",
        f"- **Execution Date**: {now_iso}",
        "",
        "## 2. Input Details",
        "",
        f"- **Testing Mode**: {testing_mode}",
        f"- **Application URL**: {application_url or 'None'}",
        f"- **Requirements File**: {requirements_filename or 'None'}",
        "",
        "## 3. Workflow Overview",
        "",
        "Analyse Inputs -> Generate Test Cases -> Generate Playwright Scripts -> Execute via Existing Wrapper -> Analyse Actual Results -> Consolidate QA Report",
        "",
        "## 4. Test Case Generation Summary",
        "",
        f"- Total generated test cases: **{len(test_cases)}**",
        f"- Modules covered: {', '.join(modules_covered) if modules_covered else 'None'}",
        f"- Output files: {', '.join(f'`{f}`' for f in test_case_files)}",
        "",
        "## 5. Automation Generation Summary",
        "",
        f"- Scripts generated: {len([s for s in scripts if s.get('file_role') != 'manual_only'])}",
        f"- Manual-only / blocked cases: {len(manual_only_cases)}",
        *[f"- `{s['file_path']}` ({s['file_role']})" for s in scripts],
        "",
        "## 6. Test Execution Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total | {metrics['total']} |",
        f"| Passed | {metrics['passed']} |",
        f"| Failed | {metrics['failed']} |",
        f"| Skipped | {metrics['skipped']} |",
        f"| Flaky | {metrics['flaky']} |",
        f"| Pass Rate | {metrics['pass_rate']}% |",
        f"| Duration (s) | {metrics['duration_seconds'] or 0} |",
        "",
        "## 7. Failure Analysis",
        "",
    ]
    failures = _execution_failures(metrics)
    if failures:
        for f in failures:
            md_lines.append(
                f"- **{f['tc_id']} — {f['title']}** ({f['classification']}): "
                f"{f['observed_issue']} Root cause: {f['root_cause']}"
            )
    else:
        md_lines.append("- No failed tests observed in this run.")

    md_lines.extend(
        [
            "",
            "## 8. Test Coverage",
            "",
            "- Executed test cases: " + (", ".join(executed_test_case_ids) if executed_test_case_ids else "No mapped test cases."),
            *[f"- {g}" for g in (coverage_gaps or ["No additional coverage gaps recorded."])],
            "",
            "## 9. Automation Quality Assessment",
            "",
            str(analysis_data.get("automation_quality_notes", "")),
            "",
            "## 10. Test Analysis Summary",
            "",
            f"Detailed analysis saved at `{analysis_report_path}`.",
            "",
            "## 11. End-to-End Workflow Evaluation",
            "",
            "```json",
            json.dumps(consolidated_json["workflow_evaluation"], indent=2),
            "```",
            "",
            "## 12. Major Findings",
            "",
            *[f"- {k}" for k in consolidated_json["summary"]["key_findings"]],
            "",
            "## 13. Risks and Limitations",
            "",
            *[f"- {g}" for g in (coverage_gaps or ["None reported."])],
            "",
            "## 14. Recommendations",
            "",
            *[f"- {r}" for r in (analysis_data.get("recommendations") or ["None reported."])],
            "",
            "## 15. Generated File References",
            "",
            *[f"- `{f}`" for f in output_files],
            "",
            "## 16. Final QA Assessment",
            "",
            str(consolidated_json["workflow_evaluation"].get("overall_assessment", "")),
        ]
    )

    return consolidated_json, "\n".join(md_lines) + "\n"
