import keyring
import getpass

SERVICE_NAME = "glpi-client"

class SecretManager:

    def store_secret(self, key: str, value: str) -> None:
        """Stocke un secret dans le trousseau OS."""
        keyring.set_password(SERVICE_NAME, key, value)
        print(f"Secret '{key}' sauvegardé dans le trousseau")

    def get_secret(self, key: str) -> str:
        """Récupère un secret, le demande de manière interactive si absent"""
        value = keyring.get_password(SERVICE_NAME,key)
        if not value:
            print(f"Secret '{key}' introuvable dans le trousseau")
            value = getpass.getpass(f"Entrez la valeur pour '{key}' : ")
            self.store_secret(key,value)
        return value

    def delete_secret(self, key: str) -> None:
        """Supprime un secret du trousseau"""
        keyring.delete_password(SERVICE_NAME, key)
        print(f"Secret '{key} supprimé")

secrets = SecretManager()