""" Build a BankAccount Class

Requirements:
1- Attributes
account_holder (required)
balance (required)
transaction_history (must be fully private and should not be accessed or modified from outside but it can accessed )
pin_code (must be fully private and cannot be accessed or modified from outside) 

2- Methods
deposit(amount) — adds money to the balance and records the transaction
withdraw(amount, pin) — subtracts money if PIN matches and records the transaction
show_balance(pin) — returns the current balance if PIN matches
show_transactions() — returns the transaction history
from_string(data_str) — class method that creates and returns a new BankAccount instance
validate_amount(amount) — static method that checks if an amount is valid

3- Validation & Encapsulation
Balance must be numeric and ≥ 0
PIN must be valid

4- Demonstrates
Create accounts using both the constructor and the class method
Perform deposits and withdrawals
Show that transaction_history and pin_code cannot be accessed from outside
Use the static method to validate amounts
﻿"""

class BankAccount:
    @classmethod
    def from_string(cls, data_str):
        holder, balance, pin = data_str.split(",")
        return cls(holder.strip(), float(balance), pin.strip())

    def __init__(self, account_holder, balance, pin_code):
        self.account_holder = account_holder
        self.balance = balance
        self.__transaction_history = []
        self.__pin_code = str(pin_code)

    def checkpin(self):
        attempts = 3
        while attempts > 0:
            user_pin = input("Please enter your pin sir: ")
            if user_pin == self.__pin_code:
                print("PIN accepted. Access granted.")
                return True
            attempts -= 1
            print(f"Wrong PIN. Attempts left: {attempts}")
        print("Card blocked. Too many wrong attempts.")
        return False

    def deposit(self, amount):
        BankAccount.validate_amount(amount)
        self.balance += amount
        self.__transaction_history.append(("deposit", amount))

    def withdraw(self, amount):
        BankAccount.validate_amount(amount)
        if amount > self.balance:
            raise ValueError("Insufficient funds")

        if self.checkpin():
            self.balance -= amount
            self.__transaction_history.append(("withdraw", amount))

    def show_balance(self):
        if self.checkpin():
            return self.balance

    def show_transactions(self):
        for tx in self.__transaction_history:
            print(tx)

    @staticmethod
    def validate_amount(amount):
        if not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")





acc1 = BankAccount("Ahmad", 500, "1234")
acc2 = BankAccount.from_string("Mohammad,1000,4321")


acc1.deposit(200)
acc1.withdraw(100)


acc2.deposit(500)
acc2.withdraw(300)

print(acc1.__transaction_history)
print(acc1.__pin_code)

BankAccount.validate_amount(100)


BankAccount.validate_amount(-50)     
BankAccount.validate_amount("100")   
acc1.show_transactions()
