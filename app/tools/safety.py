"""
Command Safety Checker — blocks destructive system commands before execution.
"""
import re
from app.logger import get_logger

log = get_logger("safety")

# Patterns that could cause real harm — checked case-insensitively
_DANGEROUS_PATTERNS = [
    # File destruction
    (r"\brm\s+-rf\b", "recursive force-delete"),
    (r"\bdel\s+/[fs]\b", "force/recursive delete"),
    (r"\brmdir\s+/[sq]\b", "silent recursive directory removal"),
    (r"\bformat\s+[a-z]:", "disk format"),
    (r"\bdiskpart\b", "disk partition utility"),
    # Registry & system damage
    (r"\breg\s+delete\b", "registry key deletion"),
    (r"\bregedit\s*/s\b", "silent registry import"),
    (r"\brd\s+/s\b", "recursive directory delete"),
    # Dangerous shell commands
    (r"\bshutdown\s+/[fr]\s+/f\b", "forced reboot/shutdown"),
    (r"\bnetsh\s+firewall\b", "firewall modification"),
    (r"\bnetsh\s+advfirewall\b", "advanced firewall modification"),
    (r"\bipconfig\s+/release\b", "release network connection"),
    # Python / PowerShell destructive patterns
    (r"shutil\.rmtree", "recursive tree removal (Python)"),
    (r"os\.remove|os\.unlink", "file removal (Python)"),
    (r"remove-item\s+-recurse\s+-force", "PowerShell recursive force-delete"),
    (r"\binvoke-expression\b", "remote code execution (PowerShell)"),
    (r"\biex\b.*http", "remote code execution via IEX"),
    # Network exfiltration-ish
    (r"curl\s+.*\s+-o\s+.*\.(exe|bat|ps1|cmd)", "downloading executable"),
    (r"wget\s+.*\.(exe|bat|ps1|cmd)", "downloading executable"),
]

# Compiled once at module load
_COMPILED = [(re.compile(p, re.IGNORECASE), desc) for p, desc in _DANGEROUS_PATTERNS]

# Safe allowlist — certain commands look dangerous but are actually fine
_SAFE_OVERRIDES = [
    "screenshot",
    "volume",
    "play",
    "download song",
    "download music",
    "download video",
]


def is_safe_command(query: str) -> tuple[bool, str]:
    """
    Returns (is_safe: bool, reason: str).
    'reason' is empty if safe, or a description of the risk if unsafe.
    """
    q = query.strip()

    # Check safe overrides first
    q_lower = q.lower()
    for override in _SAFE_OVERRIDES:
        if override in q_lower:
            return True, ""

    # Check dangerous patterns
    for pattern, description in _COMPILED:
        if pattern.search(q):
            log.warning("BLOCKED dangerous command: [%s] matched pattern: %s", q[:80], description)
            return False, description

    return True, ""


def safety_warning(query: str, reason: str) -> str:
    """Return a user-friendly safety warning message."""
    return (
        f"⚠️ **Safety Block**: I won't execute that command.\n\n"
        f"**Reason:** The request contains a potentially destructive action: *{reason}*.\n\n"
        f"If you genuinely need this, please run it manually in a terminal where you have full control and can review what it does."
    )
