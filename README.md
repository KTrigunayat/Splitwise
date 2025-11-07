# 💰 SplitSmart - Expense Splitter Application

A command-line application for managing shared expenses among groups of friends, similar to Splitwise. Built with Python using object-oriented design principles and SOLID architecture.

## Features

- **User Management**: Create users with name and email
- **Group Management**: Organize users into groups for shared expenses
- **Flexible Expense Splitting**: Support for multiple split types:
  - Equal split (divide evenly)
  - Percentage-based split
  - Unequal/custom amount split
- **Debt Tracking**: Automatic calculation and tracking of who owes whom
- **Settlement**: Record payments to settle outstanding debts
- **Menu-Based Interface**: Simple text-based UI for easy interaction

## Project Structure

The project contains three implementations with varying levels of architectural complexity:

- `selfcode.py` - Basic implementation with core functionality
- `split.py` - Enhanced version with improved architecture
- `splitsmart.py` - Full SOLID principles implementation with dependency injection

## Requirements

- Python 3.7 or higher
- No external dependencies required

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Run the application:

```bash
python splitsmart.py
```

## Usage

### Main Menu Options

```
1. Add User
2. Create Group
3. Add Expense
4. View Debts
5. Settle Up
6. Exit
```

### Example Workflow

1. **Add Users**
   ```
   Enter choice: 1
   Enter user name: Alice
   Enter email: alice@example.com
   User added successfully!
   ```

2. **Create a Group**
   ```
   Enter choice: 2
   Enter group name: Goa Trip
   Add members (comma separated emails): alice@example.com, bob@example.com, carol@example.com
   Group created successfully!
   ```

3. **Add an Expense**
   ```
   Enter choice: 3
   Enter group name: Goa Trip
   Enter expense description: Dinner
   Enter total amount: 2400
   Who paid (email)? bob@example.com
   Split type (equal / unequal / percent): equal
   Expense recorded successfully!
   ```

4. **View Debts**
   ```
   Enter choice: 4
   Enter group name: Goa Trip
   
   Current Debts:
   Alice owes Bob ₹800
   Carol owes Bob ₹800
   ```

5. **Settle Up**
   ```
   Enter choice: 5
   Enter group name: Goa Trip
   Who is paying (email)? alice@example.com
   Who is receiving (email)? bob@example.com
   Enter settlement amount: 800
   Settlement recorded successfully!
   ```

## Architecture

The application follows SOLID principles:

- **Single Responsibility Principle (SRP)**: Each class has one clear responsibility
- **Open/Closed Principle (OCP)**: Split strategies can be extended without modifying existing code
- **Liskov Substitution Principle (LSP)**: Transaction subclasses are interchangeable
- **Interface Segregation Principle (ISP)**: Focused interfaces for specific operations
- **Dependency Inversion Principle (DIP)**: High-level modules depend on abstractions

### Key Components

- **Domain Models**: User, Group, Transaction (Expense, Settlement)
- **Split Strategies**: EqualSplit, PercentSplit, UnequalSplit
- **Services**: UserService, GroupService, ExpenseService, SettlementService
- **Repositories**: InMemoryUserRepository, InMemoryGroupRepository
- **Controllers**: UserController, GroupController, ExpenseController, SettlementController

## Design Patterns

- **Strategy Pattern**: For different expense split calculations
- **Repository Pattern**: For data storage abstraction
- **Dependency Injection**: For loose coupling between components

## Class Diagram

See `Software Design Activities.md` for the complete UML class diagram showing relationships between all components.

## Testing

The application is designed with testability in mind. All core classes and methods can be unit tested independently due to the dependency injection architecture.

## Future Enhancements

- Data persistence (JSON save/load functionality)
- Advanced debt simplification algorithms
- Multi-currency support
- Export reports
- Web interface

## License

This project is created for educational purposes as part of a software design assignment.

## Author

Assignment 1: SplitSmart, the Expense Splitter
