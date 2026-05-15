from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from bigpool.repositories.database import Database
from bigpool.repositories.migrations import migrate
from bigpool.utils.paths import get_database_path
from bigpool.views.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)

    db_path = get_database_path()
    db = Database(db_path)
    migrate(db)

    window = MainWindow(db)
    window.show()

    return app.exec()

