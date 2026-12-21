"""
Intelligent Financial Assistant (IFA)
A student project for personal finance management.

Features:
- Record income and daily expenses
- Automatically categorise expenses using a rule-based classifier
- Analyse spending patterns
- Flag high-concentration / excessive spending
- Forecast next month's expenditure from historical monthly totals
- Generate personalised saving recommendations
- Display dashboard charts and transaction records
- Store data persistently in SQLite

Run:
    python finance_agent.py
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
from pathlib import Path
import csv

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "finance_data.db"

CATEGORY_RULES = {
    "Food": [
        "food", "groceries", "vegetables", "meat", "rice", "flour",
        "milk", "bread", "restaurant", "hotel", "lunch", "breakfast",
        "supper", "omena", "eggs", "cabbage", "maize", "shopping food"
    ],
    "Transport": [
        "matatu", "bus", "taxi", "fuel", "fare", "uber", "bolt",
        "transport", "petrol", "boda", "motorbike"
    ],
    "Education": [
        "school", "books", "tuition", "fees", "stationery",
        "printing", "photocopy", "course", "learning", "exam"
    ],
    "Housing": ["rent", "house", "accommodation", "hostel"],
    "Utilities": [
        "electricity", "water", "tokens", "kplc", "garbage", "gas"
    ],
    "Communication": [
        "airtime", "internet", "data", "wifi", "safaricom",
        "airtel", "bundles"
    ],
    "Health": [
        "hospital", "medicine", "doctor", "pharmacy", "medical", "clinic"
    ],
    "Entertainment": [
        "movie", "gaming", "football", "netflix", "spotify", "music",
        "cinema", "subscription"
    ],
    "Shopping": [
        "clothes", "shoes", "electronics", "accessories", "bag"
    ],
}


def db_connect():
    return sqlite3.connect(DB_PATH)


def initialise_database():
    with db_connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS income (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                entry_date TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                entry_date TEXT NOT NULL
            )
        """)


def valid_date(value):
    datetime.strptime(value, "%Y-%m-%d")
    return value


def categorise_expense(description):
    """Rule-based classification: match words in the expense description."""
    text = description.casefold()
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Other"


def load_data():
    with db_connect() as conn:
        income = pd.read_sql_query("SELECT * FROM income ORDER BY entry_date DESC, id DESC", conn)
        expenses = pd.read_sql_query("SELECT * FROM expenses ORDER BY entry_date DESC, id DESC", conn)
    return income, expenses


def financial_summary():
    income, expenses = load_data()
    total_income = float(income["amount"].sum()) if not income.empty else 0.0
    total_expenses = float(expenses["amount"].sum()) if not expenses.empty else 0.0
    balance = total_income - total_expenses
    savings_rate = (balance / total_income * 100) if total_income else 0.0
    return total_income, total_expenses, balance, savings_rate


def spending_analysis():
    _, expenses = load_data()
    if expenses.empty:
        return "No expenditure records are available yet."
    totals = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
    overall = float(totals.sum())
    lines = ["SPENDING BY CATEGORY"]
    for category, amount in totals.items():
        share = amount / overall * 100 if overall else 0
        lines.append(f"- {category}: KSh {amount:,.2f} ({share:.1f}%)")
    lines.append(f"\nHighest spending category: {totals.index[0]}")
    return "\n".join(lines)


def excessive_spending_alerts():
    _, expenses = load_data()
    if expenses.empty:
        return "No expenses to analyse."
    current_month = date.today().strftime("%Y-%m")
    month_data = expenses[expenses["entry_date"].str.startswith(current_month)]
    if month_data.empty:
        return "No expenses recorded in the current month."
    totals = month_data.groupby("category")["amount"].sum()
    month_total = float(totals.sum())
    alerts = []
    for category, amount in totals.items():
        share = amount / month_total * 100 if month_total else 0
        if share >= 35:
            alerts.append(
                f"- {category}: KSh {amount:,.2f} ({share:.1f}% of this month's expenses). "
                "Review whether this spending is necessary."
            )
    return "\n".join(alerts) if alerts else (
        "No category currently accounts for 35% or more of this month's expenditure. "
        "This is a spending-concentration check, not proof that all spending is affordable."
    )


def predict_next_month():
    _, expenses = load_data()
    if expenses.empty:
        return None, "Add expenses before requesting a forecast."
    frame = expenses.copy()
    frame["entry_date"] = pd.to_datetime(frame["entry_date"], errors="coerce")
    frame = frame.dropna(subset=["entry_date"])
    if frame.empty:
        return None, "No valid expense dates are available."
    frame["month"] = frame["entry_date"].dt.to_period("M")
    monthly = frame.groupby("month")["amount"].sum().sort_index()
    recent = monthly.tail(3)
    prediction = float(recent.mean())
    return prediction, (
        f"Estimated next-month expenditure: KSh {prediction:,.2f}\n"
        f"Method: average of the latest {len(recent)} recorded month(s). "
        "This is a simple baseline forecast; accuracy improves with more complete history."
    )


def saving_recommendations():
    income, expenses = load_data()
    if income.empty:
        return "Record at least one income entry to receive personalised saving advice."
    total_income = float(income["amount"].sum())
    total_expenses = float(expenses["amount"].sum()) if not expenses.empty else 0.0
    balance = total_income - total_expenses
    tips = []

    if balance < 0:
        tips.append(
            "Your recorded expenses exceed your recorded income. Prioritise essentials, "
            "pause non-essential purchases where possible, and review your budget."
        )
    elif balance == 0:
        tips.append(
            "Your recorded income is fully matched by expenditure. Try setting aside "
            "a small amount immediately when income arrives."
        )
    else:
        target = total_income * 0.10
        tips.append(f"Consider a starting savings target of 10% of recorded income (KSh {target:,.2f}).")

    if not expenses.empty and total_income > 0:
        discretionary = float(
            expenses.loc[expenses["category"].isin(["Entertainment", "Shopping"]), "amount"].sum()
        )
        food = float(expenses.loc[expenses["category"] == "Food", "amount"].sum())
        if discretionary / total_income > 0.15:
            tips.append(
                "Entertainment and shopping are above 15% of recorded income. "
                "Set a weekly limit and compare prices before buying."
            )
        if food / total_income > 0.30:
            tips.append(
                "Food spending is above 30% of recorded income. Consider meal planning, "
                "preparing a shopping list and reducing avoidable food waste."
            )

    tips.append("Build an emergency fund gradually and keep essential bills separate from discretionary spending.")
    return "\n\n".join(f"{i}. {tip}" for i, tip in enumerate(tips, 1))


class FinanceAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("Intelligent Financial Assistant")
        self.root.geometry("1120x760")
        self.root.minsize(900, 620)
        self.root.configure(bg="#F2F5F9")
        self._configure_styles()
        self._build_ui()
        self.refresh_all()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=(15, 9), font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#183153", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="INTELLIGENT FINANCIAL ASSISTANT",
            bg="#183153", fg="white", font=("Segoe UI", 18, "bold")
        ).pack(pady=(13, 2))
        tk.Label(
            header, text="AI-powered personal finance management",
            bg="#183153", fg="#D8E4F0", font=("Segoe UI", 10)
        ).pack()

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=14, pady=14)

        self.dashboard_tab = tk.Frame(self.tabs, bg="#F2F5F9")
        self.income_tab = tk.Frame(self.tabs, bg="#F2F5F9")
        self.expense_tab = tk.Frame(self.tabs, bg="#F2F5F9")
        self.records_tab = tk.Frame(self.tabs, bg="#F2F5F9")
        self.insights_tab = tk.Frame(self.tabs, bg="#F2F5F9")

        for frame, label in [
            (self.dashboard_tab, "Dashboard"),
            (self.income_tab, "Add Income"),
            (self.expense_tab, "Add Expense"),
            (self.records_tab, "Records"),
            (self.insights_tab, "AI Insights"),
        ]:
            self.tabs.add(frame, text=label)

        self._build_dashboard()
        self._build_income_form()
        self._build_expense_form()
        self._build_records()
        self._build_insights()

    def _build_dashboard(self):
        tk.Label(
            self.dashboard_tab, text="Financial Overview",
            bg="#F2F5F9", fg="#183153", font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 10))

        cards = tk.Frame(self.dashboard_tab, bg="#F2F5F9")
        cards.pack(fill="x", padx=12)
        self.income_card = self._make_card(cards, "#167D4A")
        self.expense_card = self._make_card(cards, "#C0392B")
        self.balance_card = self._make_card(cards, "#2457A6")
        for i, card in enumerate([self.income_card, self.expense_card, self.balance_card]):
            card.grid(row=0, column=i, padx=7, sticky="nsew")
            cards.columnconfigure(i, weight=1)

        self.rate_label = tk.Label(
            self.dashboard_tab, bg="#F2F5F9", fg="#183153",
            font=("Segoe UI", 10, "bold")
        )
        self.rate_label.pack(anchor="w", padx=22, pady=10)

        self.chart_frame = tk.Frame(self.dashboard_tab, bg="white")
        self.chart_frame.pack(fill="both", expand=True, padx=20, pady=8)

        tk.Button(
            self.dashboard_tab, text="Refresh Dashboard",
            command=self.refresh_dashboard, bg="#2457A6", fg="white",
            font=("Segoe UI", 10, "bold"), padx=14, pady=7
        ).pack(pady=(3, 12))

    @staticmethod
    def _make_card(parent, colour):
        card = tk.Frame(parent, bg="white", padx=15, pady=18, highlightbackground="#DCE3EB", highlightthickness=1)
        label = tk.Label(card, text="", bg="white", fg=colour, font=("Segoe UI", 11, "bold"), justify="center")
        label.pack()
        card.value_label = label
        return card

    def refresh_dashboard(self):
        total_income, total_expenses, balance, rate = financial_summary()
        self.income_card.value_label.config(text=f"TOTAL INCOME\nKSh {total_income:,.2f}")
        self.expense_card.value_label.config(text=f"TOTAL EXPENSES\nKSh {total_expenses:,.2f}")
        self.balance_card.value_label.config(text=f"BALANCE\nKSh {balance:,.2f}")
        self.rate_label.config(text=f"Recorded savings rate: {rate:.1f}%")

        for child in self.chart_frame.winfo_children():
            child.destroy()
        _, expenses = load_data()
        if expenses.empty:
            tk.Label(
                self.chart_frame, text="Record expenses to view your category chart.",
                bg="white", fg="#566", font=("Segoe UI", 11)
            ).pack(pady=65)
            return

        totals = expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
        fig, ax = plt.subplots(figsize=(8, 3.5), dpi=90)
        totals.plot(kind="bar", ax=ax)
        ax.set_title("Total Expenditure by Category")
        ax.set_ylabel("Amount (KSh)")
        ax.set_xlabel("Category")
        ax.tick_params(axis="x", rotation=25)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def _form_row(self, parent, row, label, entry):
        tk.Label(parent, text=label, bg="white", fg="#24364B", font=("Segoe UI", 10, "bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=12
        )
        entry.grid(row=row, column=1, padx=10, pady=12, sticky="ew")
        parent.columnconfigure(1, weight=1)

    def _build_income_form(self):
        tk.Label(self.income_tab, text="Record New Income", bg="#F2F5F9",
                 font=("Segoe UI", 17, "bold")).pack(pady=22)
        form = tk.Frame(self.income_tab, bg="white", padx=28, pady=24)
        form.pack(padx=30, pady=10)
        self.income_source = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.income_amount = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.income_date = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.income_date.insert(0, date.today().isoformat())
        self._form_row(form, 0, "Income source", self.income_source)
        self._form_row(form, 1, "Amount (KSh)", self.income_amount)
        self._form_row(form, 2, "Date (YYYY-MM-DD)", self.income_date)
        tk.Button(form, text="Save Income", command=self.save_income, bg="#167D4A", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=16, pady=8).grid(
            row=3, column=0, columnspan=2, pady=16
        )

    def _build_expense_form(self):
        tk.Label(self.expense_tab, text="Record Daily Expenditure", bg="#F2F5F9",
                 font=("Segoe UI", 17, "bold")).pack(pady=22)
        form = tk.Frame(self.expense_tab, bg="white", padx=28, pady=24)
        form.pack(padx=30, pady=10)
        self.expense_description = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.expense_amount = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.expense_date = tk.Entry(form, width=34, font=("Segoe UI", 10))
        self.expense_date.insert(0, date.today().isoformat())
        self._form_row(form, 0, "Expense description", self.expense_description)
        self._form_row(form, 1, "Amount (KSh)", self.expense_amount)
        self._form_row(form, 2, "Date (YYYY-MM-DD)", self.expense_date)
        tk.Button(form, text="Save Expense", command=self.save_expense, bg="#C0392B", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=16, pady=8).grid(
            row=3, column=0, columnspan=2, pady=16
        )
        tk.Label(
            self.expense_tab,
            text="The system assigns a category automatically from the description.",
            bg="#F2F5F9", fg="#566", font=("Segoe UI", 9)
        ).pack()

    def save_income(self):
        source = self.income_source.get().strip()
        amount_text = self.income_amount.get().strip()
        entry_date = self.income_date.get().strip()
        try:
            amount = float(amount_text)
            if not source or amount <= 0:
                raise ValueError
            valid_date(entry_date)
        except ValueError:
            messagebox.showerror("Invalid input", "Enter a source, a positive amount and a valid date (YYYY-MM-DD).")
            return
        with db_connect() as conn:
            conn.execute("INSERT INTO income(source, amount, entry_date) VALUES (?, ?, ?)",
                         (source, amount, entry_date))
        self.income_source.delete(0, tk.END)
        self.income_amount.delete(0, tk.END)
        messagebox.showinfo("Saved", "Income recorded successfully.")
        self.refresh_all()

    def save_expense(self):
        description = self.expense_description.get().strip()
        amount_text = self.expense_amount.get().strip()
        entry_date = self.expense_date.get().strip()
        try:
            amount = float(amount_text)
            if not description or amount <= 0:
                raise ValueError
            valid_date(entry_date)
        except ValueError:
            messagebox.showerror("Invalid input", "Enter a description, a positive amount and a valid date (YYYY-MM-DD).")
            return
        category = categorise_expense(description)
        with db_connect() as conn:
            conn.execute(
                "INSERT INTO expenses(description, category, amount, entry_date) VALUES (?, ?, ?, ?)",
                (description, category, amount, entry_date)
            )
        self.expense_description.delete(0, tk.END)
        self.expense_amount.delete(0, tk.END)
        messagebox.showinfo("Expense saved", f"Expense recorded.\nAutomatically assigned category: {category}")
        self.refresh_all()

    def _build_records(self):
        tk.Label(self.records_tab, text="Financial Transaction Records", bg="#F2F5F9",
                 font=("Segoe UI", 17, "bold")).pack(pady=16)
        columns = ("type", "description", "category", "amount", "date")
        self.tree = ttk.Treeview(self.records_tab, columns=columns, show="headings")
        headings = {
            "type": "Type", "description": "Description / Source",
            "category": "Category", "amount": "Amount (KSh)", "date": "Date"
        }
        widths = {"type": 95, "description": 240, "category": 145, "amount": 150, "date": 130}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")
        self.tree.pack(fill="both", expand=True, padx=18, pady=10)
        tk.Button(self.records_tab, text="Refresh Records", command=self.refresh_records,
                  bg="#2457A6", fg="white", padx=14, pady=7).pack(pady=8)
        tk.Button(self.records_tab, text="Export Records to CSV", command=self.export_csv,
                  bg="#167D4A", fg="white", padx=14, pady=7).pack(pady=(0, 12))

    def refresh_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        income, expenses = load_data()
        for _, row in income.iterrows():
            self.tree.insert("", "end", values=(
                "Income", row["source"], "Income", f'{row["amount"]:,.2f}', row["entry_date"]
            ))
        for _, row in expenses.iterrows():
            self.tree.insert("", "end", values=(
                "Expense", row["description"], row["category"], f'{row["amount"]:,.2f}', row["entry_date"]
            ))

    def export_csv(self):
        income, expenses = load_data()
        if income.empty and expenses.empty:
            messagebox.showinfo("No records", "There are no records to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile="financial_records.csv"
        )
        if not path:
            return
        rows = []
        for _, r in income.iterrows():
            rows.append(["Income", r["source"], "Income", r["amount"], r["entry_date"]])
        for _, r in expenses.iterrows():
            rows.append(["Expense", r["description"], r["category"], r["amount"], r["entry_date"]])
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Type", "Description / Source", "Category", "Amount_KSh", "Date"])
            writer.writerows(rows)
        messagebox.showinfo("Export complete", f"Records exported to:\n{path}")

    def _build_insights(self):
        tk.Label(self.insights_tab, text="AI Financial Analysis & Recommendations",
                 bg="#F2F5F9", font=("Segoe UI", 17, "bold")).pack(pady=14)
        self.report = tk.Text(self.insights_tab, wrap="word", font=("Consolas", 10),
                              padx=14, pady=14, height=25, state="disabled")
        self.report.pack(fill="both", expand=True, padx=18, pady=8)
        tk.Button(self.insights_tab, text="Generate / Refresh Report",
                  command=self.refresh_insights, bg="#2457A6", fg="white",
                  font=("Segoe UI", 10, "bold"), padx=16, pady=8).pack(pady=10)

    def refresh_insights(self):
        total_income, total_expenses, balance, rate = financial_summary()
        prediction, prediction_text = predict_next_month()
        report_text = (
            "====================================================\n"
            "             INTELLIGENT FINANCIAL ASSISTANT\n"
            "                    FINANCIAL REPORT\n"
            "====================================================\n\n"
            f"Report generated: {date.today().isoformat()}\n\n"
            "1. FINANCIAL SUMMARY\n"
            "----------------------------------------------------\n"
            f"Total recorded income:       KSh {total_income:,.2f}\n"
            f"Total recorded expenditure:  KSh {total_expenses:,.2f}\n"
            f"Balance:                     KSh {balance:,.2f}\n"
            f"Recorded savings rate:       {rate:.1f}%\n\n"
            "2. SPENDING PATTERN ANALYSIS\n"
            "----------------------------------------------------\n"
            f"{spending_analysis()}\n\n"
            "3. EXCESSIVE SPENDING CHECK\n"
            "----------------------------------------------------\n"
            f"{excessive_spending_alerts()}\n\n"
            "4. FUTURE EXPENDITURE FORECAST\n"
            "----------------------------------------------------\n"
            f"{prediction_text}\n\n"
            "5. PERSONALISED SAVING RECOMMENDATIONS\n"
            "----------------------------------------------------\n"
            f"{saving_recommendations()}\n\n"
            "====================================================\n"
            "Note: This tool provides educational budgeting support, not professional financial advice.\n"
        )
        self.report.configure(state="normal")
        self.report.delete("1.0", tk.END)
        self.report.insert(tk.END, report_text)
        self.report.configure(state="disabled")

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_records()
        self.refresh_insights()


def main():
    initialise_database()
    root = tk.Tk()
    FinanceAssistant(root)
    root.mainloop()


if __name__ == "__main__":
    main()
