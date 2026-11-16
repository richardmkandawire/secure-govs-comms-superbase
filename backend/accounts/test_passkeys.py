import base64
import hashlib
import json
import os
import struct

import cbor2
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import Passkey, User
from .test_mfa import PASSWORD, login_verified

RP_ID = "localhost"
ORIGIN = "http://localhost:5173"


def b64u(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class FakeAuthenticator:
    """Stands in for Windows Hello / Face ID in tests (WebAuthn 'none' attestation, ES256)."""

    def __init__(self, origin=ORIGIN):
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.cred_id = os.urandom(32)
        self.count = 0
        self.origin = origin
        self.rp_hash = hashlib.sha256(RP_ID.encode()).digest()

    def _client_data(self, kind, challenge):
        return json.dumps(
            {"type": kind, "challenge": challenge, "origin": self.origin, "crossOrigin": False}
        ).encode()

    def register(self, options):
        n = self.key.public_key().public_numbers()
        cose = cbor2.dumps({1: 2, 3: -7, -1: 1, -2: n.x.to_bytes(32, "big"), -3: n.y.to_bytes(32, "big")})
        auth = (self.rp_hash + bytes([0x01 | 0x04 | 0x40]) + struct.pack(">I", 0) + b"\x00" * 16
                + struct.pack(">H", len(self.cred_id)) + self.cred_id + cose)
        att = cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": auth})
        return {
            "id": b64u(self.cred_id), "rawId": b64u(self.cred_id), "type": "public-key",
            "response": {
                "clientDataJSON": b64u(self._client_data("webauthn.create", options["challenge"])),
                "attestationObject": b64u(att), "transports": ["internal"],
            },
            "clientExtensionResults": {},
        }

    def authenticate(self, options):
        self.count += 1
        client = self._client_data("webauthn.get", options["challenge"])
        auth = self.rp_hash + bytes([0x01 | 0x04]) + struct.pack(">I", self.count)
        sig = self.key.sign(auth + hashlib.sha256(client).digest(), ec.ECDSA(hashes.SHA256()))
        return {
            "id": b64u(self.cred_id), "rawId": b64u(self.cred_id), "type": "public-key",
            "response": {
                "clientDataJSON": b64u(client), "authenticatorData": b64u(auth),
                "signature": b64u(sig), "userHandle": None,
            },
            "clientExtensionResults": {},
        }


@override_settings(MFA_ENFORCED=True)  # tests must not depend on the .env switch
class PasskeyTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.alice = User.objects.create_user("alice", password=PASSWORD, role="staff")
        self.admin = User.objects.create_user("boss", password=PASSWORD, role="admin")

        self.alice.email_verified = True
        self.alice.approval_status = User.ApprovalStatus.APPROVED
        self.alice.save(update_fields=["email_verified", "approval_status"])

    def password_login(self, client, username="alice"):
        return client.post("/api/auth/login/", {"username": username, "password": PASSWORD}, format="json")

    def register(self, client, device):
        opts = client.post("/api/auth/passkey/register/options/")
        self.assertEqual(opts.status_code, 200)
        return client.post("/api/auth/passkey/register/verify/", device.register(opts.json()), format="json")

    def sign_in(self, client, device, username="alice"):
        self.password_login(client, username)
        opts = client.post("/api/auth/passkey/login/options/")
        self.assertEqual(opts.status_code, 200)
        return client.post("/api/auth/passkey/login/verify/", device.authenticate(opts.json()), format="json")

    def test_first_time_registration_completes_sign_in_and_issues_backup_codes(self):
        self.password_login(self.client)
        dev = FakeAuthenticator()
        r = self.register(self.client, dev)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(len(r.json()["backup_codes"]), 10)
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 200)
        self.assertTrue(Passkey.objects.filter(user=self.alice).exists())
        self.assertTrue(AuditLog.objects.filter(action="passkey_registered").exists())

    def test_sign_in_with_passkey(self):
        c1 = APIClient(); self.password_login(c1); dev = FakeAuthenticator(); self.register(c1, dev)

        c2 = APIClient()
        self.assertEqual(self.password_login(c2).json()["mfa"], "verify_required")
        self.assertEqual(c2.get("/api/auth/users/").status_code, 403)
        c2_resp = self.sign_in(APIClient(), dev)  # fresh client end to end
        self.assertEqual(c2_resp.status_code, 200, c2_resp.content)

        c3 = APIClient()
        self.assertEqual(self.sign_in(c3, dev).status_code, 200)
        self.assertEqual(c3.get("/api/auth/users/").status_code, 200)
        self.assertEqual(c3.get("/api/auth/me/").json()["mfa"], "verified")
        self.assertEqual(Passkey.objects.get(user=self.alice).sign_count, 2)

    def test_wrong_device_key_is_rejected(self):
        c1 = APIClient(); self.password_login(c1); self.register(c1, FakeAuthenticator())
        attacker = FakeAuthenticator()  # different key pair
        attacker.cred_id = base64.urlsafe_b64decode(Passkey.objects.get().credential_id + "==")  # claims alice's id
        c2 = APIClient()
        r = self.sign_in(c2, attacker)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(c2.get("/api/auth/users/").status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action="passkey_failed").exists())

    def test_wrong_origin_is_rejected(self):
        c1 = APIClient(); self.password_login(c1); self.register(c1, FakeAuthenticator())
        phisher = FakeAuthenticator(origin="https://evil.example")
        phisher.key = FakeAuthenticator().key
        c2 = APIClient()
        self.assertEqual(self.sign_in(c2, phisher).status_code, 400)

    def test_challenge_cannot_be_reused(self):
        c1 = APIClient(); self.password_login(c1); dev = FakeAuthenticator(); self.register(c1, dev)
        c2 = APIClient(); self.password_login(c2)
        opts = c2.post("/api/auth/passkey/login/options/").json()
        proof = dev.authenticate(opts)
        self.assertEqual(c2.post("/api/auth/passkey/login/verify/", proof, format="json").status_code, 200)
        c3 = APIClient(); self.password_login(c3)
        self.assertEqual(c3.post("/api/auth/passkey/login/verify/", proof, format="json").status_code, 400)

    def test_password_only_session_cannot_register_a_passkey_when_user_already_has_one(self):
        c1 = APIClient(); self.password_login(c1); self.register(c1, FakeAuthenticator())
        attacker_session = APIClient(); self.password_login(attacker_session)
        r = attacker_session.post("/api/auth/passkey/register/options/")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(attacker_session.post("/api/auth/mfa/totp/setup/").status_code, 403)

    def test_admin_reset_removes_passkeys(self):
        c1 = APIClient(); self.password_login(c1); self.register(c1, FakeAuthenticator())
        admin_client = APIClient(); login_verified(admin_client, self.admin)
        self.assertEqual(admin_client.post(f"/api/auth/mfa/reset/{self.alice.pk}/").status_code, 200)
        self.assertFalse(Passkey.objects.filter(user=self.alice).exists())
        self.assertEqual(self.password_login(APIClient()).json()["mfa"], "setup_required")