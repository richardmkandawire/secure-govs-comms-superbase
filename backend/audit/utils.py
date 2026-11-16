def client_ip(request):
    """Best-effort client IP, honouring a single proxy hop."""
    if not request:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    return request.META.get("REMOTE_ADDR", "") or None


def _device_details(user_agent):
    ua = (user_agent or "").lower()
    if any(t in ua for t in ("ipad", "tablet")):
        device_type = "Tablet"
    elif any(t in ua for t in ("iphone", "android", "mobile")):
        device_type = "Mobile"
    else:
        device_type = "Desktop"

    if "edg" in ua:
        browser = "Edge"
    elif "chrome" in ua or "crios" in ua:
        browser = "Chrome"
    elif "firefox" in ua or "fxios" in ua:
        browser = "Firefox"
    elif "safari" in ua:
        browser = "Safari"
    else:
        browser = "Unknown browser"

    return device_type, f"{browser} on {device_type}"


def record_login_attempt(request, username, success, user=None):
    """Record a sign-in attempt and raise a brute-force alert when warranted.

    Best-effort — never raises, so it can never break the login request.
    """
    try:
        from .models import LoginAttempt

        ip = client_ip(request) or "0.0.0.0"
        ua = (request.META.get("HTTP_USER_AGENT", "") if request else "")[:500]

        LoginAttempt.objects.create(
            username=str(username or "")[:150],
            ip_address=ip,
            user_agent=ua,
            success=success,
            user=user if (user and getattr(user, "is_authenticated", False)) else None,
        )

        if not success:
            _maybe_raise_brute_force_alert(ip, username)
    except Exception as exc:
        try:
            print(f"[LOGIN ATTEMPT SKIP] {exc}")
        except Exception:
            pass


def record_session(request, user):
    """Create or refresh the UserSession row for the current login. Best-effort."""
    try:
        from accounts.models import UserSession

        session_key = getattr(getattr(request, "session", None), "session_key", None)
        if not session_key:
            return

        ua = request.META.get("HTTP_USER_AGENT", "")[:500]
        device_type, device_name = _device_details(ua)

        UserSession.objects.update_or_create(
            session_key=session_key,
            defaults={
                "user": user,
                "ip_address": client_ip(request) or "0.0.0.0",
                "user_agent": ua,
                "device_type": device_type,
                "device_name": device_name,
                "is_active": True,
            },
        )
    except Exception as exc:
        try:
            print(f"[SESSION RECORD SKIP] {exc}")
        except Exception:
            pass


def end_session(request):
    """Mark the current session inactive (used on sign-out). Best-effort."""
    try:
        from accounts.models import UserSession

        session_key = getattr(getattr(request, "session", None), "session_key", None)
        if session_key:
            UserSession.objects.filter(session_key=session_key).update(is_active=False)
    except Exception as exc:
        try:
            print(f"[SESSION END SKIP] {exc}")
        except Exception:
            pass


def _maybe_raise_brute_force_alert(ip, username):
    """Open a SecurityAlert when an IP trips the failed-login threshold."""
    from datetime import timedelta

    from django.utils import timezone

    from .models import LoginAttempt, SecurityAlert

    window = timezone.now() - timedelta(minutes=15)
    failures = LoginAttempt.objects.filter(
        ip_address=ip, success=False, created_at__gte=window
    ).count()
    if failures < 5:
        return

    already_open = SecurityAlert.objects.filter(
        alert_type="brute_force",
        ip_address=ip,
        status=SecurityAlert.Status.OPEN,
        created_at__gte=window,
    ).exists()
    if already_open:
        return

    SecurityAlert.objects.create(
        title=f"Repeated failed sign-ins from {ip}",
        description=(
            f"{failures} failed sign-in attempts from {ip} in the last 15 minutes. "
            "The account may be under a brute-force attack."
        ),
        severity=SecurityAlert.Severity.HIGH,
        alert_type="brute_force",
        ip_address=ip,
        metadata={"attempts": failures, "username_attempted": str(username or "")},
    )


def log_event(request, action, user=None, **detail):
    """
    Best-effort audit logging. Never raises — so it can never break the request.
    """
    try:
        from .models import AuditLog

        ip = ""
        ua = ""
        if request:
            ip = request.META.get("REMOTE_ADDR", "")
            ua = request.META.get("HTTP_USER_AGENT", "")[:500]

        log_user = user if (user and getattr(user, "is_authenticated", False)) else None

        username_attempted = str(detail.pop("username_attempted", ""))[:150]
        user_agent_override = str(detail.pop("user_agent", ""))[:500]

        clean_detail = {k: str(v) for k, v in detail.items()}

        AuditLog.objects.create(
            action=action,
            user=log_user,
            ip_address=ip or "0.0.0.0",
            username_attempted=username_attempted,
            user_agent=user_agent_override or ua,
            detail=clean_detail,
        )
    except Exception as exc:
        try:
            print(f"[AUDIT SKIP] {action}: {exc}")
        except Exception:
            pass