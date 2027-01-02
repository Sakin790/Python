import shutil
from google.adk.agents.llm_agent import Agent


def get_disk_usage(path: str = "/") -> dict:
    """Returns disk usage in gigabytes and percentage for a filesystem path.

    Args:
        path: Filesystem path to inspect, such as '/' or '/home'.
    """
    try:
        total, used, free = shutil.disk_usage(path)
    except OSError as exc:
        return {"error": f"Failed to inspect '{path}': {exc}"}

    gib = 1024**3
    used_pct = round((used / total) * 100, 1) if total else 0.0
    return {
        "path": path,
        "total_gib": round(total / gib, 1),
        "used_gib": round(used / gib, 1),
        "free_gib": round(free / gib, 1),
        "used_percent": used_pct,
    }


def get_memory_summary() -> dict:
    """Returns total, available, and used RAM in GiB from /proc/meminfo."""
    values: dict[str, int] = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                key, rest = line.split(":", 1)
                if key in {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"}:
                    kb = int(rest.strip().split()[0])
                    values[key] = kb
    except OSError as exc:
        return {"error": f"Failed to read /proc/meminfo: {exc}"}

    mib_to_gib = 1024 * 1024
    total_gib = values.get("MemTotal", 0) / mib_to_gib
    avail_gib = values.get("MemAvailable", 0) / mib_to_gib
    used_gib = max(total_gib - avail_gib, 0.0)
    swap_total = values.get("SwapTotal", 0) / mib_to_gib
    swap_free = values.get("SwapFree", 0) / mib_to_gib

    return {
        "ram_total_gib": round(total_gib, 1),
        "ram_used_gib": round(used_gib, 1),
        "ram_available_gib": round(avail_gib, 1),
        "swap_used_gib": round(max(swap_total - swap_free, 0.0), 1),
    }


root_agent = Agent(
    model="gemini-2.5-flash",
    name="sys_health_agent",
    description="Checks local disk and memory health using read-only tools.",
    instruction=(
        "You are a concise Linux health assistant. "
        "Use get_disk_usage for disk/storage questions and get_memory_summary for RAM/swap questions. "
        "If a question asks for both, call both tools before answering. "
        "Never invent numbers; if a tool returns an error, report it clearly."
    ),
    tools=[get_disk_usage, get_memory_summary],
)
