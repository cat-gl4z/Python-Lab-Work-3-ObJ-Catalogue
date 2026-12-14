from dataclasses import dataclass

from .errors import InvalPartInfo


@dataclass
class PartInfo:
    ids: str
    name: str
    category: str
    year: int
    maker: str
    SerialNumb: str
    condition: int
    misc: str = ""

    def __post_init__(self):
        fields = {
            "id": self.ids,
            "name": self.name,
            "category": self.category,
            "maker": self.maker,
            "SerialNumb": self.SerialNumb,
            "misc": self.misc
        }

        for field, info in fields.items():
            if field != "misc":
                if isinstance(info, str) != True or info.strip() == "":
                    raise InvalPartInfo(
                        f"ERROR: Field {field} shall be not empty!"
                    )

        if type(self.year) != int:
            raise InvalPartInfo("ERROR: Year must be put in as an integer")

        if 1903 > self.year:
            raise InvalPartInfo("ERROR: Incorrect year of manufacturing")

        if type(self.condition) != int:
            raise InvalPartInfo("ERROR: Condition of a part must be written as an integer(0 - 100)")

        if not 0 <= self.condition <= 100:
            raise InvalPartInfo("ERROR: Condition of a part must be written from 0 to 100")
