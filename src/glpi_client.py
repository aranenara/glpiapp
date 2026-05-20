import requests
import logging
from typing import Any
from config import config
from secret_manager import secrets

# logger qui divulgue jamais les tokens

logger = logging.getLogger(__name__)

class GLPIClient:
    def __init__(self):
        self._session_token:str | None = None
        self._http = requests.Session()
        self._http.verify = config.VERIFY_SSL #SSL toujours activé

    def _headers(self,with_session: bool = True) -> dict:               #création dictionnaire pour headers
        h = {
            "Content-Type": "application/json",                         
            "App-Token": secrets.get_secret("app-token"),               #chercher le headers dans le trousseau de clée OS, non dans le code
        }
        if with_session and self._session_token:
            h["Session-Token"] = self._session_token
            return h
        
        def _handle_response(self, response: requests.Response) -> Any:
            """Gestion centralisée des erreurs HTTP"""
            try:
                response.raise_for_status()
            except requests.HTTPError:
                #essayer d'extraire le message d'erreur GLPI
                try:
                    error = response.json()
                    msg = error[1] if isinstance(error,list) else str(error)
                except Exception:
                    msg = response.text
                raise GLPIError(response.status_code, msg)
            
            #si 204 No Content(DELETE) = pas de body

            if response.status_code == 204:
                return None
            
            return response.json





