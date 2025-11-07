# 💰 Assignment 1: SplitSmart, the Expense Splitter

### Problem Description

You are tasked with designing a command-line application that helps groups of friends manage shared expenses and settle balances, similar to *Splitwise*. 

Through this assignment, you will practice object-oriented modeling, class relationships (composition, inheritance), menu-driven interaction, and unit testing. You will also explore how to design and implement a split algorithm that supports multiple types of expense splits: equal, unequal and percentage.

###  Requirements

| Feature | Description |
| ----- | ----- |
| **Users** | Allow creation of new users with attributes such as name and email. |
| **Groups** | Each group has a unique name and contains one or more group members. Multiple expenses can be added to a group. |
| **Expenses** | Add a new expense to a group by specifying who paid, the total amount, the members involved, and the **split type** (equal, unequal or percentage). The system should calculate and record each member’s share based on the chosen split type. |
| **Debt Tracking** | Maintain a record of who owes whom and how much within each group. For every expense added or settlement made, the system should update debts and overall balances. The algorithm to be used for updating debts is explained below. |
| **Debt Update Algorithm (part of Debt Tracking)** | Design an algorithm to update debts between members each time an expense is added. This involves determining who owes whom and by how much, ensuring debts are simplified within the group. For example, A owes B ₹200 and B owes C ₹200 → A owes C ₹200. |
| **Settlement** | Allow members to record payments that settle up outstanding debts between users. |
| **Menu-Based Interaction** | Provide a text-based interface that continuously displays options until the user chooses to exit. |
| **Unit Testing** | Write test cases for all core classes and methods to verify correctness of operations such as expense addition, splitting, and debt updates. |
| **Optional Features** | Implement data persistence (Save/Load JSON to keep track of and restore users, groups, expenses etc.) |

###  User Interaction

The program should provide a simple, text-based interface that continuously prompts the user for actions until they choose to exit. When users add an expense, they should specify:

* The **group**  
* The **payer**  
* The **total amount**  
* The **members involved**  
* The **split type**, and if applicable, the exact shares, percentages, or unequal amounts

After each added expense or settlement, the updated debts should be displayed.

###  Example Menu

`SplitSmart Menu`  
`1. Add User`  
`2. Create Group`  
`3. Add Expense`  
`4. View Debts`  
`5. Settle Up`  
`6. Save / Load Data`  
`7. Exit`

###  Example Interaction

`Enter choice: 1`  
`Enter user name: Alice`  
`Enter email: alice@example.com`  
`User added successfully!`

`Enter choice: 2`  
`Enter group name: Goa Trip`  
`Add members (comma separated): Alice, Bob, Carol`  
`Group created successfully!`

`Enter choice: 3`  
`Enter group name: Goa Trip`  
`Enter expense description: Dinner`  
`Enter total amount: 2400`  
`Who paid? Bob`  
`Split type (equal / unequal / percent / shares): equal`  
`Expense recorded successfully!`

`Enter choice: 4`  
`Current Debts:`  
`Alice owes Bob ₹800`  
`Carol owes Bob ₹800`


### Mermaid Chart Code
classDiagram
    direction LR

    %% Classes
    class SplitSmartApp {
        - users: List
        - groups: List
        + mainMenu()
        + addUser()
        + createGroup()
        + addExpense()
        + viewDebts()
        + settleUp()
    }

    class User {
        - name: String
        - email: String
    }

    class Group {
        - name: String
        - members: List
        - transactions: List
        - balances: Map
        + addMember(user: User)
        + addTransaction(transaction: Transaction)
        + getSimplifiedDebts(): List
    }

    class Transaction_Abstract {
        - description: String
        - amount: Double
        - payer: User
        - involvedMembers: List
        - timestamp: DateTime
        + updateBalances(balances: Map)
    }

    class Expense {
        - splitStrategy: ISplitStrategy_Interface
        + updateBalances(balances: Map)
    }

    class Settlement {
        - payee: User
        + updateBalances(balances: Map)
    }

    class ISplitStrategy_Interface {
        + calculateShares(amount: Double, involved: List, details: Map) : Map
    }

    class EqualSplit {
        + calculateShares(amount: Double, involved: List, details: Map) : Map
    }

    class PercentSplit {
        - percentages: Map
        + calculateShares(amount: Double, involved: List, details: Map) : Map
    }

    class UnequalSplit {
        - shares: Map
        + calculateShares(amount: Double, involved: List, details: Map) : Map
    }

    %% Relationships
    SplitSmartApp "1" o-- "many" User : manages
    SplitSmartApp "1" o-- "many" Group : manages

    Group "1" *-- "1..*" User : hasMembers
    Group "1" *-- "0..*" Transaction_Abstract : hasTransactions

    Transaction_Abstract <|-- Expense
    Transaction_Abstract <|-- Settlement

    Expense "1" *-- "1" ISplitStrategy_Interface : uses

    ISplitStrategy_Interface <|.. EqualSplit
    ISplitStrategy_Interface <|.. PercentSplit
    ISplitStrategy_Interface <|.. UnequalSplit

    Transaction_Abstract "1" -- "1" User : payer
    Transaction_Abstract "1" -- "1..*" User : involvedMembers
    Settlement "1" -- "1" User : payee
