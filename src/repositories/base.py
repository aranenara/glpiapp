from __future__ import annotations

from src.glpi_client import GLPIClient


class BaseRepository:
    itemtype: str = ""

    def __init__(self, client: GLPIClient):
        self._client = client

    def get(self, item_id: int, **options) -> dict:
        """GET /{{itemtype}}/{{id}}"""
        return self._client.get_item(self.itemtype, item_id, **options)

    def list(self, start: int = 0, limit: int = 50) -> list[dict]:
        """GET /{{itemtype}}"""
        return self._client.get_items(self.itemtype, start, limit)

    def list_all(self, page_size: int = 100, hard_cap: int = 5000) -> list[dict]:
        """Récupère tout le parc en paginant sur /{{itemtype}} par tranches de page_size."""
        items: list[dict] = []
        start = 0
        while start < hard_cap:
            batch = self._client.get_items(self.itemtype, start, page_size)
            if not batch:
                break
            items.extend(batch)
            if len(batch) < page_size:
                break
            start += page_size
        return items

    def list_assignable(self) -> list[dict]:
        """Liste du matériel à afficher/attribuer pour cette catégorie."""
        return self.list_all()

    def assign_to_user(self, item_id: int, user_id: int) -> bool:
        """Attribue le matériel à un utilisateur (dotation)."""
        return self.update(item_id, {"users_id": user_id})

    def unassign(self, item_id: int) -> bool:
        """Retire l'utilisateur assigné au matériel (restitution)."""
        return self.update(item_id, {"users_id": 0})

    def replace(self, old_item_id: int, new_item_id: int, user_id: int) -> bool:
        """Change de matériel : restitue l'ancien puis attribue le nouveau au même utilisateur."""
        self.unassign(old_item_id)
        return self.assign_to_user(new_item_id, user_id)

    def search(self, criteria: list[dict],
               forced_display: list[int] | None = None) -> dict:
        """GET /search/{{itemtype}}?criteria[...]"""
        return self._client.search(self.itemtype, criteria, forced_display)

    def create(self, fields: dict) -> dict:
        """POST /{{itemtype}}"""
        return self._client.create_item(self.itemtype, fields)

    def update(self, item_id: int, fields: dict) -> bool:
        """PUT /{{itemtype}}/{{id}}"""
        return self._client.update_item(self.itemtype, item_id, fields)

    def delete(self, item_id: int, purge: bool = False) -> bool:
        """DELETE /{{itemtype}}/{{id}}"""
        return self._client.delete_item(self.itemtype, item_id, purge)