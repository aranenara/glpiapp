from src.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    itemtype = "User"

    @staticmethod
    def display_name(user: dict) -> str:
        firstname = (user.get("firstname") or "").strip()
        realname = (user.get("realname") or "").strip()
        login = (user.get("name") or "").strip()
        full = f"{firstname} {realname}".strip()
        if full and login:
            return f"{full} ({login})"
        return full or login or f"#{user.get('id')}"
