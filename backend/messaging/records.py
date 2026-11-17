import hashlib
import hmac
import json

from django.conf import settings
from django.utils import timezone

from .models import OfficialRecord


def _record_hash(record):
    material = {
        "message_id": record.message_id_snapshot,
        "conversation_id": record.conversation_id_snapshot,
        "sender": record.sender_username,
        "classification": record.classification,
        "encrypted_payload": record.encrypted_payload,
        "created_at": record.created_at_snapshot.isoformat(),
        "archived_at": record.archived_at.isoformat(),
        "previous_hash": record.previous_hash,
    }
    canonical = json.dumps(material, sort_keys=True, separators=(",", ":")).encode()
    return hmac.new(settings.SECRET_KEY.encode(), canonical, hashlib.sha256).hexdigest()


def archive_official_message(message):
    previous = OfficialRecord.objects.select_for_update().order_by("-id").first()
    record = OfficialRecord(
        message_id_snapshot=message.id,
        conversation_id_snapshot=message.conversation_id,
        sender_username=message.sender.username,
        classification=message.classification,
        encrypted_payload=message.encrypted_payload,
        created_at_snapshot=message.created_at,
        archived_at=timezone.now(),
        previous_hash=previous.chain_hash if previous else "",
    )
    record.chain_hash = _record_hash(record)
    record.save(force_insert=True)
    return record


def verify_official_record_chain(records):
    previous_hash = ""
    for record in records:
        if record.previous_hash != previous_hash or not hmac.compare_digest(
            record.chain_hash, _record_hash(record)
        ):
            return False
        previous_hash = record.chain_hash
    return True
