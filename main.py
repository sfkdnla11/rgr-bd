from src.config import DbConfig
from src.model.database import DatabaseConnection
from src.model.entities_model import TicketSystemModel
from src.view.console_view import ConsoleView
from src.controller.app_controller import AppController


def main():
    config = DbConfig()
    db = DatabaseConnection(config)
    model = TicketSystemModel(db)
    view = ConsoleView()
    controller = AppController(model, view)
    controller.run()


if __name__ == "__main__":
    main()
