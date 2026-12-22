import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_junit_xml(xml_path: Path) -> dict:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    total = failures = errors = skipped = 0
    total_time = 0.0
    cases = []

    for suite in suites:
        total += int(suite.attrib.get("tests", 0))
        failures += int(suite.attrib.get("failures", 0))
        errors += int(suite.attrib.get("errors", 0))
        skipped += int(suite.attrib.get("skipped", 0))
        total_time += float(suite.attrib.get("time", 0.0))

        for tc in suite.findall("testcase"):
            name = tc.attrib.get("name", "unknown")
            dur = float(tc.attrib.get("time", 0.0))
            if tc.find("failure") is not None or tc.find("error") is not None:
                status = "❌ FAIL"
            elif tc.find("skipped") is not None:
                status = "⏭️ SKIP"
            else:
                status = "✅ PASS"
            cases.append((name, status, f"{dur:.2f}s"))

    passed = max(0, total - failures - errors - skipped)
    pass_rate = round((passed / total) * 100, 1) if total > 0 else 0.0
    return {
        "total": total,
        "passed": passed,
        "failed": failures + errors,
        "skipped": skipped,
        "pass_rate": pass_rate,
        "duration": f"{total_time:.2f}s",
        "cases": cases,
    }


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/generate_summary.py <browser_name> <junit_xml_path>")
        sys.exit(1)

    browser = sys.argv[1].upper()
    xml_path = Path(sys.argv[2])

    if not xml_path.exists():
        summary_md = f"### 🌐 {browser}\n\n> ⚠️ JUnit XML report not found: `{xml_path}`\n"
    else:
        stats = parse_junit_xml(xml_path)
        badge = "✅" if stats["failed"] == 0 else "❌"
        lines = [
            f"### {badge} Browser Matrix: `{browser}`",
            "",
            "| Total | Passed | Failed | Skipped | Pass Rate | Duration |",
            "| :---: | :---: | :---: | :---: | :---: | :---: |",
            f"| {stats['total']} | {stats['passed']} | {stats['failed']} | {stats['skipped']} | **{stats['pass_rate']}%** | {stats['duration']} |",
            "",
            "<details><summary>📋 테스트 케이스별 상세 결과 보기</summary>",
            "",
            "| Test Case | Status | Duration |",
            "| :--- | :---: | :---: |",
        ]
        for name, status, dur in stats["cases"]:
            lines.append(f"| `{name}` | {status} | {dur} |")
        lines.extend(["", "</details>", ""])
        summary_md = "\n".join(lines)

    summary_file = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(summary_md + "\n")
    else:
        print(summary_md)


if __name__ == "__main__":
    main()
