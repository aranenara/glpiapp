# repositories/computer.py
from src.repositories.base import BaseRepository

class ComputerRepository(BaseRepository):
    itemtype = "Computer"

    def search_by_name(self, value: str) -> dict:
        """Postman : criteria[0][field]=1&searchtype=contains"""
        return self.search([{"field": 1, "searchtype": "contains", "value": value}])

    def get_with_details(self, item_id: int) -> dict:
        return self.get(item_id, with_softwares=True,
                        with_networkports=True, with_connections=True)