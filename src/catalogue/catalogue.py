from .dataclass_main import PartInfo
from .errors import DupeIDError, InvalPartInfo, NoItem


class Catalogue:
    def __init__(self):
        self.ItemId = {}
        self.number = {}
        self.category = {}
        self.next = 0
        self.logs = []

    def category_check(self, category):
        if isinstance(category, str) != True or category.strip() == "":
            raise InvalPartInfo("Category must be a non-empty string")
        return category.strip().casefold()

    def storage(self, item, number):
        self.ItemId[item.ids] = item
        self.number[item.ids] = number
        key = self.category_check(item.category)
        self.category.setdefault(key, set()).add(item.ids)

    def deleting(self, ItemId):
        if ItemId not in self.ItemId:
            raise NoItem(f"Item {ItemId} was not found")

        item = self.ItemId.pop(ItemId)
        position = self.number.pop(ItemId)
        key = self.category_check(item.category)
        self.category[key].remove(ItemId)

        if not self.category[key]:
            del self.category[key]

        return item, position

    def adding(self, item):
        if isinstance(item, PartInfo) != True:
            raise InvalPartInfo("ERROR: Wrong type of the object, can't be added into database / It was created elsewhere and can't be catalogued / Invalid Data")

        if item.ids in self.ItemId:
            raise DupeIDError(
                f"ERROR: {item.ids}: an entry with such ID already exists"
            )

        position = self.next
        self.next += 1
        self.storage(item, position)
        self.logs.append(("add", item.ids))

    def getting(self, itemid):
        if itemid not in self.ItemId:
            raise NoItem(f"ERROR: {itemid}: An entry with such item doesnt exists or it can't be found")

        return self.ItemId[itemid]

    def removing(self, itemid):
        if itemid not in self.ItemId:
            raise NoItem(f"ERROR: {itemid} An entry with such item doesnt exists or it can't be found")

        item, number = self.deleting(itemid)
        self.logs.append(("removed", item, number))

    def CategorySearch(self, category):
        key = self.category_check(category)
        ids = self.category.get(key, set())
        IdsOutput = sorted(ids, key=lambda item_id: self.number[item_id])
        return tuple(self.ItemId[item_id] for item_id in IdsOutput)

    def NameSearch(self, request):
        if isinstance(request, str) != True or request.strip() == "":
            raise InvalPartInfo("ERROR: Search request should contain text and be STR type")

        request = request.strip().casefold()
        result = []

        for item in self:
            if request in item.name.casefold():
                result.append(item)

        return tuple(result)

    def __len__(self):
        return len(self.ItemId)

    def __iter__(self):
        IdsOutput = sorted(self.number, key=self.number.__getitem__)
        return iter(tuple(self.ItemId[i] for i in IdsOutput))

    def __contains__(self, request):
        return isinstance(request, str) and request in self.ItemId

    def undo(self):
        if not self.logs:
            return False

        action = self.logs.pop()

        if action[0] == "add":
            ItemIds = action[1]
            self.deleting(ItemIds)

        elif action[0] == "removed":
            item = action[1]
            number = action[2]

            self.storage(item, number)

        return True

