"""Safe, read-only diagnostics for the NeoOS Linux container.

This module deliberately does not execute shell commands or access the Docker socket.
"""
import platform
import shutil


def collect_diagnostics(root_path="/"):
    """Return runtime and filesystem facts without changing system state."""
    try:
        usage = shutil.disk_usage(root_path)
        total = int(usage.total)
        used = int(usage.used)
        free = int(usage.free)
        disk = {
            "path": root_path,
            "available": True,
            "total_bytes": total,
            "used_bytes": used,
            "free_bytes": free,
            "used_percent": round((used / total) * 100, 1) if total > 0 else 0.0,
        }
    except OSError as exc:
        disk = {
            "path": root_path,
            "available": False,
            "error": type(exc).__name__,
        }

    return {
        "ok": True,
        "service": "neoos-linux",
        "runtime": {
            "platform": platform.system(),
            "python": platform.python_version(),
        },
        "disk": disk,
        "capabilities": {
            # This reports CLI presence only; it does not imply a daemon is running.
            "docker_cli_available": shutil.which("docker") is not None,
        },
    }
