import base64
import json
import random
from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from . import face
from .face import FaceSample
from .models import FaceTemplate, User
from .test_mfa import PASSWORD, login_verified
from .test_registration import PAYLOAD


# --- a stand-in for the camera step -----------------------------------------
def person_vector(name, dim=64):
    r = random.Random(name)
    v = [r.gauss(0, 1) for _ in range(dim)]
    n = sum(x * x for x in v) ** 0.5
    return [x / n for x in v]


def frame(person, yaw=0.0, jitter=1):
    """A fake 'picture': base64 of a tiny JSON note saying who is in it and head turn."""
    return base64.b64encode(json.dumps({"p": person, "yaw": yaw, "j": jitter}).encode()).decode()


def fake_analyze(data):
    note = json.loads(data)
    base = person_vector(note["p"])
    r = random.Random(note["j"])
    noisy = [x + r.gauss(0, 0.02) for x in base]
    return FaceSample(embedding=noisy, yaw=note["yaw"])


def good_frames(person, direction):
    turn = 0.4 if direction == "left" else -0.4
    return [frame(person, 0.0, 1), frame(person, 0.02, 2), frame(person, turn, 3)]


@override_settings(MFA_ENFORCED=True)
class FaceTests(APITestCase):
    def setUp(self):
        cache.clear()
        patcher = patch("accounts.face.analyze_frame", side_effect=fake_analyze)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.alice = User.objects.create_user("alice", password=PASSWORD, role="staff")

    # helpers
    def challenge(self, client):
        r = client.post("/api/auth/face/challenge/")
        self.assertEqual(r.status_code, 200, r.content)
        return r.json()["direction"]

    def enroll(self, client, person="alice-face", frames=None, consent=True):
        d = self.challenge(client)
        return client.post("/api/auth/face/enroll/",
                           {"frames": frames or good_frames(person, d), "consent": consent}, format="json")

    def password_login(self, client, username="alice"):
        return client.post("/api/auth/login/", {"username": username, "password": PASSWORD}, format="json")

    def verify(self, client, person="alice-face", frames_fn=None):
        d = self.challenge(client)
        frames = frames_fn(d) if frames_fn else good_frames(person, d)
        return client.post("/api/auth/face/verify/", {"frames": frames}, format="json")

    def enrolled_alice(self):
        c = APIClient(); self.password_login(c)
        self.assertEqual(self.enroll(c).status_code, 201)

    # --- sanity of the fake people -----------------------------------------
    def test_fake_people_are_distinguishable(self):
        same = face.cosine(fake_analyze(frame("a", 0, 1).encode() and base64.b64decode(frame("a", 0, 1))).embedding,
                           fake_analyze(base64.b64decode(frame("a", 0, 2))).embedding)
        other = face.cosine(person_vector("a"), person_vector("b"))
        self.assertGreater(same, 0.9)
        self.assertLess(other, 0.3)

    # --- registration -> enrollment -> approval -> sign-in ------------------
    def test_full_journey_register_face_approve_sign_in(self):
        c = APIClient()
        self.assertEqual(c.post("/api/auth/register/", PAYLOAD, format="json").status_code, 201)
        r = self.enroll(c, person="grace-face")
        self.assertEqual(r.status_code, 201, r.content)
        grace = User.objects.get(username="newstaff")
        self.assertTrue(FaceTemplate.objects.filter(user=grace).exists())
        self.assertFalse(grace.is_active)  # still waiting for approval
        self.assertTrue(AuditLog.objects.filter(action="face_enrolled", user=grace).exists())

        grace.approval_status, grace.is_active, grace.role = "approved", True, "staff"
        grace.save()

        c2 = APIClient()
        login = c2.post("/api/auth/login/", {"username": "newstaff", "password": PASSWORD}, format="json").json()
        self.assertEqual(login["mfa"], "verify_required")
        self.assertEqual(login["methods"], ["face"])
        self.assertEqual(c2.get("/api/auth/users/").status_code, 403)
        self.assertEqual(self.verify(c2, "grace-face").status_code, 200)
        self.assertEqual(c2.get("/api/auth/users/").status_code, 200)
        self.assertTrue(AuditLog.objects.filter(action="face_success", user=grace).exists())

    def test_stored_template_is_encrypted_and_holds_no_photo(self):
        self.enrolled_alice()
        blob = bytes(FaceTemplate.objects.get(user=self.alice).template)
        self.assertNotIn(b"[", blob)  # not readable JSON numbers
        with self.assertRaises(Exception):
            json.loads(blob)
        self.assertEqual(len(face.decrypt_templates(blob)[0]), 64)

    # --- who may call what ---------------------------------------------------
    def test_strangers_cannot_use_face_endpoints(self):
        c = APIClient()
        self.assertEqual(c.post("/api/auth/face/challenge/").status_code, 403)
        self.assertEqual(c.post("/api/auth/face/enroll/", {"frames": [], "consent": True}, format="json").status_code, 403)
        self.assertEqual(c.post("/api/auth/face/verify/", {"frames": []}, format="json").status_code, 403)

    def test_registrant_cannot_sign_in_with_face_before_approval(self):
        c = APIClient()
        c.post("/api/auth/register/", PAYLOAD, format="json")
        self.assertEqual(self.enroll(c).status_code, 201)
        # the enrollment pass is spent: no more prompts, and verify is not available
        self.assertEqual(c.post("/api/auth/face/challenge/").status_code, 403)
        r = c.post("/api/auth/face/verify/", {"frames": good_frames("alice-face", "left")}, format="json")
        self.assertEqual(r.status_code, 403)

    def test_existing_user_can_enroll_after_password_and_gets_backup_codes(self):
        c = APIClient(); self.password_login(c)
        r = self.enroll(c)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(r.json()["backup_codes"]), 10)
        self.assertEqual(c.get("/api/auth/users/").status_code, 200)

    def test_password_only_session_cannot_add_a_second_face(self):
        self.enrolled_alice()
        attacker = APIClient(); self.password_login(attacker)
        d = self.challenge(attacker)
        r = attacker.post("/api/auth/face/enroll/",
                          {"frames": good_frames("attacker", d), "consent": True}, format="json")
        self.assertEqual(r.status_code, 403)  # must complete the existing second step first
        self.assertEqual(FaceTemplate.objects.filter(user=self.alice).count(), 1)

    def test_password_only_session_cannot_enroll_when_user_has_other_factor(self):
        from .test_mfa import make_device
        make_device(self.alice)
        c = APIClient(); self.password_login(c)
        self.assertEqual(self.enroll(c).status_code, 403)

    # --- matching and liveness --------------------------------------------------
    def test_wrong_person_is_rejected_and_logged(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        r = self.verify(c, person="someone-else")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(c.get("/api/auth/users/").status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action="face_failed", user=self.alice).exists())

    def test_photo_without_head_turn_is_rejected(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        r = self.verify(c, frames_fn=lambda d: [frame("alice-face", 0.0, i) for i in (1, 2, 3)])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(c.get("/api/auth/users/").status_code, 403)

    def test_turning_the_wrong_way_is_rejected(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        def wrong_way(d):
            turn = -0.4 if d == "left" else 0.4
            return [frame("alice-face", 0.0, 1), frame("alice-face", 0.0, 2), frame("alice-face", turn, 3)]
        self.assertEqual(self.verify(c, frames_fn=wrong_way).status_code, 400)

    def test_second_person_swapped_into_the_turn_is_rejected(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        def swapped(d):
            turn = 0.4 if d == "left" else -0.4
            return [frame("alice-face", 0.0, 1), frame("alice-face", 0.0, 2), frame("someone-else", turn, 3)]
        self.assertEqual(self.verify(c, frames_fn=swapped).status_code, 400)

    def test_prompt_is_single_use(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        d = self.challenge(c)
        body = {"frames": good_frames("alice-face", d)}
        self.assertEqual(c.post("/api/auth/face/verify/", body, format="json").status_code, 200)
        c2 = APIClient(); self.password_login(c2)  # a fresh session cannot reuse it
        self.assertEqual(c2.post("/api/auth/face/verify/", body, format="json").status_code, 400)

    def test_no_prompt_means_no_attempt(self):
        self.enrolled_alice()
        c = APIClient(); self.password_login(c)
        r = c.post("/api/auth/face/verify/", {"frames": good_frames("alice-face", "left")}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_five_failures_lock_face_checks_for_a_while(self):
        self.enrolled_alice()
        for _ in range(5):
            AuditLog.objects.create(user=self.alice, action="face_failed")
        c = APIClient(); self.password_login(c)
        self.assertEqual(self.verify(c).status_code, 429)

    # --- enrollment input rules -----------------------------------------------------
    def test_consent_and_frame_count_are_required(self):
        c = APIClient(); self.password_login(c)
        self.assertEqual(self.enroll(c, consent=False).status_code, 400)
        d = self.challenge(c)
        r = c.post("/api/auth/face/enroll/", {"frames": good_frames("x", d)[:2], "consent": True}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertFalse(FaceTemplate.objects.filter(user=self.alice).exists())

    def test_garbage_pictures_are_rejected(self):
        c = APIClient(); self.password_login(c)
        d = self.challenge(c)
        r = c.post("/api/auth/face/enroll/", {"frames": ["***", "***", "***"], "consent": True}, format="json")
        self.assertEqual(r.status_code, 400)

    # --- admin recovery ---------------------------------------------------------------
    def test_admin_reset_removes_the_face(self):
        self.enrolled_alice()
        admin = User.objects.create_user("boss", password=PASSWORD, role="admin")
        ac = APIClient(); login_verified(ac, admin)
        self.assertEqual(ac.post(f"/api/auth/mfa/reset/{self.alice.pk}/").status_code, 200)
        self.assertFalse(FaceTemplate.objects.filter(user=self.alice).exists())