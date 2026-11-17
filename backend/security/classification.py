CLASSIFICATION_RANK = {
    "PUBLIC": 0,
    "RESTRICTED": 1,
    "CONFIDENTIAL": 2,
}

CLEARANCE_RANK = {
    "LOW": 0,
    "MEDIUM": 1,
    "HIGH": 2,
    **CLASSIFICATION_RANK,
}


def can_access_classification(user, classification):
    clearance = CLEARANCE_RANK.get(str(getattr(user, "clearance_level", "")).upper())
    required = CLASSIFICATION_RANK.get(str(classification or "").upper())
    return clearance is not None and required is not None and clearance >= required


def accessible_classifications(user):
    clearance = CLEARANCE_RANK.get(str(getattr(user, "clearance_level", "")).upper(), -1)
    return [
        classification
        for classification, rank in CLASSIFICATION_RANK.items()
        if rank <= clearance
    ]
