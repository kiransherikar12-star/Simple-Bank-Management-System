"""
Python Banking System
A beginner-friendly command-line banking project with JSON persistence.

Run: python3 banking_system.py
Data is stored in bank_data.json in the same folder.
"""

import json
import os
import random
from datetime import datetime
from decimal import Decimal, InvalidOperation

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank_data.json")


def load_data():
    """Load saved accounts; create an empty database if none exists."""
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read bank_data.json. Starting with empty data.")
        return {}


def save_data(accounts):
    """Save all accounts to the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(accounts, file, indent=4)


def money(value):
    """Format a number as Indian rupees."""
    return f"₹{Decimal(str(value)):,.2f}"


def read_amount(prompt):
    """Read a valid positive amount, allowing up to two decimal places."""
    raw = input(prompt).strip()
    try:
        amount = Decimal(raw)
        if not amount.is_finite() or amount <= 0:
            raise ValueError
        if amount.as_tuple().exponent < -2:
            print("Please enter no more than two decimal places.")
            return None
        return amount
    except (InvalidOperation, ValueError):
        print("Invalid amount. Enter a positive number, for example 500 or 125.50.")
        return None


def new_account_number(accounts):
    while True:
        number = str(random.randint(1000000000, 9999999999))
        if number not in accounts:
            return number


def add_transaction(account, transaction_type, amount, note=""):
    account["transactions"].append({
        "type": transaction_type,
        "amount": str(amount),
        "date": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"),
        "note": note
    })


def create_account(accounts):
    print("\n--- CREATE ACCOUNT ---")
    name = input("Enter account holder name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    phone = input("Enter mobile number: ").strip()
    if not phone:
        print("Mobile number cannot be empty.")
        return

    initial = read_amount("Enter opening deposit (minimum ₹0; enter 1 or more): ")
    if initial is None:
        return

    account_number = new_account_number(accounts)
    accounts[account_number] = {
        "name": name,
        "phone": phone,
        "balance": str(initial),
        "created_at": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"),
        "transactions": []
    }
    if initial > 0:
        add_transaction(accounts[account_number], "Opening Deposit", initial)
    save_data(accounts)

    print("\nAccount created successfully!")
    print(f"Account number: {account_number}")
    print(f"Account holder: {name}")
    print(f"Opening balance: {money(initial)}")
    print("Keep your account number safe.")


def find_account(accounts):
    account_number = input("Enter account number: ").strip()
    account = accounts.get(account_number)
    if account is None:
        print("Account not found.")
        return None, None
    return account_number, account


def check_balance(accounts):
    print("\n--- CHECK BALANCE ---")
    _, account = find_account(accounts)
    if account:
        print(f"Account holder: {account['name']}")
        print(f"Available balance: {money(account['balance'])}")


def deposit(accounts):
    print("\n--- DEPOSIT MONEY ---")
    account_number, account = find_account(accounts)
    if not account:
        return
    amount = read_amount("Enter deposit amount: ₹")
    if amount is None:
        return

    account["balance"] = str(Decimal(account["balance"]) + amount)
    add_transaction(account, "Deposit", amount)
    save_data(accounts)
    print(f"Deposit successful. New balance: {money(account['balance'])}")


def withdraw(accounts):
    print("\n--- WITHDRAW MONEY ---")
    account_number, account = find_account(accounts)
    if not account:
        return
    amount = read_amount("Enter withdrawal amount: ₹")
    if amount is None:
        return

    balance = Decimal(account["balance"])
    if amount > balance:
        print(f"Insufficient balance. Available: {money(balance)}")
        return

    account["balance"] = str(balance - amount)
    add_transaction(account, "Withdrawal", amount)
    save_data(accounts)
    print(f"Withdrawal successful. New balance: {money(account['balance'])}")


def transaction_history(accounts):
    print("\n--- TRANSACTION HISTORY ---")
    _, account = find_account(accounts)
    if not account:
        return

    print(f"Account holder: {account['name']}")
    print(f"Current balance: {money(account['balance'])}")
    transactions = account["transactions"]

    if not transactions:
        print("No transactions found.")
        return

    print("-" * 76)
    print(f"{'DATE':22} {'TYPE':20} {'AMOUNT':14} NOTE")
    print("-" * 76)
    for item in reversed(transactions):
        print(
            f"{item['date']:22} "
            f"{item['type']:20} "
            f"{money(item['amount']):14} "
            f"{item.get('note', '')}"
        )
    print("-" * 76)


def account_details(accounts):
    print("\n--- ACCOUNT DETAILS ---")
    _, account = find_account(accounts)
    if account:
        print(f"Name: {account['name']}")
        print(f"Mobile: {account['phone']}")
        print(f"Created: {account['created_at']}")
        print(f"Balance: {money(account['balance'])}")


def main():
    accounts = load_data()

    while True:
        print("\n" + "=" * 42)
        print("          PYTHON BANKING SYSTEM")
        print("=" * 42)
        print("1. Create Account")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Check Balance")
        print("5. Transaction History")
        print("6. Account Details")
        print("7. Exit")
        print("=" * 42)

        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            create_account(accounts)
        elif choice == "2":
            deposit(accounts)
        elif choice == "3":
            withdraw(accounts)
        elif choice == "4":
            check_balance(accounts)
        elif choice == "5":
            transaction_history(accounts)
        elif choice == "6":
            account_details(accounts)
        elif choice == "7":
            print("Thank you for using Python Banking System. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 7.")


if __name__ == "__main__":
    main()
