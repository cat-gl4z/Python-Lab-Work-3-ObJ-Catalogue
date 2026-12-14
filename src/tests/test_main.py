import json

import pytest

from catalogue.catalogue import Catalogue
from catalogue.dataclass_main import PartInfo
from catalogue.errors import (
    BadVersionError,
    CorruptFileError,
    DupeIDError,
    InvalPartInfo,
    NoItem,
)
from catalogue.storage import load, save
from catalogue.views import View


# Create some test aircraft parts
@pytest.fixture
def sample_parts():
    part1 = PartInfo(
        ids="PART-001",
        name="Turbine Blade",
        category="Engine",
        year=2024,
        maker="AeroTech",
        SerialNumb="AT-TB-204",
        condition=85,
        misc="Minor surface scratches"
    )

    part2 = PartInfo(
        ids="PART-002",
        name="Landing Gear",
        category="Chassis",
        year=2023,
        maker="SkyWorks",
        SerialNumb="SW-LG-101",
        condition=92,
        misc="Last inspection: 2026"
    )

    part3 = PartInfo(
        ids="PART-003",
        name="Fuel Pump",
        category="Engine",
        year=2022,
        maker="AeroTech",
        SerialNumb="AT-FP-305",
        condition=76,
        misc=""
    )

    return part1, part2, part3


# Create a catalog with three parts
@pytest.fixture
def catalog(sample_parts):
    test_catalog = Catalogue()

    for part in sample_parts:
        test_catalog.adding(part)

    return test_catalog


# 1. Check valid part creation
def test_valid_part(sample_parts):
    part = sample_parts[0]

    assert part.ids == "PART-001"
    assert part.condition == 85


# 2. Check invalid part creation
def test_invalid_part():
    with pytest.raises(InvalPartInfo):
        PartInfo(
            ids="PART-004",
            name="Broken Part",
            category="Engine",
            year=2024,
            maker="AeroTech",
            SerialNumb="AT-404",
            condition=101,
            misc=""
        )


# 3. Check adding and getting an item
def test_add_and_get(catalog):
    assert len(catalog) == 3
    assert catalog.getting("PART-001").name == "Turbine Blade"


# 4. Check duplicate ID
def test_duplicate_id(catalog, sample_parts):
    with pytest.raises(DupeIDError):
        catalog.adding(sample_parts[0])


# 5. Check removing and missing item
def test_removing_item(catalog):
    catalog.removing("PART-002")

    assert len(catalog) == 2
    assert "PART-002" not in catalog

    with pytest.raises(NoItem):
        catalog.getting("PART-002")


# 6. Check category search
def test_category_search(catalog):
    result = catalog.CategorySearch("ENGINE")

    assert len(result) == 2
    assert result[0].ids == "PART-001"
    assert result[1].ids == "PART-003"


# 7. Check case-insensitive name search
def test_name_search(catalog):
    result = catalog.NameSearch("tUrBiNe")

    assert len(result) == 1
    assert result[0].name == "Turbine Blade"


# 8. Check iteration order
def test_iteration_order(catalog):
    result = [part.ids for part in catalog]

    assert result == [
        "PART-001",
        "PART-002",
        "PART-003"
    ]


# 9. Check undo of adding
def test_undo_add(catalog):
    catalog.undo()

    assert len(catalog) == 2
    assert "PART-003" not in catalog


# 10. Check undo of removing
def test_undo_remove(catalog):
    catalog.removing("PART-002")
    catalog.undo()

    result = [part.ids for part in catalog]

    assert result == [
        "PART-001",
        "PART-002",
        "PART-003"
    ]


# 11. Check category index after removal and undo
def test_category_index(catalog):
    catalog.removing("PART-002")

    assert catalog.CategorySearch("Chassis") == ()

    catalog.undo()

    result = catalog.CategorySearch("Chassis")

    assert len(result) == 1
    assert result[0].ids == "PART-002"


# 12. Check read-only view
def test_catalog_view(catalog):
    view = View(catalog)

    assert len(view) == 3
    assert "PART-001" in view
    assert not hasattr(view, "adding")
    assert not hasattr(view, "removing")

    # Changing a returned copy must not affect the original item
    part = view.getting("PART-001")
    part.condition = 0

    assert catalog.getting("PART-001").condition == 85


# 13. Check JSON round trip
def test_json_round_trip(catalog, tmp_path):
    file_path = tmp_path / "catalog.json"

    save(catalog, file_path)

    new_catalog = Catalogue()
    load(new_catalog, file_path)

    original = [part for part in catalog]
    loaded = [part for part in new_catalog]

    assert loaded == original
    assert len(new_catalog) == 3
    assert new_catalog.getting("PART-001").misc == "Minor surface scratches"


# 14. Check corrupted JSON and unsupported version
def test_invalid_json_files(catalog, tmp_path):
    broken_file = tmp_path / "broken.json"
    broken_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(CorruptFileError):
        load(catalog, broken_file)

    unknown_file = tmp_path / "unknown.json"

    unknown_file.write_text(
        json.dumps({
            "format_version": 999,
            "items": []
        }),
        encoding="utf-8"
    )

    with pytest.raises(BadVersionError):
        load(catalog, unknown_file)


# 15. Check that failed loading does not change the catalog
def test_no_partial_changes(catalog, tmp_path):
    file_path = tmp_path / "bad_items.json"

    data = {
        "format_version": 2,
        "items": [
            {
                "ids": "NEW-001",
                "name": "New Turbine Blade",
                "category": "Engine",
                "year": 2024,
                "maker": "AeroTech",
                "SerialNumb": "NEW-001",
                "condition": 80,
                "misc": ""
            },
            {
                "ids": "NEW-002",
                "name": "Broken Part",
                "category": "",
                "year": 2024,
                "maker": "AeroTech",
                "SerialNumb": "NEW-002",
                "condition": 80,
                "misc": ""
            }
        ]
    }

    file_path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    with pytest.raises(CorruptFileError):
        load(catalog, file_path)

    # Original catalog must remain unchanged
    result = [part.ids for part in catalog]

    assert result == [
        "PART-001",
        "PART-002",
        "PART-003"
    ]

    assert len(catalog) == 3
