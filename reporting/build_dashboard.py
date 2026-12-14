from pathlib import Path
import json
import re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPORT = ROOT / "Reports" / "HTML" / "pytest_report.html"
OUTPUT_REPORT = ROOT / "Reports" / "HTML" / "professional_dashboard.html"
DATA_FILE = ROOT / "Reports" / "HTML" / "dashboard_data.json"


def duration_seconds(value):
    try:
        parts = [int(x) for x in str(value).split(":")]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        if len(parts) == 2:
            return parts[0] * 60 + parts[1]
    except (TypeError, ValueError):
        pass
    return 0


def normalize_report(blob):
    normalized = []
    tests = blob.get("tests", {}) or {}
    for nodeid, phases in tests.items():
        for phase_result in phases or []:
            test_id = phase_result.get("testId") or nodeid
            # pytest-html can emit one result row per phase (e.g. setup error).
            result = str(phase_result.get("result", "Unknown"))
            module = test_id.split("::", 1)[0].replace("\\", "/")
            short_name = test_id.split("::")[-1]
            normalized.append({
                "module": module or "Unknown module",
                "test": test_id,
                "name": short_name,
                "status": result,
                "duration": phase_result.get("duration", "00:00:00"),
                "seconds": duration_seconds(phase_result.get("duration")),
                "log": phase_result.get("log", "") or "",
                "extras": phase_result.get("extras", []) or [],
            })
    return normalized


def main():
    if not SOURCE_REPORT.exists():
        raise FileNotFoundError(
            f"Cannot find {SOURCE_REPORT}. Run pytest first or update SOURCE_REPORT."
        )

    soup = BeautifulSoup(SOURCE_REPORT.read_text(encoding="utf-8"), "html.parser")
    container = soup.select_one("#data-container")
    if not container or not container.get("data-jsonblob"):
        raise RuntimeError("pytest-html JSON data was not found in #data-container.")

    blob = json.loads(container["data-jsonblob"])
    rows = normalize_report(blob)
    environment = blob.get("environment", {})
    data = {
        "project": environment.get("Project", "Selenium Automation"),
        "tester": environment.get("Tester", "Not specified"),
        "environment": environment,
        "rows": rows,
        "resultRowCount": len(rows),
        "collectedTests": len(blob.get("tests", {}) or {}),
        "sourceReport": SOURCE_REPORT.name,
    }

    OUTPUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    template = (ROOT / "reporting" / "dashboard_template.html").read_text(encoding="utf-8")
    # Keep JSON in a script element, not in an HTML attribute.
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__REPORT_DATA__", safe_json)
    OUTPUT_REPORT.write_text(html, encoding="utf-8")
    print(f"Professional dashboard created: {OUTPUT_REPORT}")
    print(f"Result rows: {len(rows)} | Collected test groups: {data['collectedTests']}")


if __name__ == "__main__":
    main()
