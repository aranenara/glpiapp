from src.repositories.base import BaseRepository

class PhoneRepository(BaseRepository):
    itemtype = "Phone"

    def search_by_name(self, value: str) -> dict:
        return self.search([{"field": 1, "searchtype": "contains", "value": value}])