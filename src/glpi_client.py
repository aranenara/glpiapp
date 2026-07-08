import base64
import requests
import logging
from typing import Any
from src.config import config
from src.secret_manager import secrets

logger = logging.getLogger(__name__)


class GLPIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(f"[HTTP {status_code}] {message}")


class GLPIClient:

    def __init__(self):
        self._session_token: str | None = None
        self._http = requests.Session()
        self._http.verify = config.VERIFY_SSL

    def _headers(self, with_session: bool = True) -> dict:
        h = {
            "Content-Type": "application/json",
            "App-Token": secrets.get_secret("app_token"),
        }
        if with_session and self._session_token:
            h["Session-Token"] = self._session_token
        return h

    def _basic_auth(self) -> str:
        """
        Construit le header Basic Auth depuis login:password.
        Correspond à 'Basic {{basic_auth}}' dans la collection Postman.
        """
        login    = secrets.get_secret("glpi_login")
        password = secrets.get_secret("glpi_password")
        raw      = f"{login}:{password}"
        encoded  = base64.b64encode(raw.encode()).decode()
        return f"Basic {encoded}"

    def _handle_response(self, response: requests.Response) -> Any:
        try:
            response.raise_for_status()
        except requests.HTTPError:
            try:
                error = response.json()
                msg = error[1] if isinstance(error, list) else str(error)
            except Exception:
                msg = response.text
            raise GLPIError(response.status_code, msg)

        if response.status_code == 204:
            return None
        return response.json()

    # ── Session ───────────────────────────────────────────────────

    def init_session(self) -> None:
        """
        POST Postman : GET /initSession
        Header      : Authorization: Basic {{basic_auth}}
        """
        headers = self._headers(with_session=False)
        headers["Authorization"] = self._basic_auth()

        response = self._http.get(
            f"{config.GLPI_URL}/initSession",
            headers=headers,
            timeout=config.TIMEOUT,
        )
        self._session_token = self._handle_response(response)["session_token"]
        logger.info("Session GLPI ouverte.")

    def kill_session(self) -> None:
        """
        Postman : GET /killSession
        Header  : Session-Token
        """
        if not self._session_token:
            return
        self._http.get(
            f"{config.GLPI_URL}/killSession",
            headers=self._headers(),
            timeout=config.TIMEOUT,
        )
        self._session_token = None
        logger.info("Session GLPI fermée.")

    def __enter__(self):
        self.init_session()
        return self

    def __exit__(self, *args):
        self.kill_session()

    # ── CRUD brut ─────────────────────────────────────────────────

    def get_item(self, itemtype: str, item_id: int, **options) -> dict:
        """Postman : GET /{{itemtype}}/{{id}}"""
        response = self._http.get(
            f"{config.GLPI_URL}/{itemtype}/{item_id}",
            headers=self._headers(),
            params=options,
            timeout=config.TIMEOUT,
        )
        return self._handle_response(response)

    def get_items(self, itemtype: str, start: int = 0, limit: int = 50) -> list[dict]:
        """Postman : GET /{{itemtype}}"""
        response = self._http.get(
            f"{config.GLPI_URL}/{itemtype}",
            headers=self._headers(),
            params={"range": f"{start}-{start + limit - 1}"},
            timeout=config.TIMEOUT,
        )
        if response.status_code == 206:
            return response.json()
        return self._handle_response(response)

    def search(self, itemtype: str, criteria: list[dict],
               forced_display: list[int] | None = None,
               start: int = 0, limit: int = 50) -> dict:
        """
        Postman : GET /search/{{itemtype}}
        Params  : criteria[0][field], criteria[0][searchtype], criteria[0][value]

        Exemple de criteria :
        [
          {"field": 1, "searchtype": "contains", "value": "srv"},
          {"field": 5, "searchtype": "equals",   "value": "2"},
        ]

        Les field IDs viennent de GET /apirest.php/listSearchOptions/Computer
        Les plus courants :
          1  → name
          2  → entity
          5  → user
          31 → serial
          40 → model
        """
        params = {"range": f"{start}-{start + limit - 1}"}

        # Construit criteria[0][field]=1&criteria[0][searchtype]=contains...
        for i, criterion in enumerate(criteria):
            for key, value in criterion.items():
                params[f"criteria[{i}][{key}]"] = value

        if forced_display:
            for i, field_id in enumerate(forced_display):
                params[f"forcedisplay[{i}]"] = field_id

        response = self._http.get(
            f"{config.GLPI_URL}/search/{itemtype}",
            headers=self._headers(),
            params=params,
            timeout=config.TIMEOUT,
        )
        if response.status_code == 206:
            return response.json()
        return self._handle_response(response)

    def create_item(self, itemtype: str, fields: dict) -> dict:
        """
        Postman : POST /{{itemtype}}
        Body    : {"input": {...}}
        """
        response = self._http.post(
            f"{config.GLPI_URL}/{itemtype}",
            headers=self._headers(),
            json={"input": fields},
            timeout=config.TIMEOUT,
        )
        return self._handle_response(response)

    def update_item(self, itemtype: str, item_id: int, fields: dict) -> bool:
        """
        Postman : PUT /{{itemtype}}/{{id}}
        Body    : {"input": {"name": "Updated Computer"}}
        """
        response = self._http.put(
            f"{config.GLPI_URL}/{itemtype}/{item_id}",
            headers=self._headers(),
            json={"input": fields},
            timeout=config.TIMEOUT,
        )
        result = self._handle_response(response)
        return result[0].get(str(item_id), False) if result else False

    def delete_item(self, itemtype: str, item_id: int, purge: bool = False) -> bool:
        """
        Postman : DELETE /{{itemtype}}/{{id}}
        purge=False → corbeille / purge=True → suppression définitive
        """
        response = self._http.delete(
            f"{config.GLPI_URL}/{itemtype}/{item_id}",
            headers=self._headers(),
            params={"force_purge": int(purge)},
            timeout=config.TIMEOUT,
        )
        return self._handle_response(response) is None