# repositories/peripheral.py
from src.repositories.base import BaseRepository

HEADSET_TYPE_HINT = "casque"


class PeripheralRepository(BaseRepository):
    itemtype = "Peripheral"

    def search_by_name(self, value: str) -> dict:
        return self.search([{"field": 1, "searchtype": "contains", "value": value}])

    def search_by_type(self, type_name: str) -> dict:
        """field 4 = type de périphérique"""
        return self.search([{"field": 4, "searchtype": "contains", "value": type_name}])

    def list_headsets(self) -> list[dict]:
        """Liste les périphériques dont le type (PeripheralType) contient 'casque'."""
        types = self._client.get_items("PeripheralType", 0, 500)
        headset_type_ids = {
            t["id"] for t in types
            if HEADSET_TYPE_HINT in (t.get("name") or "").lower()
        }
        if not headset_type_ids:
            return []
        return [
            p for p in self.list_all()
            if p.get("peripheraltypes_id") in headset_type_ids
        ]

    def list_assignable(self) -> list[dict]:
        return self.list_headsets()