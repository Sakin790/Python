
import re
import subprocess
from typing import Any

ALLOWED_SERVICES: set[str] = {
    "nginx",
    "postgresql",
    "docker",
    "incus",
    "ssh",
}

MAX_OUTPUT_CHARS = 3000
DEFAULT_TIMEOUT_SEC = 5

_SECRET_PATTERNS = [
    re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|authorization)\s*[:=]\s*\S+"),
    re.compile(r"(?i)bearer\s+[a-z0-9._\-]+"),
]


def is_service_allowed(service_name: str) -> bool:
    return service_name.strip().lower() in ALLOWED_SERVICES


def redact_secrets(text: str) -> str:
    cleaned = text
    for pattern in _SECRET_PATTERNS:
        cleaned = pattern.sub(r"\1=[REDACTED]", cleaned)
    return cleaned


def cap_output(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return f"...[truncated {len(text) - limit} chars]...\n" + text[-limit:]


def run_readonly_cmd(args: list[str], timeout: int = DEFAULT_TIMEOUT_SEC) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            args,
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        stdout = cap_output(redact_secrets(proc.stdout.strip()))
        stderr = cap_output(redact_secrets(proc.stderr.strip()))
        return {
            "status": "ok" if proc.returncode == 0 else "error",
            "returncode": proc.returncode,
            "stdout": stdout,
            "stderr": stderr,
        }
    except FileNotFoundError:
        return {"status": "error", "reason": f"Command not found: {args[0]}"}
    except subprocess.TimeoutExpired:
        return {"status": "error", "reason": f"Command timed out after {timeout}s"}
