
import re
from pathlib import Path


SECRET_PATTERNS = [
    (
        "SEC001",
        "Potential hardcoded API key or token",
        re.compile(
            r"""(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*["'][^"']{8,}["']"""
        ),
    ),
    (
        "SEC002",
        "Potential private key exposure",
        re.compile(
            r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
        ),
    ),
]

DANGEROUS_PATTERNS = [
    (
        "SEC003",
        "Use of eval() can execute untrusted code",
        re.compile(r"\beval\s*\("),
    ),
    (
        "SEC004",
        "Use of exec() can execute untrusted code",
        re.compile(r"\bexec\s*\("),
    ),
    (
        "SEC005",
        "Potentially unsafe subprocess shell execution",
        re.compile(
            r"subprocess\.(?:run|Popen|call)\s*\([^)]*shell\s*=\s*True",
            re.DOTALL,
        ),
    ),
    (
        "SEC006",
        "Potential SQL query string interpolation",
        re.compile(
            r"""(?i)(?:execute|executemany)\s*\(\s*f["']"""
        ),
    ),
]


def scan_file(file_path: str, content: str) -> list[dict]:
    findings = []
    lines = content.splitlines()

    for line_number, line in enumerate(lines, start=1):

        for rule_id, message, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append({
                    "rule_id": rule_id,
                    "file_path": file_path,
                    "line_number": line_number,
                    "severity": "CRITICAL",
                    "message": message,
                })

        for rule_id, message, pattern in DANGEROUS_PATTERNS:
            if pattern.search(line):
                findings.append({
                    "rule_id": rule_id,
                    "file_path": file_path,
                    "line_number": line_number,
                    "severity": "WARNING",
                    "message": message,
                })

    return findings


def scan_directory(directory: str) -> list[dict]:
    findings = []

    root = Path(directory)

    for file_path in root.rglob("*.py"):
        if ".venv" in file_path.parts or "__pycache__" in file_path.parts:
            continue

        content = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        findings.extend(
            scan_file(str(file_path), content)
        )

    return findings

