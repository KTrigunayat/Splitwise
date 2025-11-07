"""
SplitSmart - Expense Splitter Application
A command-line application for managing shared expenses among groups of friends.
Implements Strategy Pattern for different split types and uses OOP principles.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Optional


class ISplitStrategy(ABC):
    
    @abstractmethod
    def calculate_shares(self, amount: float, involved: List['User'], details: Dict = None) -> Dict['User', float]:
        pass


class EqualSplit(ISplitStrategy):
    def calculate_shares(self, amount: float, involved: List['User'], details: Dict = None) -> Dict['User', float]:
        share = amount / len(involved)
        return {user: share for user in involved}


class PercentSplit(ISplitStrategy):
    def calculate_shares(self, amount: float, involved: List['User'], details: Dict = None) -> Dict['User', float]:
        percentages = details.get('percentages', {})
        return {user: amount * (percentages.get(user, 0) / 100) for user in involved}


class UnequalSplit(ISplitStrategy):
    
    
    def calculate_shares(self, amount: float, involved: List['User'], details: Dict = None) -> Dict['User', float]:
        
        shares = details.get('shares', {})
        return {user: shares.get(user, 0) for user in involved}

class User:
    
    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email
    
    def __repr__(self):
        return f"User({self.name})"
    
    def __eq__(self, other):
        return isinstance(other, User) and self.email == other.email
    
    def __hash__(self):
        return hash(self.email)


class Transaction(ABC):
    
    
    def __init__(self, description: str, amount: float, payer: User, involved_members: List[User]):
        self.description = description
        self.amount = amount
        self.payer = payer
        self.involved_members = involved_members
        self.timestamp = datetime.now()  # Record when transaction occurred
    
    @abstractmethod
    def update_balances(self, balances: Dict[User, Dict[User, float]]):
        pass


class Expense(Transaction):
    
    def __init__(self, description: str, amount: float, payer: User, 
                 involved_members: List[User], split_strategy: ISplitStrategy, details: Dict = None):
        super().__init__(description, amount, payer, involved_members)
        self.split_strategy = split_strategy
        self.details = details or {}
    
    def update_balances(self, balances: Dict[User, Dict[User, float]]):
        shares = self.split_strategy.calculate_shares(self.amount, self.involved_members, self.details)
        
        # Update balances for each user who owes money
        for user, share in shares.items():
            if user != self.payer:  # Payer doesn't owe themselves
                # Initialize nested dictionaries if they don't exist
                if user not in balances:
                    balances[user] = {}
                if self.payer not in balances[user]:
                    balances[user][self.payer] = 0
                # Add this share to what user owes the payer
                balances[user][self.payer] += share


class Settlement(Transaction):
    def __init__(self, description: str, amount: float, payer: User, payee: User):
        super().__init__(description, amount, payer, [payer, payee])
        self.payee = payee
    
    def update_balances(self, balances: Dict[User, Dict[User, float]]):
        # Check if the debt exists in the balance sheet
        if self.payer in balances and self.payee in balances[self.payer]:
            # Reduce the debt by the settlement amount
            balances[self.payer][self.payee] -= self.amount
            
            # If debt is paid off or overpaid, remove the entry
            if balances[self.payer][self.payee] <= 0:
                del balances[self.payer][self.payee]
            
            # If payer has no more debts, remove their entry entirely
            if not balances[self.payer]:
                del balances[self.payer]

class Group:
    
    
    def __init__(self, name: str):
        
        self.name = name
        self.members: List[User] = []  # All users in this group
        self.transactions: List[Transaction] = []  # History of all expenses and settlements
        self.balances: Dict[User, Dict[User, float]] = {}  # Current debt state: {debtor: {creditor: amount}}
    
    def add_member(self, user: User):
        
        if user not in self.members:
            self.members.append(user)
    
    def add_transaction(self, transaction: Transaction):
        
        self.transactions.append(transaction)
        transaction.update_balances(self.balances)
    
    def get_simplified_debts(self) -> List[tuple]:
        
        debts = []
        # Iterate through the balance dictionary structure
        for debtor, creditors in self.balances.items():
            for creditor, amount in creditors.items():
                if amount > 0:  # Only include positive debts
                    debts.append((debtor, creditor, round(amount, 2)))
        return debts


class SplitSmartApp:
    
    
    def __init__(self):
        self.users: Dict[str, User] = {}  # email -> User mapping
        self.groups: Dict[str, Group] = {}  # group_name -> Group mapping
    
    def main_menu(self):
        
        while True:
            # Display menu options
            print("\n" + "="*40)
            print("SplitSmart Menu")
            print("="*40)
            print("1. Add User")
            print("2. Create Group")
            print("3. Add Expense")
            print("4. View Debts")
            print("5. Settle Up")
            print("6. Exit")
            print("="*40)
            
            choice = input("Enter choice: ").strip()
            
            # Route to appropriate method based on user choice
            if choice == '1':
                self.add_user()
            elif choice == '2':
                self.create_group()
            elif choice == '3':
                self.add_expense()
            elif choice == '4':
                self.view_debts()
            elif choice == '5':
                self.settle_up()
            elif choice == '6':
                print("Exiting SplitSmart. Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")
    
    def add_user(self):
        """
        Create a new user and add them to the system.
        Prompts for name and email, validates uniqueness.
        """
        name = input("Enter user name: ").strip()
        email = input("Enter email: ").strip()
        
        # Check if user already exists (email must be unique)
        if email in self.users:
            print("User with this email already exists!")
            return
        
        # Create and store the new user
        user = User(name, email)
        self.users[email] = user
        print("User added successfully!")
    
    def create_group(self):
        group_name = input("Enter group name: ").strip()
        
        # Check if group name is already taken
        if group_name in self.groups:
            print("Group already exists!")
            return
        
        # Parse comma-separated email list
        members_input = input("Add members (comma separated emails): ").strip()
        member_emails = [email.strip() for email in members_input.split(',')]
        
        # Create group and add valid members
        group = Group(group_name)
        for email in member_emails:
            if email in self.users:
                group.add_member(self.users[email])
            else:
                print(f"User with email {email} not found. Skipping.")
        
        # Validate that at least one member was added
        if len(group.members) == 0:
            print("No valid members added. Group not created.")
            return
        
        # Store the group
        self.groups[group_name] = group
        print("Group created successfully!")
    
    def add_expense(self):
        group_name = input("Enter group name: ").strip()
        
        # Validate group exists
        if group_name not in self.groups:
            print("Group not found!")
            return
        
        group = self.groups[group_name]
        
        # Collect basic expense information
        description = input("Enter expense description: ").strip()
        amount = float(input("Enter total amount: ").strip())
        payer_email = input("Who paid (email)? ").strip()
        
        # Validate payer exists
        if payer_email not in self.users:
            print("Payer not found!")
            return
        
        payer = self.users[payer_email]
        
        # Determine split type and create appropriate strategy
        split_type = input("Split type (equal / unequal / percent): ").strip().lower()
        
        if split_type == 'equal':
            # Equal split: divide amount equally among all members
            strategy = EqualSplit()
            expense = Expense(description, amount, payer, group.members, strategy)
            
        elif split_type == 'percent':
            # Percentage split: collect percentage for each member
            percentages = {}
            for member in group.members:
                pct = float(input(f"Enter percentage for {member.name}: ").strip())
                percentages[member] = pct
            strategy = PercentSplit()
            expense = Expense(description, amount, payer, group.members, strategy, {'percentages': percentages})
            
        elif split_type == 'unequal':
            # Unequal split: collect specific amount for each member
            shares = {}
            for member in group.members:
                share = float(input(f"Enter amount for {member.name}: ").strip())
                shares[member] = share
            strategy = UnequalSplit()
            expense = Expense(description, amount, payer, group.members, strategy, {'shares': shares})
            
        else:
            print("Invalid split type!")
            return
        
        # Add the expense to the group (this updates balances automatically)
        group.add_transaction(expense)
        print("Expense recorded successfully!")
    
    def view_debts(self):
        group_name = input("Enter group name: ").strip()
        
        # Validate group exists
        if group_name not in self.groups:
            print("Group not found!")
            return
        
        group = self.groups[group_name]
        debts = group.get_simplified_debts()
        
        if not debts:
            print("No debts in this group!")
            return
        print("\nCurrent Debts:")
        for debtor, creditor, amount in debts:
            print(f"{debtor.name} owes {creditor.name} ₹{amount}")
    
    def settle_up(self):
        group_name = input("Enter group name: ").strip()
        if group_name not in self.groups:
            print("Group not found!")
            return
        
        group = self.groups[group_name]
        
        payer_email = input("Who is paying (email)? ").strip()
        payee_email = input("Who is receiving (email)? ").strip()
        amount = float(input("Enter settlement amount: ").strip())
        
        if payer_email not in self.users or payee_email not in self.users:
            print("User not found!")
            return
        
        payer = self.users[payer_email]
        payee = self.users[payee_email]
        
        settlement = Settlement("Settlement", amount, payer, payee)
        group.add_transaction(settlement)
        print("Settlement recorded successfully!")

if __name__ == "__main__":
    app = SplitSmartApp()
    app.main_menu()
