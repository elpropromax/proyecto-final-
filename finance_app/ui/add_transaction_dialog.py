from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit, QDateEdit, QPushButton, QFormLayout
from PyQt5.QtCore import QDate


class AddTransactionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Agregar Transacción")
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        form_layout = QFormLayout()

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Ingreso", "Gasto"])
        form_layout.addRow("Tipo:", self.type_combo)

        amount_layout = QHBoxLayout()
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        amount_layout.addWidget(self.amount_input)

        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["₲ Guaraní", "$ Dólar", "€ Euro", "$ ARS", "R$ Real"])
        amount_layout.addWidget(self.currency_combo)
        form_layout.addRow("Monto:", amount_layout)

        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.addItems([
            "Salario", "Inversión", "Regalo", "Otro Ingreso",
            "Comida", "Transporte", "Vivienda", "Servicios", 
            "Entretenimiento", "Salud", "Otro Gasto"
        ])
        form_layout.addRow("Categoría:", self.category_combo)

        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        form_layout.addRow("Fecha:", self.date_input)

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Descripción opcional")
        form_layout.addRow("Descripción:", self.description_input)

        layout.addLayout(form_layout)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: red;")
        layout.addWidget(self.error_label)

        buttons_layout = QHBoxLayout()
        save_btn = QPushButton("Guardar")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    def get_transaction_data(self):
        currency_map = {
            "₲ Guaraní": "PYG",
            "$ Dólar": "USD",
            "€ Euro": "EUR",
            "$ ARS": "ARS",
            "R$ Real": "BRL"
        }
        return {
            "type": "income" if self.type_combo.currentText() == "Ingreso" else "expense",
            "amount": float(self.amount_input.text()) if self.amount_input.text() else 0,
            "category": self.category_combo.currentText(),
            "date": self.date_input.date().toString("yyyy-MM-dd"),
            "description": self.description_input.text(),
            "currency": currency_map.get(self.currency_combo.currentText(), "PYG")
        }

    def validate(self):
        if not self.amount_input.text():
            self.error_label.setText("El monto es requerido")
            return False
        try:
            amount = float(self.amount_input.text())
            if amount <= 0:
                self.error_label.setText("El monto debe ser mayor a 0")
                return False
        except ValueError:
            self.error_label.setText("Monto inválido")
            return False
        self.error_label.setText("")
        return True