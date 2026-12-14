class CatalogueError(Exception):
     """This error shows up for default basic errors"""

class InvalPartInfo(CatalogueError):
    """This error shows up for when aircraft part's information is wrong"""

class DupeIDError(CatalogueError):
    """This error shows up when item is duplicate"""

class NoItem(CatalogueError):
    """This error shows up when requested item doesn't exist"""

class UnsupportedJSON(CatalogueError):
    """This error shows up when JSON version us wrong/unsupported"""

class CorruptFileError(CatalogueError):
    """This error shows up for when file is corrupted"""

class BadVersionError(Exception):
    """This error shows up for when JSON version is unsupported"""

