import json
from dataclasses import asdict
from pathlib import Path

from .catalogue import Catalogue
from .dataclass_main import PartInfo
from .errors import BadVersionError, CorruptFileError, DupeIDError, InvalPartInfo

Version = 2


def save(catalog, filename):
    data = {
        "format_version": Version,
        "items": [asdict(item) for item in catalog]
    }
    path = Path(filename)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )

        file.write("\n")


def load(catalog, filename):
    path = Path(filename)

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as err:
        raise CorruptFileError(f"Cannot read JSON file: {err}") from err

    if not isinstance(data, dict):
        raise CorruptFileError("JSON document must be an object")

    version = data.get("format_version")

    if type(version) is not int:
        raise CorruptFileError("Missing or invalid format_version")

    if version != Version:
        raise BadVersionError(f"Unsupported format version: {version}")

    items = data.get("items")

    if not isinstance(items, list):
        raise CorruptFileError("Items must be a list")

    for item in items:
        if not isinstance(item, dict):
            raise CorruptFileError("Every item must be an object")

    temporary = Catalogue()

    for number, item_data in enumerate(data["items"], start=1):
        try:
            item = PartInfo(**item_data)
            temporary.adding(item)

        except (TypeError, InvalPartInfo, DupeIDError) as err:
            raise CorruptFileError(f"Invalid item on position {number}: {err}") from err

    catalog.ItemId = temporary.ItemId
    catalog.number = temporary.number
    catalog.category = temporary.category
    catalog.next = temporary.next
    catalog.logs = []

    return catalog
