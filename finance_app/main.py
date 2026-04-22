import sys
import os
from PyQt5.QtWidgets import QApplication
from utils.file_handler import FileHandler
from services.finance_manager import FinanceManager
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "data.json")

    file_handler = FileHandler(data_path)
    finance_manager = FinanceManager(file_handler)

    window = MainWindow(finance_manager)
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()