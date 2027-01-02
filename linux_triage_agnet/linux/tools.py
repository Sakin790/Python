
from typing import Any

from .guardrails import (
    ALLOWED_SERVICES,
    is_service_allowed,
    run_readonly_cmd,
)


def list_allowed_services() -> dict[str, Any]:
    """Return the list of Linux services allowed for read-only triage."""
    return {
        "status": "ok",
        "allowed_services": sorted(ALLOWED_SERVICES),
    }


def check_service_status(service_name: str) -> dict[str, Any]:
    """Check whether an allowlisted systemd service is active and fetch recent status."""
    name = service_name.strip().lower()
    if not is_service_allowed(name):
        return {
            "status": "error",
            "reason": f"Service '{service_name}' is not in the allowlist.",
            "allowed_services": sorted(ALLOWED_SERVICES),
        }

    active = run_readonly_cmd(["systemctl", "is-active", name])
    status = run_readonly_cmd(["systemctl", "status", name, "--no-pager", "-n", "10"])
    return {
        "status": "ok",
        "service": name,
        "active_state": active.get("stdout") or active.get("stderr"),
        "details": status.get("stdout") or status.get("stderr"),
    }


def read_recent_logs(service_name: str, lines: int = 40) -> dict[str, Any]:
    """Read recent journalctl logs for an allowlisted service (read-only)."""
    name = service_name.strip().lower()
    if not is_service_allowed(name):
        return {
            "status": "error",
            "reason": f"Service '{service_name}' is not in the allowlist.",
            "allowed_services": sorted(ALLOWED_SERVICES),
        }

    safe_lines = max(1, min(int(lines), 150))
    res = run_readonly_cmd(
        ["journalctl", "-u", name, "-n", str(safe_lines), "--no-pager"]
    )
    return {
        "status": res["status"],
        "service": name,
        "lines_requested": safe_lines,
        "logs": res.get("stdout") or res.get("stderr"),
    }


def check_system_resources() -> dict[str, Any]:
    """Check disk usage, memory usage, and uptime on the local Linux host."""
    disk = run_readonly_cmd(["df", "-h", "/"])
    mem = run_readonly_cmd(["free", "-h"])
    uptime = run_readonly_cmd(["uptime"])
    return {
        "status": "ok",
        "disk_root": disk.get("stdout") or disk.get("stderr"),
        "memory": mem.get("stdout") or mem.get("stderr"),
        "uptime": uptime.get("stdout") or uptime.get("stderr"),
    }
