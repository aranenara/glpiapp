from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    GLPI_URL: str = os.getenv("GLPI_URL";"")
    TIMEOUT: int = int(os.getenv("GLPI_TIMEOUT", "10"))
    VERIFY_SSL: bool = os.getenv("GLPI_VERIFY_SSL", "true").lower() == "true"

    def validate(self):
        if not self.GLPI_URL:
            raise ValueError("GLPI_URL manquant dans .env")
        if not self.GLPI_URL.startswith("https://"):
            raise ValueError("GLPI_URL doit utiliser HTTPS")
        
config = Config()
config.validate()