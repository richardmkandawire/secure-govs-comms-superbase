"""Seed the permission catalogue and default role grants.

Without this data the granular RBAC checks stay dormant (no Permission rows,
nothing granted). Running it makes ``has_permission()`` meaningful out of the
box while leaving room for admins to tune grants through the Permissions UI.
"""

from django.db import migrations

MODULES = ["messaging", "files", "users", "audit", "security", "analytics"]
ACTIONS = ["view", "create", "edit", "delete", "export", "admin"]

MODULE_LABELS = {
    "messaging": "Messaging",
    "files": "File Management",
    "users": "User Management",
    "audit": "Audit Logs",
    "security": "Security Settings",
    "analytics": "Analytics",
}
ACTION_LABELS = {
    "view": "View",
    "create": "Create",
    "edit": "Edit",
    "delete": "Delete",
    "export": "Export",
    "admin": "Full Admin",
}

# role -> list of (module, action) grants. "admin" receives everything.
ROLE_GRANTS = {
    "admin": [(m, a) for m in MODULES for a in ACTIONS],
    "dept_head": [
        ("messaging", "view"), ("messaging", "create"), ("messaging", "edit"),
        ("files", "view"), ("files", "create"), ("files", "edit"), ("files", "delete"),
        ("users", "view"),
        ("audit", "view"),
        ("security", "view"),
        ("analytics", "view"),
    ],
    "staff": [
        ("messaging", "view"), ("messaging", "create"), ("messaging", "edit"),
        ("files", "view"), ("files", "create"), ("files", "edit"), ("files", "delete"),
    ],
    "citizen": [
        ("files", "view"),
    ],
}


def seed(apps, schema_editor):
    Permission = apps.get_model("accounts", "Permission")
    RolePermission = apps.get_model("accounts", "RolePermission")

    catalogue = {}
    for module in MODULES:
        for action in ACTIONS:
            perm, _ = Permission.objects.get_or_create(
                module=module,
                action=action,
                defaults={
                    "name": f"{MODULE_LABELS[module]}: {ACTION_LABELS[action]}",
                    "description": f"Allows {ACTION_LABELS[action].lower()} access to {MODULE_LABELS[module]}.",
                },
            )
            catalogue[(module, action)] = perm

    for role, grants in ROLE_GRANTS.items():
        for module, action in grants:
            perm = catalogue.get((module, action))
            if perm is None:
                continue
            RolePermission.objects.get_or_create(role=role, permission=perm)


def unseed(apps, schema_editor):
    RolePermission = apps.get_model("accounts", "RolePermission")
    Permission = apps.get_model("accounts", "Permission")
    RolePermission.objects.filter(role__in=ROLE_GRANTS.keys()).delete()
    Permission.objects.filter(module__in=MODULES, action__in=ACTIONS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0011_emailotpdevice_smsdevice"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
