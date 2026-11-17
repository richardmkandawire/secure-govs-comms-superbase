from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from accounts.permissions import grant_permission_to_role
from accounts.models import User
from accounts.test_mfa import PASSWORD, login_verified
from audit.models import AuditLog
from .models import Conversation, Message, OfficialRecord, Participant

SECRET_TEXT = "the budget figures are 123456"


@override_settings(MFA_ENFORCED=True)
class MessagingTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.a = User.objects.create_user("anna", password=PASSWORD, role="staff")
        self.b = User.objects.create_user("ben", password=PASSWORD, role="staff")
        self.c = User.objects.create_user("carl", password=PASSWORD, role="dept_head")
        self.citizen = User.objects.create_user("cora", password=PASSWORD, role="citizen")
        self.clients = {}
        for role in (User.Role.STAFF, User.Role.DEPT_HEAD):
            for action in ("view", "create", "edit"):
                grant_permission_to_role(role, "messaging", action)
        for u in (self.a, self.b, self.c, self.citizen):
            u.email_verified = True
            u.approval_status = User.ApprovalStatus.APPROVED
            u.save(update_fields=("email_verified", "approval_status"))
            client = APIClient()
            login_verified(client, u)
            self.clients[u.username] = client

    def start(self, sender="anna", recipients=None, **extra):
        recipients = recipients if recipients is not None else [self.b.pk]
        body = {"subject": "Budget", "participant_ids": recipients, "body": SECRET_TEXT, **extra}
        return self.clients[sender].post("/api/messaging/conversations/", body, format="json")

    def test_conversation_can_start_without_an_initial_message(self):
        response = self.clients["anna"].post(
            "/api/messaging/conversations/",
            {"subject": "Private group", "participant_ids": [self.b.pk]},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Message.objects.filter(conversation_id=response.json()["id"]).count(), 0)

    # --- the important one: people outside a thread cannot see it ---------------
    def test_outsider_gets_404_everywhere_not_403(self):
        pk = self.start().json()["id"]
        carl = self.clients["carl"]
        self.assertEqual(carl.get(f"/api/messaging/conversations/{pk}/").status_code, 404)
        self.assertEqual(carl.get(f"/api/messaging/conversations/{pk}/messages/").status_code, 404)
        self.assertEqual(carl.delete(f"/api/messaging/conversations/{pk}/").status_code, 404)
        r = carl.post(f"/api/messaging/conversations/{pk}/messages/", {"body": "hi"}, format="json")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(carl.get("/api/messaging/conversations/").json(), [])
        self.assertEqual(Message.objects.filter(sender=self.c).count(), 0)

    def test_participants_can_read_and_reply(self):
        pk = self.start().json()["id"]
        ben = self.clients["ben"]
        self.assertEqual(len(ben.get("/api/messaging/conversations/").json()), 1)
        self.assertEqual(ben.post(f"/api/messaging/conversations/{pk}/messages/", {"body": "Got it"}, format="json").status_code, 201)
        msgs = self.clients["anna"].get(f"/api/messaging/conversations/{pk}/messages/").json()
        self.assertEqual([m["sender"] for m in msgs], ["anna", "ben"])
        self.assertEqual(msgs[0]["body"], SECRET_TEXT)

    def test_deleting_a_conversation_removes_it_only_for_the_requesting_user(self):
        response = self.start()
        self.assertEqual(response.status_code, 201, response.content)
        pk = response.json()["id"]

        response = self.clients["anna"].delete(f"/api/messaging/conversations/{pk}/")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.clients["anna"].get("/api/messaging/conversations/").json(), [])
        self.assertEqual(self.clients["anna"].get(f"/api/messaging/conversations/{pk}/").status_code, 404)
        self.assertEqual(len(self.clients["ben"].get("/api/messaging/conversations/").json()), 1)
        self.assertEqual(self.clients["ben"].get(f"/api/messaging/conversations/{pk}/messages/").json()[0]["body"], SECRET_TEXT)
        self.assertTrue(Conversation.objects.filter(pk=pk).exists())
        self.assertEqual(Participant.objects.filter(conversation_id=pk).count(), 1)

    def test_deleting_the_last_conversation_removes_the_orphaned_thread(self):
        response = self.start()
        self.assertEqual(response.status_code, 201, response.content)
        pk = response.json()["id"]

        self.assertEqual(self.clients["ben"].delete(f"/api/messaging/conversations/{pk}/").status_code, 204)
        self.assertEqual(self.clients["anna"].delete(f"/api/messaging/conversations/{pk}/").status_code, 204)
        self.assertFalse(Conversation.objects.filter(pk=pk).exists())
        self.assertFalse(Message.objects.filter(conversation_id=pk).exists())

    def test_reading_marks_the_thread_read(self):
        pk = self.start().json()["id"]
        member = Participant.objects.get(conversation_id=pk, user=self.b)
        self.assertIsNone(member.last_read_at)
        self.clients["ben"].get(f"/api/messaging/conversations/{pk}/messages/")
        member.refresh_from_db()
        self.assertIsNotNone(member.last_read_at)

    def test_unread_flag_follows_what_others_wrote_and_what_you_have_read(self):
        pk = self.start().json()["id"]
        flags = lambda who: [c["unread"] for c in self.clients[who].get("/api/messaging/conversations/").json()]
        self.assertEqual(flags("anna"), [False])  # your own message is never "unread"
        self.assertEqual(flags("ben"), [True])
        self.clients["ben"].get(f"/api/messaging/conversations/{pk}/messages/")
        self.assertEqual(flags("ben"), [False])
        self.clients["ben"].post(f"/api/messaging/conversations/{pk}/messages/", {"body": "ok"}, format="json")
        self.assertEqual(flags("anna"), [True])

    # --- who is allowed in at all ----------------------------------------------------
    def test_anonymous_and_password_only_sessions_are_refused(self):
        self.assertEqual(APIClient().get("/api/messaging/conversations/").status_code, 403)
        password_only = APIClient()
        password_only.post("/api/auth/login/", {"username": "anna", "password": PASSWORD}, format="json")
        self.assertEqual(password_only.get("/api/messaging/conversations/").status_code, 403)

    def test_citizens_cannot_use_messaging(self):
        self.assertEqual(self.clients["cora"].get("/api/messaging/conversations/").status_code, 403)
        self.assertEqual(self.start(sender="cora").status_code, 403)

    def test_cannot_start_a_thread_with_invalid_recipients(self):
        self.assertEqual(self.start(recipients=[self.citizen.pk]).status_code, 400)
        self.assertEqual(self.start(recipients=[99999]).status_code, 400)
        self.assertEqual(self.start(recipients=[]).status_code, 400)
        User.objects.filter(pk=self.b.pk).update(is_active=False)
        self.assertEqual(self.start().status_code, 400)
        self.assertEqual(Conversation.objects.count(), 0)

    def test_message_rules(self):
        pk = self.start().json()["id"]
        anna = self.clients["anna"]
        self.assertEqual(anna.post(f"/api/messaging/conversations/{pk}/messages/", {"body": "   "}, format="json").status_code, 400)
        self.assertEqual(anna.post(f"/api/messaging/conversations/{pk}/messages/", {"body": "x" * 10001}, format="json").status_code, 400)

    def test_classified_messages_are_hidden_above_the_readers_clearance(self):
        self.c.clearance_level = "HIGH"
        self.c.save(update_fields=["clearance_level"])
        pk = self.start(recipients=[self.b.pk, self.c.pk]).json()["id"]
        response = self.clients["carl"].post(
            f"/api/messaging/conversations/{pk}/messages/",
            {
                "encrypted_payload": '{"ct":"secret"}',
                "is_encrypted": True,
                "classification": "CONFIDENTIAL",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        message_id = response.json()["id"]

        low_messages = self.clients["ben"].get(
            f"/api/messaging/conversations/{pk}/messages/"
        ).json()
        self.assertEqual(len(low_messages), 1)
        self.assertEqual(low_messages[0]["body"], SECRET_TEXT)
        self.assertEqual(
            self.clients["ben"].post(
                f"/api/messaging/messages/{message_id}/react/",
                {"emoji": "👍"},
                format="json",
            ).status_code,
            404,
        )
        high_messages = self.clients["carl"].get(
            f"/api/messaging/conversations/{pk}/messages/"
        ).json()
        self.assertEqual(high_messages[-1]["classification"], "CONFIDENTIAL")

    def test_restricted_messages_require_encryption_and_sender_clearance(self):
        pk = self.start(recipients=[self.b.pk, self.c.pk]).json()["id"]
        low_response = self.clients["anna"].post(
            f"/api/messaging/conversations/{pk}/messages/",
            {"body": "restricted", "classification": "RESTRICTED"},
            format="json",
        )
        self.assertEqual(low_response.status_code, 403)

        self.c.clearance_level = "HIGH"
        self.c.save(update_fields=["clearance_level"])
        unencrypted = self.clients["carl"].post(
            f"/api/messaging/conversations/{pk}/messages/",
            {"body": "restricted", "classification": "RESTRICTED"},
            format="json",
        )
        self.assertEqual(unencrypted.status_code, 400)

    def test_official_records_store_ciphertext_in_a_verified_immutable_chain(self):
        self.c.clearance_level = "HIGH"
        self.c.save(update_fields=["clearance_level"])
        pk = self.start(recipients=[self.b.pk, self.c.pk]).json()["id"]
        response = self.clients["carl"].post(
            f"/api/messaging/conversations/{pk}/messages/",
            {
                "encrypted_payload": '{"ct":"archived-secret"}',
                "is_encrypted": True,
                "classification": "CONFIDENTIAL",
                "is_official_record": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        archived = OfficialRecord.objects.get(message_id_snapshot=response.json()["id"])
        self.assertEqual(archived.encrypted_payload, '{"ct":"archived-secret"}')
        self.assertEqual(response.json()["body"], "")
        self.assertFalse(hasattr(archived, "body"))

        archive = self.clients["carl"].get("/api/messaging/records/")
        self.assertEqual(archive.status_code, 200)
        self.assertTrue(archive.json()["chain_verified"])
        self.assertEqual(len(archive.json()["records"]), 1)
        self.assertEqual(
            self.clients["anna"].get("/api/messaging/records/").status_code,
            403,
        )

        archived.sender_username = "tampered"
        with self.assertRaises(ValidationError):
            archived.save()
        with self.assertRaises(ValidationError):
            archived.delete()

    # --- audit hygiene --------------------------------------------------------------------
    def test_audit_log_records_events_but_never_message_text(self):
        pk = self.start().json()["id"]
        self.clients["ben"].post(f"/api/messaging/conversations/{pk}/messages/", {"body": SECRET_TEXT + " again"}, format="json")
        logs = AuditLog.objects.filter(action__in=["conversation_created", "message_sent"])
        self.assertEqual(logs.count(), 2)
        blob = " ".join(str(l.detail) for l in logs)
        self.assertNotIn("budget", blob)
        self.assertNotIn("123456", blob)

    # --- the recipient directory -----------------------------------------------------------
    def test_directory_hides_self_citizens_and_inactive_users(self):
        User.objects.create_user("dormant", password=PASSWORD, role="staff", is_active=False)
        names = [u["username"] for u in self.clients["anna"].get("/api/auth/users/").json()]
        self.assertEqual(sorted(names), ["ben", "carl"])
        found = [u["username"] for u in self.clients["anna"].get("/api/auth/users/?q=BE").json()]
        self.assertEqual(found, ["ben"])
        self.assertEqual(self.clients["cora"].get("/api/auth/users/").status_code, 403)