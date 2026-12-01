from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("files", "0003_sharedfile_classification"),
    ]

    operations = [
        migrations.AddField(
            model_name="sharedfile",
            name="is_encrypted",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="sharedfile",
            name="key_envelopes",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AlterField(
            model_name="sharedfile",
            name="scan_status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"),
                    ("clean", "Clean"),
                    ("infected", "Infected"),
                    ("unchecked", "End-to-end encrypted; not scanned by server"),
                ],
                default="pending",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="fileversion",
            name="is_encrypted",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="fileversion",
            name="key_envelopes",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
