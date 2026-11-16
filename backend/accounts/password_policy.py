import re
from datetime import timedelta
from django.utils import timezone


def validate_password_policy(password, user=None):
    """
    Validate password against organization or global policy.
    Returns (is_valid, error_message).
    """
    if not user or not user.organization:
        # Default global policy
        min_length = 8
        require_uppercase = True
        require_lowercase = True
        require_digit = True
        require_special = True
    else:
        org = user.organization
        min_length = org.password_min_length
        require_uppercase = org.password_require_uppercase
        require_lowercase = org.password_require_lowercase
        require_digit = org.password_require_digit
        require_special = org.password_require_special

    errors = []

    if len(password) < min_length:
        errors.append(f"Password must be at least {min_length} characters long")

    if require_uppercase and not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")

    if require_lowercase and not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")

    if require_digit and not re.search(r'\d', password):
        errors.append("Password must contain at least one digit")

    if require_special and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")

    if errors:
        return False, "; ".join(errors)

    return True, None


def check_password_in_history(user, new_password_hash):
    """
    Check if password is in user's password history.
    Returns True if password is in history (should not be reused).
    """
    if not user.organization:
        history_count = 5  # Default
    else:
        history_count = user.organization.password_history_count

    # Check recent password history
    recent_history = user.password_history.all()[:history_count]
    for entry in recent_history:
        if entry.password_hash == new_password_hash:
            return True

    return False


def check_password_rotation(user):
    """
    Check if user's password needs rotation based on organization policy.
    Returns True if password rotation is required.
    """
    if not user.organization:
        rotation_days = 90  # Default
    else:
        rotation_days = user.organization.password_rotation_days

    # Check if user has password history
    if not user.password_history.exists():
        return False

    # Get most recent password change
    last_change = user.password_history.first().changed_at
    if (timezone.now() - last_change).days > rotation_days:
        return True

    return False


def record_password_change(user, password_hash):
    """
    Record a password change in the password history.
    Clean up old entries beyond the history limit.
    """
    from .models import PasswordHistory

    # Create new history entry
    PasswordHistory.objects.create(user=user, password_hash=password_hash)

    # Clean up old entries
    if user.organization:
        history_limit = user.organization.password_history_count
    else:
        history_limit = 5

    # Keep only the most recent N entries
    old_entries = user.password_history.all()[history_limit:]
    old_entries.delete()
