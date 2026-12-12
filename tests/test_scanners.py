
from scanners import scan_file


def test_hardcoded_secret():
    code = 'API_KEY = "sk_test_123456789abcdef"'

    findings = scan_file("app.py", code)

    assert any(
        finding["rule_id"] == "SEC001"
        for finding in findings
    )


def test_eval_detection():
    code = "result = eval(user_input)"

    findings = scan_file("app.py", code)

    assert any(
        finding["rule_id"] == "SEC003"
        for finding in findings
    )


def test_safe_code():
    code = """
def add(a, b):
    return a + b
"""

    findings = scan_file("app.py", code)

    assert len(findings) == 0


def test_private_key_detection():
    code = "-----BEGIN RSA PRIVATE KEY-----"

    findings = scan_file("app.py", code)

    assert any(
        finding["rule_id"] == "SEC002"
        for finding in findings
    )
