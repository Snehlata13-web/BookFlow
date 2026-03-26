from datetime import datetime
from typing import Any

from bson import ObjectId


def serialize_mongo_doc(document: dict[str, Any] | None) -> dict[str, Any] | None:
    if document is None:
        return None

    parsed: dict[str, Any] = {}
    for key, value in document.items():
        if key == "_id" and isinstance(value, ObjectId):
            parsed["id"] = str(value)
        elif isinstance(value, ObjectId):
            parsed[key] = str(value)
        elif isinstance(value, datetime):
            parsed[key] = value.isoformat()
        else:
            parsed[key] = value

    return parsed
