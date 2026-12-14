from copy import copy

from .catalogue import Catalogue


class View:
    def __init__(self, catalog):
        if not isinstance(catalog, Catalogue):
            raise TypeError("Expected a Catalogue object")
        self._catalog = catalog

    def getting(self, itemid):
        return copy(self._catalog.getting(itemid))

    def CategorySearch(self, category):
        result = self._catalog.CategorySearch(category)
        return tuple(copy(item) for item in result)

    def NameSearch(self, request):
        result = self._catalog.NameSearch(request)
        return tuple(copy(item) for item in result)

    def __len__(self):
        return len(self._catalog)

    def __iter__(self):
        return iter(tuple(copy(item) for item in self._catalog))

    def __contains__(self, itemid):
        return itemid in self._catalog
