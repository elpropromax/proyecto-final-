from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QPushButton, QLabel, 
                             QHeaderView, QMessageBox, QLineEdit, QGridLayout, QFrame)
from PyQt5.QtCore import Qt
from models.transaction import Transaction
from ui.add_transaction_dialog import AddTransactionDialog
from ui.charts_window import ChartsWindow


class MainWindow(QMainWindow):
    def __init__(self, finance_manager):
        super().__init__()
        self.finance_manager = finance_manager
        self.setWindowTitle("Personal Finance Tracker")
        self.setMinimumSize(1000, 650)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        layout.setSpacing(10)

        self.build_exchange_panel(layout)
        self.build_balance_panel(layout)
        self.build_table(layout)
        self.build_buttons(layout)

        central_widget.setLayout(layout)
        self.populate_table()

    def build_exchange_panel(self, parent_layout):
        exchange_frame = QFrame()
        exchange_frame.setStyleSheet("background-color: #f8f8f8; border-radius: 8px; padding: 5px;")
        exchange_layout = QHBoxLayout()
        exchange_layout.setContentsMargins(10, 8, 10, 8)

        title = QLabel("Tasas de cambio (1 USD = ?):")
        title.setStyleSheet("font-weight: bold; color: #555;")
        exchange_layout.addWidget(title)

        self.usd_rate = self._create_rate_input("USD", "7500", exchange_layout)
        self.eur_rate = self._create_rate_input("EUR", "8200", exchange_layout)
        self.ars_rate = self._create_rate_input("ARS", "8", exchange_layout)
        self.brl_rate = self._create_rate_input("BRL", "1450", exchange_layout)

        save_btn = QPushButton("Actualizar")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #14a37f;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #11916f; }
        """)
        save_btn.clicked.connect(self.update_exchange_rates)
        exchange_layout.addWidget(save_btn)
        exchange_layout.addStretch()

        exchange_frame.setLayout(exchange_layout)
        parent_layout.addWidget(exchange_frame)

    def _create_rate_input(self, currency, default, layout):
        label = QLabel(f"{currency}:")
        label.setStyleSheet("color: #666;")
        input_field = QLineEdit(default)
        input_field.setFixedWidth(80)
        input_field.setStyleSheet("padding: 4px; border: 1px solid #ddd; border-radius: 4px;")
        layout.addWidget(label)
        layout.addWidget(input_field)
        return input_field

    def update_exchange_rates(self):
        try:
            self.finance_manager.set_exchange_rate("USD", float(self.usd_rate.text()) if self.usd_rate.text() else 1)
            self.finance_manager.set_exchange_rate("EUR", float(self.eur_rate.text()) if self.eur_rate.text() else 1)
            self.finance_manager.set_exchange_rate("ARS", float(self.ars_rate.text()) if self.ars_rate.text() else 1)
            self.finance_manager.set_exchange_rate("BRL", float(self.brl_rate.text()) if self.brl_rate.text() else 1)
            self.populate_table()
            self.update_balance_display()
            QMessageBox.information(self, "Éxito", "Tasas actualizadas correctamente")
        except ValueError:
            QMessageBox.warning(self, "Error", "Ingrese valores numéricos válidos")

    def build_balance_panel(self, parent_layout):
        self.balance_label = QLabel()
        self.balance_label.setAlignment(Qt.AlignCenter)
        self.update_balance_display()
        parent_layout.addWidget(self.balance_label)

    def build_table(self, parent_layout):
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Tipo", "Monto", "Moneda", "Categoría", "Fecha", "Descripción"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.ExtendedSelection)
        parent_layout.addWidget(self.table)

    def build_buttons(self, parent_layout):
        buttons_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Agregar Transacción")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #14a37f;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #11916f; }
        """)
        add_btn.clicked.connect(self.add_transaction)
        buttons_layout.addWidget(add_btn)

        delete_btn = QPushButton("🗑️ Eliminar Seleccionada(s)")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #c0392b; }
        """)
        delete_btn.clicked.connect(self.delete_selected)
        buttons_layout.addWidget(delete_btn)

        charts_btn = QPushButton("📊 Ver Gráficos")
        charts_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a4de0;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #4a3cd0; }
        """)
        charts_btn.clicked.connect(self.show_charts)
        buttons_layout.addWidget(charts_btn)

        summary_btn = QPushButton("📋 Resumen Final")
        summary_btn.setStyleSheet("""
            QPushButton {
                background-color: #b6a1ff;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #a691ef; }
        """)
        summary_btn.clicked.connect(self.show_summary)
        buttons_layout.addWidget(summary_btn)

        buttons_layout.addStretch()
        parent_layout.addLayout(buttons_layout)

    def populate_table(self):
        self.table.setRowCount(0)
        for transaction in self.finance_manager.transactions:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            type_item = QTableWidgetItem("Ingreso" if transaction.type == "income" else "Gasto")
            type_item.setForeground(Qt.green if transaction.type == "income" else Qt.red)
            self.table.setItem(row, 0, type_item)
            
            amount_pyg = self.finance_manager.convert_to_pyg(transaction.amount, transaction.currency)
            self.table.setItem(row, 1, QTableWidgetItem(f"₲ {amount_pyg:,.0f}"))
            
            currency_symbols = {"PYG": "₲", "USD": "$", "EUR": "€", "ARS": "$ARS", "BRL": "R$"}
            self.table.setItem(row, 2, QTableWidgetItem(f"{currency_symbols.get(transaction.currency, '₲')} {transaction.amount:,.2f}"))
            
            self.table.setItem(row, 3, QTableWidgetItem(transaction.category))
            self.table.setItem(row, 4, QTableWidgetItem(transaction.date))
            self.table.setItem(row, 5, QTableWidgetItem(transaction.description))

    def update_balance_display(self):
        balance = self.finance_manager.get_balance(in_pyg=True)
        total_income = self.finance_manager.get_total_income(in_pyg=True)
        total_expenses = self.finance_manager.get_total_expenses(in_pyg=True)
        
        html = f"""
        <div style="padding: 12px; background-color: #f5f5f5; border-radius: 8px;">
            <table width="100%" style="font-size: 14px;">
                <tr>
                    <td align="center"><b>Ingresos:</b> <span style="color: #27ae60;">₲ {total_income:,.0f}</span></td>
                    <td align="center"><b>Gastos:</b> <span style="color: #e74c3c;">₲ {total_expenses:,.0f}</span></td>
                    <td align="center"><b>Balance:</b> <span style="color: {'#27ae60' if balance >= 0 else '#e74c3c'}; font-size: 20px; font-weight: bold;">₲ {balance:,.0f}</span></td>
                </tr>
            </table>
        </div>
        """
        self.balance_label.setText(html)

    def add_transaction(self):
        dialog = AddTransactionDialog(self)
        if dialog.exec_():
            if dialog.validate():
                data = dialog.get_transaction_data()
                transaction = Transaction(
                    type=data["type"],
                    amount=data["amount"],
                    category=data["category"],
                    date=data["date"],
                    description=data["description"],
                    currency=data["currency"]
                )
                self.finance_manager.add_transaction(transaction)
                self.populate_table()
                self.update_balance_display()

    def delete_selected(self):
        selected_rows = set(item.row() for item in self.table.selectedIndexes())
        if not selected_rows:
            QMessageBox.warning(self, "Advertencia", "Seleccione al menos una fila para eliminar")
            return
        
        reply = QMessageBox.question(
            self, "Confirmar", 
            f"¿Eliminar {len(selected_rows)} transacción(es)?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            for row in sorted(selected_rows, reverse=True):
                self.finance_manager.remove_transaction(row)
            self.populate_table()
            self.update_balance_display()

    def show_charts(self):
        if not self.finance_manager.transactions:
            QMessageBox.information(self, "Info", "No hay transacciones para mostrar")
            return
        charts_window = ChartsWindow(self.finance_manager, self)
        charts_window.exec_()

    def show_summary(self):
        balance = self.finance_manager.get_balance(in_pyg=True)
        total_income = self.finance_manager.get_total_income(in_pyg=True)
        total_expenses = self.finance_manager.get_total_expenses(in_pyg=True)
        
        usd_rate = float(self.usd_rate.text()) if self.usd_rate.text() else 7500
        eur_rate = float(self.eur_rate.text()) if self.eur_rate.text() else 8200
        ars_rate = float(self.ars_rate.text()) if self.ars_rate.text() else 8
        brl_rate = float(self.brl_rate.text()) if self.brl_rate.text() else 1450
        
        usd_bal = balance / usd_rate if usd_rate > 0 else 0
        eur_bal = balance / eur_rate if eur_rate > 0 else 0
        ars_bal = balance / ars_rate if ars_rate > 0 else 0
        brl_bal = balance / brl_rate if brl_rate > 0 else 0
        
        self.finance_manager.set_exchange_rate("USD", usd_rate)
        self.finance_manager.set_exchange_rate("EUR", eur_rate)
        self.finance_manager.set_exchange_rate("ARS", ars_rate)
        self.finance_manager.set_exchange_rate("BRL", brl_rate)
        
        msg = f"""📊 RESUMEN FINAL

💰 INGRESOS TOTALES: ₲ {total_income:,.0f}

💸 EGRESOS TOTALES: ₲ {total_expenses:,.0f}

📈 BALANCE: ₲ {balance:,.0f}

--- Equivalencias ---
(1 USD = {usd_rate} ₲)
🇺🇸 USD: $ {usd_bal:,.2f}

(1 EUR = {eur_rate} ₲)
🇪🇺 EUR: € {eur_bal:,.2f}

(1 ARS = {ars_rate} ₲)
🇦🇷 ARS: $ {ars_bal:,.2f}

(1 BRL = {brl_rate} ₲)
🇧🇷 BRL: R$ {brl_bal:,.2f}
"""
        QMessageBox.information(self, "Resumen Final", msg)