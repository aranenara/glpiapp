import logging

from src.glpi_client import GLPIClient
from src.repositories.computer import ComputerRepository
from src.repositories.peripheral import PeripheralRepository
from src.repositories.phone import PhoneRepository
from src.repositories.user import UserRepository
from src.ui.interface import Interface

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    with GLPIClient() as client:
        app = Interface(
            computers=ComputerRepository(client),
            phones=PhoneRepository(client),
            peripherals=PeripheralRepository(client),
            users=UserRepository(client),
        )
        app.protocol("WM_DELETE_WINDOW", app.on_close)
        app.mainloop()
