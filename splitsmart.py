"""
SplitSmart - Expense Splitter Application
A command-line application for managing shared expenses among groups of friends.
Refactored to follow SOLID principles:
- Single Responsibility Principle (SRP)
- Open/Closed Principle (OCP)
- Liskov Substitution Principle (LSP)
- Interface Segregation Principle (ISP)
- Dependency Inversion Principle (DIP)
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Optional, Protocol


# ============================================================================
# INTERFACES - Following Interface Segregation Principle (ISP)
# ============================================================================

class ISplitStrategy(ABC):
    """
    Interface for split calculation strategies.
    Follows OCP: Open for extension (new strategies), closed for modification.
    """
    
    @abstractmethod
    def calculate_shares(self, amount: float, involved: List['User'], details: Dict = None) -> Dict['User', float]:
        """Calculate how much each user should pay."""
        pass


class IBalanceManager(ABC):
    """
    Interface for balance management operations.
    Separates balance logic from transaction logic (ISP).
    """
    
    @abstractmethod
    def update_balance(self, balances: Dict['User', Dict['User', float]], 
                      debtor: 'User', creditor: 'User', amount: float):
        """Update balance between two users."""
        pass
    
    @abstractmethod
    def reduce_balance(self, balances: Dict['User', Dict['User', float]], 
                      debtor: 'User', creditor: 'User', amount: float):
        """Reduce debt between two users."""
        pass


class IUserRepository(ABC):
    """
    Interface for user storage operations.
    Follows DIP: High-level code depends on abstraction, not concrete implementation.
    """
    
    @abstractmethod
    def add(self, user: 'User') -> bool:
        """Add a user to the repository."""
        pass
    
    @abstractmethod
    def get_by_email(self, email: str) -> Optional['User']:
        """Retrieve user by email."""
        pass
    
    @abstractmethod
    def exists(self, email: str) -> bool:
        """Check if user exists."""
        pass


class IGroupRepository(ABC):
    """Interface for group storage operations."""
    
    @abstractmethod
    def add(self, group: 'Group') -> bool:
        """Add a group to the repository."""
        pass
    
    @abstractmethod
    def get_by_name(self, name: str) -> Optional['Group']:
        """Retrieve group by name."""
        pass
    
    @abstractmethod
    def exists(self, name: str) -> bool:
        """Check if group exists."""
        pass


class IInputHandler(ABC):
    """Interface for handling user input (ISP)."""
    
    @abstractmethod
    def get_input(self, prompt: str) -> str:
        """Get string input from user."""
        pass
    
    @abstractmethod
    def get_float_input(self, prompt: str) -> float:
        """Get float input from user."""
        pass


class IOutputHandler(ABC):
    """Interface for handling output display (ISP)."""
    
    @abstractmethod
    def display(self, message: str):
        """Display a message."""
        pass
    
    @abstractmethod
    def display_debts(self, debts: List[tuple]):
        """Display list of debts."""
        pass


# ============================================================================
# DOMAIN MODELS - Single Responsibility Principle (SRP)
# ============================================================================

class User:
    """
    Represents a user. 
    SRP: Only responsible for user data and identity.
    """
    
    def __init__(self, name: str, email: str):
        self._name = name
        self._email = email
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def email(self) -> str:
        return self._email
    
    def __repr__(self):
        return f"User({self.name})"
    
    def __eq__(self, other):
        return isinstance(other, User) and self.email == other.email
    
    def __hash__(self):
        return hash(self.email)


# ============================================================================
# SPLIT STRATEGIES - Open/Closed Principle (OCP)
# ============================================================================

class EqualSplit(ISplitStrategy):
    """Equal split strategy. Can add new strategies without modifying existing code."""
    
    def calculate_shares(self, amount: float, involved: List[User], details: Dict = None) -> Dict[User, float]:
        share = amount / len(involved)
        return {user: share for user in involved}


class PercentSplit(ISplitStrategy):
    """Percentage-based split strategy."""
    
    def calculate_shares(self, amount: float, involved: List[User], details: Dict = None) -> Dict[User, float]:
        percentages = details.get('percentages', {}) if details else {}
        return {user: amount * (percentages.get(user, 0) / 100) for user in involved}


class UnequalSplit(ISplitStrategy):
    """Custom amount split strategy."""
    
    def calculate_shares(self, amount: float, involved: List[User], details: Dict = None) -> Dict[User, float]:
        shares = details.get('shares', {}) if details else {}
        return {user: shares.get(user, 0) for user in involved}


# ============================================================================
# BALANCE MANAGER - Single Responsibility Principle (SRP)
# ============================================================================

class BalanceManager(IBalanceManager):
    """
    Manages balance calculations and updates.
    SRP: Only responsible for balance operations.
    """
    
    def update_balance(self, balances: Dict[User, Dict[User, float]], 
                      debtor: User, creditor: User, amount: float):
        """Add debt from debtor to creditor."""
        if debtor not in balances:
            balances[debtor] = {}
        if creditor not in balances[debtor]:
            balances[debtor][creditor] = 0
        balances[debtor][creditor] += amount
    
    def reduce_balance(self, balances: Dict[User, Dict[User, float]], 
                      debtor: User, creditor: User, amount: float):
        """Reduce debt from debtor to creditor."""
        if debtor in balances and creditor in balances[debtor]:
            balances[debtor][creditor] -= amount
            if balances[debtor][creditor] <= 0:
                del balances[debtor][creditor]
            if not balances[debtor]:
                del balances[debtor]


# ============================================================================
# TRANSACTIONS - Liskov Substitution Principle (LSP)
# ============================================================================

class Transaction(ABC):
    """
    Base transaction class.
    LSP: All subclasses can be used interchangeably.
    """
    
    def __init__(self, description: str, amount: float, payer: User, involved_members: List[User]):
        self._description = description
        self._amount = amount
        self._payer = payer
        self._involved_members = involved_members
        self._timestamp = datetime.now()
    
    @property
    def description(self) -> str:
        return self._description
    
    @property
    def amount(self) -> float:
        return self._amount
    
    @property
    def payer(self) -> User:
        return self._payer
    
    @property
    def involved_members(self) -> List[User]:
        return self._involved_members
    
    @property
    def timestamp(self) -> datetime:
        return self._timestamp
    
    @abstractmethod
    def apply(self, balances: Dict[User, Dict[User, float]], balance_manager: IBalanceManager):
        """Apply transaction to balances. LSP: All subclasses must implement."""
        pass


class Expense(Transaction):
    """
    Expense transaction.
    LSP: Can substitute Transaction without breaking functionality.
    DIP: Depends on ISplitStrategy abstraction, not concrete implementation.
    """
    
    def __init__(self, description: str, amount: float, payer: User, 
                 involved_members: List[User], split_strategy: ISplitStrategy, details: Dict = None):
        super().__init__(description, amount, payer, involved_members)
        self._split_strategy = split_strategy
        self._details = details or {}
    
    def apply(self, balances: Dict[User, Dict[User, float]], balance_manager: IBalanceManager):
        """Apply expense by calculating shares and updating balances."""
        shares = self._split_strategy.calculate_shares(self.amount, self.involved_members, self._details)
        
        for user, share in shares.items():
            if user != self.payer:
                balance_manager.update_balance(balances, user, self.payer, share)


class Settlement(Transaction):
    """
    Settlement transaction.
    LSP: Can substitute Transaction without breaking functionality.
    """
    
    def __init__(self, description: str, amount: float, payer: User, payee: User):
        super().__init__(description, amount, payer, [payer, payee])
        self._payee = payee
    
    @property
    def payee(self) -> User:
        return self._payee
    
    def apply(self, balances: Dict[User, Dict[User, float]], balance_manager: IBalanceManager):
        """Apply settlement by reducing debt."""
        balance_manager.reduce_balance(balances, self.payer, self.payee, self.amount)


# ============================================================================
# GROUP - Single Responsibility Principle (SRP)
# ============================================================================

class Group:
    """
    Represents a group of users.
    SRP: Only responsible for group data and member management.
    DIP: Depends on IBalanceManager abstraction.
    """
    
    def __init__(self, name: str, balance_manager: IBalanceManager):
        self._name = name
        self._members: List[User] = []
        self._transactions: List[Transaction] = []
        self._balances: Dict[User, Dict[User, float]] = {}
        self._balance_manager = balance_manager
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def members(self) -> List[User]:
        return self._members.copy()
    
    @property
    def transactions(self) -> List[Transaction]:
        return self._transactions.copy()
    
    def add_member(self, user: User):
        """Add a member to the group."""
        if user not in self._members:
            self._members.append(user)
    
    def add_transaction(self, transaction: Transaction):
        """Add and apply a transaction."""
        self._transactions.append(transaction)
        transaction.apply(self._balances, self._balance_manager)
    
    def get_debts(self) -> List[tuple]:
        """Get all current debts."""
        debts = []
        for debtor, creditors in self._balances.items():
            for creditor, amount in creditors.items():
                if amount > 0:
                    debts.append((debtor, creditor, round(amount, 2)))
        return debts


# ============================================================================
# REPOSITORIES - Single Responsibility Principle (SRP)
# ============================================================================

class InMemoryUserRepository(IUserRepository):
    """
    In-memory user storage.
    SRP: Only responsible for user storage operations.
    """
    
    def __init__(self):
        self._users: Dict[str, User] = {}
    
    def add(self, user: User) -> bool:
        if user.email in self._users:
            return False
        self._users[user.email] = user
        return True
    
    def get_by_email(self, email: str) -> Optional[User]:
        return self._users.get(email)
    
    def exists(self, email: str) -> bool:
        return email in self._users


class InMemoryGroupRepository(IGroupRepository):
    """
    In-memory group storage.
    SRP: Only responsible for group storage operations.
    """
    
    def __init__(self):
        self._groups: Dict[str, Group] = {}
    
    def add(self, group: Group) -> bool:
        if group.name in self._groups:
            return False
        self._groups[group.name] = group
        return True
    
    def get_by_name(self, name: str) -> Optional[Group]:
        return self._groups.get(name)
    
    def exists(self, name: str) -> bool:
        return name in self._groups


# ============================================================================
# INPUT/OUTPUT HANDLERS - Single Responsibility Principle (SRP)
# ============================================================================

class ConsoleInputHandler(IInputHandler):
    """
    Console input handler.
    SRP: Only responsible for getting user input.
    """
    
    def get_input(self, prompt: str) -> str:
        return input(prompt).strip()
    
    def get_float_input(self, prompt: str) -> float:
        return float(input(prompt).strip())


class ConsoleOutputHandler(IOutputHandler):
    """
    Console output handler.
    SRP: Only responsible for displaying output.
    """
    
    def display(self, message: str):
        print(message)
    
    def display_debts(self, debts: List[tuple]):
        if not debts:
            self.display("No debts in this group!")
            return
        
        self.display("\nCurrent Debts:")
        for debtor, creditor, amount in debts:
            self.display(f"{debtor.name} owes {creditor.name} ₹{amount}")


# ============================================================================
# USE CASES / SERVICES - Single Responsibility Principle (SRP)
# ============================================================================

class UserService:
    """
    User management service.
    SRP: Only handles user-related operations.
    DIP: Depends on IUserRepository abstraction.
    """
    
    def __init__(self, user_repository: IUserRepository):
        self._user_repository = user_repository
    
    def create_user(self, name: str, email: str) -> Optional[User]:
        """Create a new user."""
        if self._user_repository.exists(email):
            return None
        
        user = User(name, email)
        if self._user_repository.add(user):
            return user
        return None
    
    def get_user(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self._user_repository.get_by_email(email)


class GroupService:
    """
    Group management service.
    SRP: Only handles group-related operations.
    DIP: Depends on abstractions.
    """
    
    def __init__(self, group_repository: IGroupRepository, 
                 user_repository: IUserRepository, balance_manager: IBalanceManager):
        self._group_repository = group_repository
        self._user_repository = user_repository
        self._balance_manager = balance_manager
    
    def create_group(self, name: str, member_emails: List[str]) -> Optional[Group]:
        """Create a new group with members."""
        if self._group_repository.exists(name):
            return None
        
        group = Group(name, self._balance_manager)
        
        for email in member_emails:
            user = self._user_repository.get_by_email(email)
            if user:
                group.add_member(user)
        
        if len(group.members) == 0:
            return None
        
        if self._group_repository.add(group):
            return group
        return None
    
    def get_group(self, name: str) -> Optional[Group]:
        """Get group by name."""
        return self._group_repository.get_by_name(name)


class ExpenseService:
    """
    Expense management service.
    SRP: Only handles expense-related operations.
    """
    
    def __init__(self):
        self._strategies = {
            'equal': EqualSplit(),
            'percent': PercentSplit(),
            'unequal': UnequalSplit()
        }
    
    def add_expense(self, group: Group, description: str, amount: float, 
                   payer: User, split_type: str, details: Dict = None) -> bool:
        """Add an expense to a group."""
        strategy = self._strategies.get(split_type)
        if not strategy:
            return False
        
        expense = Expense(description, amount, payer, group.members, strategy, details)
        group.add_transaction(expense)
        return True


class SettlementService:
    """
    Settlement management service.
    SRP: Only handles settlement operations.
    """
    
    def settle_debt(self, group: Group, payer: User, payee: User, amount: float) -> bool:
        """Record a settlement between two users."""
        settlement = Settlement("Settlement", amount, payer, payee)
        group.add_transaction(settlement)
        return True


# ============================================================================
# CONTROLLERS - Single Responsibility Principle (SRP)
# ============================================================================

class UserController:
    """
    Handles user-related UI interactions.
    SRP: Only responsible for user UI flow.
    DIP: Depends on abstractions.
    """
    
    def __init__(self, user_service: UserService, 
                 input_handler: IInputHandler, output_handler: IOutputHandler):
        self._user_service = user_service
        self._input = input_handler
        self._output = output_handler
    
    def add_user(self):
        """Handle add user flow."""
        name = self._input.get_input("Enter user name: ")
        email = self._input.get_input("Enter email: ")
        
        user = self._user_service.create_user(name, email)
        if user:
            self._output.display("User added successfully!")
        else:
            self._output.display("User with this email already exists!")


class GroupController:
    """
    Handles group-related UI interactions.
    SRP: Only responsible for group UI flow.
    """
    
    def __init__(self, group_service: GroupService, 
                 input_handler: IInputHandler, output_handler: IOutputHandler):
        self._group_service = group_service
        self._input = input_handler
        self._output = output_handler
    
    def create_group(self):
        """Handle create group flow."""
        group_name = self._input.get_input("Enter group name: ")
        members_input = self._input.get_input("Add members (comma separated emails): ")
        member_emails = [email.strip() for email in members_input.split(',')]
        
        group = self._group_service.create_group(group_name, member_emails)
        if group:
            self._output.display("Group created successfully!")
        else:
            self._output.display("Failed to create group!")
    
    def view_debts(self):
        """Handle view debts flow."""
        group_name = self._input.get_input("Enter group name: ")
        group = self._group_service.get_group(group_name)
        
        if not group:
            self._output.display("Group not found!")
            return
        
        debts = group.get_debts()
        self._output.display_debts(debts)


class ExpenseController:
    """
    Handles expense-related UI interactions.
    SRP: Only responsible for expense UI flow.
    """
    
    def __init__(self, group_service: GroupService, user_service: UserService,
                 expense_service: ExpenseService, input_handler: IInputHandler, 
                 output_handler: IOutputHandler):
        self._group_service = group_service
        self._user_service = user_service
        self._expense_service = expense_service
        self._input = input_handler
        self._output = output_handler
    
    def add_expense(self):
        """Handle add expense flow."""
        group_name = self._input.get_input("Enter group name: ")
        group = self._group_service.get_group(group_name)
        
        if not group:
            self._output.display("Group not found!")
            return
        
        description = self._input.get_input("Enter expense description: ")
        amount = self._input.get_float_input("Enter total amount: ")
        payer_email = self._input.get_input("Who paid (email)? ")
        
        payer = self._user_service.get_user(payer_email)
        if not payer:
            self._output.display("Payer not found!")
            return
        
        split_type = self._input.get_input("Split type (equal / unequal / percent): ").lower()
        details = self._collect_split_details(split_type, group.members)
        
        if self._expense_service.add_expense(group, description, amount, payer, split_type, details):
            self._output.display("Expense recorded successfully!")
        else:
            self._output.display("Invalid split type!")
    
    def _collect_split_details(self, split_type: str, members: List[User]) -> Optional[Dict]:
        """Collect additional details based on split type."""
        if split_type == 'percent':
            percentages = {}
            for member in members:
                pct = self._input.get_float_input(f"Enter percentage for {member.name}: ")
                percentages[member] = pct
            return {'percentages': percentages}
        elif split_type == 'unequal':
            shares = {}
            for member in members:
                share = self._input.get_float_input(f"Enter amount for {member.name}: ")
                shares[member] = share
            return {'shares': shares}
        return None


class SettlementController:
    """
    Handles settlement-related UI interactions.
    SRP: Only responsible for settlement UI flow.
    """
    
    def __init__(self, group_service: GroupService, user_service: UserService,
                 settlement_service: SettlementService, input_handler: IInputHandler, 
                 output_handler: IOutputHandler):
        self._group_service = group_service
        self._user_service = user_service
        self._settlement_service = settlement_service
        self._input = input_handler
        self._output = output_handler
    
    def settle_up(self):
        """Handle settle up flow."""
        group_name = self._input.get_input("Enter group name: ")
        group = self._group_service.get_group(group_name)
        
        if not group:
            self._output.display("Group not found!")
            return
        
        payer_email = self._input.get_input("Who is paying (email)? ")
        payee_email = self._input.get_input("Who is receiving (email)? ")
        amount = self._input.get_float_input("Enter settlement amount: ")
        
        payer = self._user_service.get_user(payer_email)
        payee = self._user_service.get_user(payee_email)
        
        if not payer or not payee:
            self._output.display("User not found!")
            return
        
        if self._settlement_service.settle_debt(group, payer, payee, amount):
            self._output.display("Settlement recorded successfully!")


# ============================================================================
# MAIN APPLICATION - Dependency Injection Container
# ============================================================================

class SplitSmartApp:
    """
    Main application orchestrator.
    DIP: All dependencies are injected, not created internally.
    """
    
    def __init__(self):
        # Initialize dependencies (Dependency Injection)
        self._input_handler = ConsoleInputHandler()
        self._output_handler = ConsoleOutputHandler()
        
        self._user_repository = InMemoryUserRepository()
        self._group_repository = InMemoryGroupRepository()
        self._balance_manager = BalanceManager()
        
        self._user_service = UserService(self._user_repository)
        self._group_service = GroupService(self._group_repository, self._user_repository, self._balance_manager)
        self._expense_service = ExpenseService()
        self._settlement_service = SettlementService()
        
        self._user_controller = UserController(self._user_service, self._input_handler, self._output_handler)
        self._group_controller = GroupController(self._group_service, self._input_handler, self._output_handler)
        self._expense_controller = ExpenseController(self._group_service, self._user_service, 
                                                     self._expense_service, self._input_handler, self._output_handler)
        self._settlement_controller = SettlementController(self._group_service, self._user_service,
                                                           self._settlement_service, self._input_handler, self._output_handler)
    
    def run(self):
        """Main application loop."""
        while True:
            self._display_menu()
            choice = self._input_handler.get_input("Enter choice: ")
            
            if choice == '1':
                self._user_controller.add_user()
            elif choice == '2':
                self._group_controller.create_group()
            elif choice == '3':
                self._expense_controller.add_expense()
            elif choice == '4':
                self._group_controller.view_debts()
            elif choice == '5':
                self._settlement_controller.settle_up()
            elif choice == '6':
                self._output_handler.display("Exiting SplitSmart. Goodbye!")
                break
            else:
                self._output_handler.display("Invalid choice. Please try again.")
    
    def _display_menu(self):
        """Display the main menu."""
        self._output_handler.display("\n" + "="*40)
        self._output_handler.display("SplitSmart Menu")
        self._output_handler.display("="*40)
        self._output_handler.display("1. Add User")
        self._output_handler.display("2. Create Group")
        self._output_handler.display("3. Add Expense")
        self._output_handler.display("4. View Debts")
        self._output_handler.display("5. Settle Up")
        self._output_handler.display("6. Exit")
        self._output_handler.display("="*40)


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    app = SplitSmartApp()
    app.run()
