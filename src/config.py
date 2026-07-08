from dotenv import load_dotenv
from urllib.parse import urlparse
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}

class Config:
    GLPI_URL: str = os.getenv("GLPI_URL", "")
    TIMEOUT: int = int(os.getenv("GLPI_TIMEOUT", "10"))
    VERIFY_SSL: bool = os.getenv("GLPI_VERIFY_SSL", "true").lower() == "true"

    def validate(self):
        if not self.GLPI_URL:
            raise ValueError("GLPI_URL manquant dans .env")
        parsed = urlparse(self.GLPI_URL)
        is_local = parsed.hostname in LOCAL_HOSTS
        if parsed.scheme != "https" and not (parsed.scheme == "http" and is_local):
            raise ValueError("GLPI_URL doit utiliser HTTPS (HTTP autorisé uniquement en local)")

config = Config()
config.validate()