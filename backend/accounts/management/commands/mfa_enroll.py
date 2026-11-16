from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice
import base64

from accounts.mfa import format_backup_code, generate_backup_codes
from accounts.models import User
from audit.models import AuditLog


class Command(BaseCommand):
    help = (
        "Operator tool: (re)create an authenticator for a user and print the setup key. "
        "Use it to bootstrap the first administrator, whose Django admin login needs MFA. "
        "Run only on a trusted terminal: the output contains secrets."
    )

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        username = options["username"]
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f"No such user: {username}")

        TOTPDevice.objects.filter(user=user).delete()
        StaticDevice.objects.filter(user=user).delete()
        device = TOTPDevice.objects.create(user=user, name="authenticator", confirmed=True)
        codes = generate_backup_codes(user)
        AuditLog.objects.create(
            action="mfa_enrolled_cli", username_attempted=username, detail={"via": "management command"}
        )

        self.stdout.write(self.style.SUCCESS(f"Authenticator created for {username}.\n"))
        self.stdout.write("In your authenticator app choose 'Enter a setup key' and use:")
        self.stdout.write(f"  Account : {username}")
        self.stdout.write(f"  Key     : {base64.b32encode(device.bin_key).decode()}")
        self.stdout.write("  Type    : Time-based\n")
        self.stdout.write("Or open this URL in a QR generator you trust:")
        self.stdout.write(f"  {device.config_url}\n")
        self.stdout.write("Backup codes (single use, store safely):")
        for c in codes:
            self.stdout.write(f"  {format_backup_code(c)}")