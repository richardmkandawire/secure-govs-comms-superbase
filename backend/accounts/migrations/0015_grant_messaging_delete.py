from django.db import migrations


ROLES = ("dept_head", "staff")


def grant_messaging_delete(apps, schema_editor):
    Permission = apps.get_model("accounts", "Permission")
    RolePermission = apps.get_model("accounts", "RolePermission")
    permission, _ = Permission.objects.get_or_create(
        module="messaging",
        action="delete",
        defaults={
            "name": "Messaging: Delete",
            "description": "Allows delete access to Messaging.",
        },
    )

    for role in ROLES:
        RolePermission.objects.get_or_create(role=role, permission=permission)


def revoke_messaging_delete(apps, schema_editor):
    RolePermission = apps.get_model("accounts", "RolePermission")
    RolePermission.objects.filter(
        role__in=ROLES,
        permission__module="messaging",
        permission__action="delete",
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0014_emailotpdevice_name_smsdevice_name_and_more"),
    ]

    operations = [
        migrations.RunPython(grant_messaging_delete, revoke_messaging_delete),
    ]
