
import json
import os
import uuid
from datetime import datetime
from abc import ABC, abstractmethod


# ==========================================
# 1. TRANSACTION CLASSES (OOP)
# ==========================================

class Transaction(ABC):

    def __init__(self, category, amount, description, date=None):
        self.transaction_id = str(uuid.uuid4())[:8]
        self.category = category
        self.__amount = round(float(amount), 2)
        self.description = description
        self.date = date or datetime.now().strftime("%Y-%m-%d")

    @property
    def amount(self):
        return self.__amount

    @abstractmethod
    def get_effect(self):
        pass

    def to_dict(self):
        return {
            "id": self.transaction_id,
            "type": self.__class__.__name__,
            "category": self.category,
            "amount": self.amount,
            "description": self.description,
            "date": self.date
        }


class Income(Transaction):

    def get_effect(self):
        return self.amount


class Expense(Transaction):

    def get_effect(self):
        return -self.amount


# ==========================================
# 2. FINANCE MANAGER CLASS
# ==========================================

class FinanceManager:

    def __init__(self, filename="transactions.json"):
        self.filename = filename
        self.transactions = []
        self.load_transactions()

    # Load existing records
    def load_transactions(self):

        if not os.path.exists(self.filename):
            return

        try:
            with open(self.filename, "r") as file:
                records = json.load(file)

            if not isinstance(records, list):
                raise ValueError("Invalid transaction file format.")

            for record in records:

                transaction_type = record["type"]

                if transaction_type not in ["Income", "Expense"]:
                    raise ValueError("Unknown transaction type.")

                transaction_class = (
                    Income if transaction_type == "Income" else Expense
                )

                transaction = transaction_class(
                    record["category"],
                    record["amount"],
                    record["description"],
                    record["date"]
                )

                transaction.transaction_id = record["id"]

                self.transactions.append(transaction)

        except (json.JSONDecodeError, KeyError, TypeError,
                ValueError, OSError) as error:

            print("Warning: Could not load saved records.")
            print("Details:", error)

    # Save records
    def save_transactions(self):

        try:
            records = [
                transaction.to_dict()
                for transaction in self.transactions
            ]

            with open(self.filename, "w") as file:
                json.dump(records, file, indent=4)

        except OSError as error:
            print("Error saving transactions:", error)

    # Calculate available balance
    def get_balance(self):

        return round(
            sum(t.get_effect() for t in self.transactions), 2
        )

    # Add income or expense
    def add_transaction(self, transaction):

        if isinstance(transaction, Expense):
            if transaction.amount > self.get_balance():
                print("\nInsufficient balance!")
                return False

        self.transactions.append(transaction)
        self.save_transactions()

        print("\nTransaction added successfully!")
        return True

    # Display all transactions
    def view_transactions(self, records=None):

        if records is None:
            records = self.transactions

        print("\n========== TRANSACTION HISTORY ==========")

        if not records:
            print("No transactions found!")
            return

        for index, transaction in enumerate(records, start=1):

            print(f"\nTransaction No: {index}")
            print(f"ID: {transaction.transaction_id}")
            print(f"Date: {transaction.date}")
            print(f"Type: {transaction.__class__.__name__}")
            print(f"Category: {transaction.category}")
            print(f"Amount: Rs. {transaction.amount:.2f}")
            print(f"Description: {transaction.description}")
            print("-----------------------------------------")

    # Display available balance
    def check_balance(self):

        print("\n========== AVAILABLE BALANCE ==========")
        print(f"Available Balance: Rs. {self.get_balance():.2f}")

    # Monthly financial summary
    def monthly_summary(self):

        month = input("Enter month (YYYY-MM): ").strip()

        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            print("Invalid month! Use YYYY-MM format.")
            return

        income = 0
        expense = 0

        for transaction in self.transactions:

            if transaction.date.startswith(month):

                if isinstance(transaction, Income):
                    income += transaction.amount

                elif isinstance(transaction, Expense):
                    expense += transaction.amount

        print("\n========== MONTHLY SUMMARY ==========")
        print("Month:", month)
        print(f"Total Income: Rs. {income:.2f}")
        print(f"Total Expenses: Rs. {expense:.2f}")
        print(f"Net Savings: Rs. {income - expense:.2f}")

    # Search transactions
    def search_transactions(self):

        keyword = input(
            "Enter category, type or description to search: "
        ).strip().lower()

        if not keyword:
            print("Search keyword cannot be empty.")
            return

        results = []

        for transaction in self.transactions:

            if (
                keyword in transaction.category.lower()
                or keyword in transaction.description.lower()
                or keyword in transaction.__class__.__name__.lower()
            ):
                results.append(transaction)

        if results:
            self.view_transactions(results)
        else:
            print("No matching transactions found!")

    # Delete transaction
    def delete_transaction(self):

        self.view_transactions()

        if not self.transactions:
            return

        transaction_id = input(
            "\nEnter transaction ID to delete: "
        ).strip()

        for transaction in self.transactions:

            if transaction.transaction_id == transaction_id:

                self.transactions.remove(transaction)
                self.save_transactions()

                print("Transaction deleted successfully!")
                return

        print("Transaction ID not found!")


# ==========================================
# 3. USER INPUT FUNCTIONS
# ==========================================

def get_amount():

    while True:

        try:
            amount = float(input("Enter amount (Rs.): "))

            if amount <= 0:
                print("Amount must be greater than zero!")
                continue

            if amount == float("inf") or amount != amount:
                print("Please enter a valid amount.")
                continue

            return round(amount, 2)

        except ValueError:
            print("Invalid input! Enter numbers only.")


def get_date():

    while True:

        date = input(
            "Enter date (YYYY-MM-DD) or press Enter for today: "
        ).strip()

        if date == "":
            return datetime.now().strftime("%Y-%m-%d")

        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date

        except ValueError:
            print("Invalid date! Please use YYYY-MM-DD.")


def add_income(manager):

    print("\n========== ADD INCOME ==========")

    category = input("Enter income source: ").strip()

    if not category:
        print("Income source cannot be empty.")
        return

    amount = get_amount()

    description = input("Enter description: ").strip()
    date = get_date()

    transaction = Income(
        category, amount, description, date
    )

    manager.add_transaction(transaction)


def add_expense(manager):

    print("\n========== ADD EXPENSE ==========")

    category = input("Enter expense category: ").strip()

    if not category:
        print("Expense category cannot be empty.")
        return

    amount = get_amount()

    description = input("Enter description: ").strip()
    date = get_date()

    transaction = Expense(
        category, amount, description, date
    )

    manager.add_transaction(transaction)


# ==========================================
# 4. MAIN MENU
# ==========================================

def display_menu():

    print("\n========================================")
    print("   PERSONAL FINANCE MANAGEMENT SYSTEM")
    print("========================================")

    print("1. Add Income")
    print("2. Add Expense")
    print("3. View All Transactions")
    print("4. Check Available Balance")
    print("5. Monthly Financial Summary")
    print("6. Search Transactions")
    print("7. Delete Transaction")
    print("8. Exit")

    print("========================================")


# ==========================================
# 5. MAIN PROGRAM
# ==========================================

def main():

    manager = FinanceManager()

    print("\nWelcome to Personal Finance Manager!")

    while True:

        display_menu()

        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            add_income(manager)

        elif choice == "2":
            add_expense(manager)

        elif choice == "3":
            manager.view_transactions()

        elif choice == "4":
            manager.check_balance()

        elif choice == "5":
            manager.monthly_summary()

        elif choice == "6":
            manager.search_transactions()

        elif choice == "7":
            manager.delete_transaction()

        elif choice == "8":
            manager.save_transactions()
            print("\nThank you for using Personal Finance Manager!")
            print("Your records have been saved.")
            break

        else:
            print("\nInvalid choice! Please select between 1 and 8.")


# Start application
if __name__ == "__main__":
    main()