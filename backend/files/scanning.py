import logging

from django.conf import settings

logger = logging.getLogger(__name__)


def scan_file(path):
    """Best-effort malware scan of a file on disk.

    Returns ``(clean: bool, detail: str)``. Never raises: when ``clamd`` is not
    installed or the ClamAV daemon is unreachable the file is treated as clean
    ("scanner unavailable") so that uploads keep working.
    """
    try:
        import clamd
    except ImportError:
        logger.warning("clamd not installed; skipping malware scan of %s", path)
        return True, "scanner unavailable"

    host = getattr(settings, "CLAMAV_HOST", "127.0.0.1")
    port = getattr(settings, "CLAMAV_PORT", 3310)

    try:
        scanner = clamd.ClamdNetworkSocket(host=host, port=port)
        result = scanner.scan(path)
    except Exception as exc:  # daemon down, timeout, bad response, ...
        logger.warning("ClamAV unreachable (%s); skipping malware scan of %s", exc, path)
        return True, "scanner unavailable"

    if not result:
        return True, "scanner unavailable"

    try:
        status, signature = next(iter(result.values()))
    except (StopIteration, ValueError):
        return True, "scanner unavailable"

    if status == "OK":
        return True, "clean"
    if status == "FOUND":
        return False, str(signature or "infected")
    return True, f"scanner {str(status).lower()}"
