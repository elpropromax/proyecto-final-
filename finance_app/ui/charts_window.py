from datetime import datetime

from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter


class ChartsWindow(QDialog):
    def __init__(self, finance_manager, parent=None):
        super().__init__(parent)
        self.finance_manager = finance_manager
        self.setWindowTitle("Panel de Gráficos")
        self.setMinimumSize(1200, 760)
        self.setStyleSheet(
            """
            QDialog {
                background-color: #f4f1ee;
            }
            QLabel#titleLabel {
                color: #222222;
                font-size: 26px;
                font-weight: 700;
            }
            QLabel#subtitleLabel {
                color: #8a8a8a;
                font-size: 12px;
            }
            QFrame[card="true"] {
                background-color: #fbfaf8;
                border: 1px solid #ede7df;
                border-radius: 24px;
            }
            QLabel[cardTitle="true"] {
                color: #1d1d1d;
                font-size: 15px;
                font-weight: 700;
            }
            QLabel[metric="label"] {
                color: #848484;
                font-size: 12px;
            }
            QLabel[metric="value"] {
                color: #1f1f1f;
                font-size: 20px;
                font-weight: 700;
            }
            QComboBox {
                background-color: white;
                border: 1px solid #e7e2db;
                border-radius: 10px;
                padding: 6px 10px;
                min-width: 170px;
            }
            QPushButton {
                background-color: #14a37f;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 18px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #11916f;
            }
            """
        )
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        header_layout = QVBoxLayout()
        title = QLabel("Visual financiero")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Resumen mensual, categorías y balance acumulado")
        subtitle.setObjectName("subtitleLabel")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        layout.addLayout(header_layout)

        dashboard_layout = QGridLayout()
        dashboard_layout.setHorizontalSpacing(18)
        dashboard_layout.setVerticalSpacing(18)

        monthly_card, self.monthly_canvas = self._build_chart_card("Resumen mensual")
        breakdown_card, self.breakdown_canvas = self._build_chart_card("Desglose")
        summary_card = self._build_summary_card()

        dashboard_layout.addWidget(monthly_card, 0, 0, 2, 2)
        dashboard_layout.addWidget(breakdown_card, 0, 2)
        dashboard_layout.addWidget(summary_card, 1, 2)
        dashboard_layout.setColumnStretch(0, 2)
        dashboard_layout.setColumnStretch(1, 2)
        dashboard_layout.setColumnStretch(2, 2)
        dashboard_layout.setRowStretch(0, 3)
        dashboard_layout.setRowStretch(1, 2)

        layout.addLayout(dashboard_layout)

        footer_layout = QHBoxLayout()
        footer_layout.addStretch()
        close_btn = QPushButton("Cerrar")
        close_btn.clicked.connect(self.accept)
        footer_layout.addWidget(close_btn)
        layout.addLayout(footer_layout)

        self.plot_monthly_chart()
        self.plot_breakdown_chart()
        self.update_summary_card()

    def _build_chart_card(self, title_text):
        card = QFrame()
        card.setProperty("card", True)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel(title_text)
        title.setProperty("cardTitle", True)
        header.addWidget(title)
        header.addStretch()

        if title_text == "Desglose":
            self.breakdown_selector = QComboBox()
            self.breakdown_selector.addItems(["Gastos por categoría", "Ingresos por categoría"])
            self.breakdown_selector.currentIndexChanged.connect(self.plot_breakdown_chart)
            header.addWidget(self.breakdown_selector)

        layout.addLayout(header)

        figure = Figure(figsize=(6, 4), facecolor="#fbfaf8")
        canvas = FigureCanvas(figure)
        canvas.figure.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.15)
        layout.addWidget(canvas)

        return card, canvas

    def _build_summary_card(self):
        card = QFrame()
        card.setProperty("card", True)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        title = QLabel("Resumen rápido")
        title.setProperty("cardTitle", True)
        layout.addWidget(title)

        self.summary_income = self._metric_widget("Ingresos totales")
        self.summary_expense = self._metric_widget("Egresos totales")
        self.summary_balance = self._metric_widget("Balance actual")
        self.summary_best_month = self._metric_widget("Mejor mes")

        layout.addWidget(self.summary_income["widget"])
        layout.addWidget(self.summary_expense["widget"])
        layout.addWidget(self.summary_balance["widget"])
        layout.addWidget(self.summary_best_month["widget"])
        layout.addStretch()

        return card

    def _metric_widget(self, label_text):
        widget = QFrame()
        widget.setStyleSheet(
            "background-color: white; border: 1px solid #efe8de; border-radius: 16px;"
        )
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(2)

        label = QLabel(label_text)
        label.setProperty("metric", "label")
        value = QLabel("-")
        value.setProperty("metric", "value")
        layout.addWidget(label)
        layout.addWidget(value)

        return {"widget": widget, "value": value}

    def _format_currency(self, value):
        return f"${value:,.2f}"

    def _format_month_label(self, month_key):
        month_date = datetime.strptime(month_key, "%Y-%m")
        months = [
            "ene.",
            "feb.",
            "mar.",
            "abr.",
            "may.",
            "jun.",
            "jul.",
            "ago.",
            "sep.",
            "oct.",
            "nov.",
            "dic.",
        ]
        return f"{months[month_date.month - 1]} {str(month_date.year)[2:]}"

    def _currency_formatter(self, _, value):
        return self._format_currency(value)

    def plot_monthly_chart(self):
        figure = self.monthly_canvas.figure
        figure.clear()
        ax = figure.add_subplot(111)
        ax.set_facecolor("#fbfaf8")

        overview = self.finance_manager.get_monthly_overview(in_pyg=True)
        if not overview:
            ax.text(0.5, 0.5, "Todavía no hay movimientos para graficar.", ha="center", va="center", fontsize=14)
            ax.axis("off")
            self.monthly_canvas.draw()
            return

        months = [self._format_month_label(item["month"]) for item in overview]
        positions = list(range(len(overview)))
        incomes = [item["income"] for item in overview]
        expenses = [-item["expense"] for item in overview]
        running_balance = [item["running_balance"] for item in overview]

        ax.axhline(0, color="#d4cec8", linewidth=1.4)
        income_bars = ax.bar(
            [position - 0.18 for position in positions],
            incomes,
            width=0.36,
            color="#7ccf68",
            alpha=0.95,
            label="Ingresos",
            zorder=3,
        )
        expense_bars = ax.bar(
            [position + 0.18 for position in positions],
            expenses,
            width=0.36,
            color="#f6a391",
            alpha=0.95,
            label="Egresos",
            zorder=3,
        )
        line_plot = ax.plot(
            positions,
            running_balance,
            color="#b6a1ff",
            linewidth=2.4,
            marker="o",
            markersize=5,
            markerfacecolor="white",
            markeredgewidth=1.6,
            label="Balance acumulado",
            zorder=4,
        )[0]

        ax.set_xticks(positions)
        ax.set_xticklabels(months)
        ax.grid(axis="y", color="#ebe5df", linestyle="--", linewidth=0.8, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#d6d0c8")
        ax.spines["bottom"].set_color("#d6d0c8")
        ax.tick_params(axis="x", colors="#7d7d7d")
        ax.tick_params(axis="y", colors="#7d7d7d")
        ax.yaxis.set_major_formatter(FuncFormatter(self._currency_formatter))
        ax.legend(
            [income_bars, expense_bars, line_plot],
            ["Ingresos", "Egresos", "Balance acumulado"],
            loc="upper right",
            frameon=False,
            ncol=3,
            bbox_to_anchor=(1.0, 1.12),
        )

        if running_balance:
            last_balance = running_balance[-1]
            ax.annotate(
                self._format_currency(last_balance),
                xy=(positions[-1], last_balance),
                xytext=(10, -18 if last_balance >= 0 else 12),
                textcoords="offset points",
                fontsize=10,
                color="#765eff",
                bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#e7e1ff"},
            )

        figure.tight_layout()
        self.monthly_canvas.draw()

    def plot_breakdown_chart(self):
        figure = self.breakdown_canvas.figure
        figure.clear()
        ax = figure.add_subplot(111)
        ax.set_facecolor("#fbfaf8")

        showing_expenses = self.breakdown_selector.currentIndex() == 0
        category_data = (
            self.finance_manager.get_expenses_by_category(in_pyg=True)
            if showing_expenses
            else self.finance_manager.get_income_by_category(in_pyg=True)
        )

        if not category_data:
            label = "gastos" if showing_expenses else "ingresos"
            ax.text(0.5, 0.5, f"No hay {label} para desglosar.", ha="center", va="center", fontsize=14)
            ax.axis("off")
            self.breakdown_canvas.draw()
            return

        categories = list(category_data.keys())
        amounts = list(category_data.values())
        colors = ["#54b6d4", "#db6a9d", "#5a4de0", "#a3ddd8", "#f4c779", "#9fdc82", "#ff9e7a"]
        colors = colors[: len(categories)]

        total = sum(amounts)

        wedges, texts, autotexts = ax.pie(
            amounts,
            startangle=90,
            colors=colors,
            autopct=lambda pct: f"{pct:.0f}%" if pct >= 5 else "",
            pctdistance=0.8,
            textprops={"color": "white", "fontsize": 9, "fontweight": "bold"},
            wedgeprops={"width": 0.5, "edgecolor": "white", "linewidth": 2},
        )
        for autotext in autotexts:
            autotext.set_va("center")

        ax.text(0, 0, f"TOTAL\n{self._format_currency(total)}", ha="center", va="center", fontsize=11, fontweight="bold", color="#444444")

        ax.legend(
            wedges,
            [f"{category} ({self._format_currency(amount)})" for category, amount in zip(categories, amounts)],
            loc="center left",
            bbox_to_anchor=(1.02, 0.5),
            frameon=False,
            fontsize=9,
            title="Categorías",
            title_fontsize=10,
        )
        ax.set_aspect("equal")

        figure.tight_layout()
        self.breakdown_canvas.draw()

    def update_summary_card(self):
        total_income = self.finance_manager.get_total_income(in_pyg=True)
        total_expenses = self.finance_manager.get_total_expenses(in_pyg=True)
        balance = self.finance_manager.get_balance(in_pyg=True)
        overview = self.finance_manager.get_monthly_overview(in_pyg=True)

        self.summary_income["value"].setText(self._format_currency(total_income))
        self.summary_income["value"].setStyleSheet("color: #3a9b2f;")

        self.summary_expense["value"].setText(self._format_currency(total_expenses))
        self.summary_expense["value"].setStyleSheet("color: #de6b58;")

        self.summary_balance["value"].setText(self._format_currency(balance))
        self.summary_balance["value"].setStyleSheet(
            f"color: {'#3a9b2f' if balance >= 0 else '#de3c3c'};"
        )

        if overview:
            best_month = max(overview, key=lambda item: item["net"])
            best_month_label = self._format_month_label(best_month["month"])
            best_month_value = f"{best_month_label}  |  {self._format_currency(best_month['net'])}"
        else:
            best_month_value = "Sin datos"

        self.summary_best_month["value"].setText(best_month_value)
        self.summary_best_month["value"].setStyleSheet("color: #765eff; font-size: 16px; font-weight: 700;")
