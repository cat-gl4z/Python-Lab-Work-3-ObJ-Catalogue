
# Aircraft Parts Catalogue

A small Python project for storing and managing aircraft parts.

The project was made as part of a Python laboratory assignment.

## Features

- Create and validate aircraft part records.
- Add, find and remove parts from the catalogue.
- Search parts by ID, category and name.
- Case-insensitive search.
- Store parts in insertion order.
- Prevent duplicate IDs.
- Undo the last add or remove operation.
- Use a read-only catalogue view.
- Save and load catalogue data in JSON format.
- Validate loaded data before changing the existing catalogue.

## Aircraft Part Model

Each part contains the following fields:

| Field | Description |
|---|---|
| `ids` | Unique part identifier |
| `name` | Part name |
| `category` | Part category |
| `year` | Manufacture year |
| `maker` | Manufacturer |
| `SerialNumb` | Part serial number |
| `condition` | Part condition from 0 to 100 |
| `misc` | Additional information |

## Installation

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project with development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

## Usage

### Create a catalogue

```python
from catalogue.catalogue import Catalogue
from catalogue.dataclass_main import PartInfo

catalog = Catalogue()

part = PartInfo(
    ids="PART-001",
    name="Turbine Blade",
    category="Engine",
    year=2024,
    maker="AeroTech",
    SerialNumb="AT-TB-204",
    condition=85,
    misc="Minor surface scratches"
)

catalog.adding(part)
```

### Search for parts

```python
# Find by ID
part = catalog.getting("PART-001")

# Find by category
engine_parts = catalog.CategorySearch("Engine")

# Find by name
turbine_parts = catalog.NameSearch("Turbine")
```

### Remove and undo

```python
catalog.removing("PART-001")

# Restore the last operation
catalog.undo()
```

### JSON storage

```python
from catalogue.storage import save, load

# Save catalogue
save(catalog, "aircraft_parts.json")

# Load catalogue
new_catalog = Catalogue()
load(new_catalog, "aircraft_parts.json")
```

### Read-only view

```python
from catalogue.views import View

view = View(catalog)

for part in view:
    print(part.name)
```

## Testing

Run all tests:

```powershell
python -m pytest -v
```

## Code Quality

Check the project with Ruff:

```powershell
ruff check .
```

## Project Structure

```text
Python_LabWork2_ObjCatalogue/
│
├── README.md
├── pyproject.toml
├── test1.py
│
├── src/
│   ├── catalogue/
│   │   ├── __init__.py
│   │   ├── dataclass_main.py
│   │   ├── catalogue.py
│   │   ├── errors.py
│   │   ├── storage.py
│   │   └── views.py
│   │
│   └── tests/
│       └── test_main.py
│
└── aircraft_parts.json
```

## Technologies

- Python
- Dataclasses
- JSON
- pathlib
- pytest
- Ruff
