import sqlite3
import random
from typing import Optional, List, Dict
from datetime import datetime

DB_NAME = 'bank_system.db'

def init_db():
    """Initializes the database and creates the 'accounts' and 'transactions' tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Accounts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            account_number TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            second_name TEXT NOT NULL,
            balance REAL NOT NULL
        )
    ''')
    
    # 2. Transactions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_number TEXT NOT NULL,
            type TEXT NOT NULL, -- 'Deposit', 'Withdrawal', 'Transfer_Out', 'Transfer_In'
            amount REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            related_account TEXT, -- Used for transfers
            FOREIGN KEY (account_number) REFERENCES accounts (account_number)
        )
    ''')
    
    conn.commit()
    conn.close()

def generate_unique_account_number() -> str:
    """Generates a unique 10-digit account number."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    while True:
        new_acc_num = str(random.randint(1000000000, 9999999999))
        cursor.execute("SELECT account_number FROM accounts WHERE account_number=?", (new_acc_num,))
        if cursor.fetchone() is None:
            conn.close()
            return new_acc_num

def create_new_account(first_name: str, second_name: str, initial_deposit: float) -> Optional[str]:
    """Creates a new account and logs the initial deposit as a transaction."""
    account_number = generate_unique_account_number()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        # 1. Insert into accounts table
        cursor.execute('''
            INSERT INTO accounts (account_number, first_name, second_name, balance)
            VALUES (?, ?, ?, ?)
        ''', (account_number, first_name, second_name, initial_deposit))
        
        # 2. Log initial deposit transaction
        _log_transaction(cursor, account_number, 'Deposit', initial_deposit, related_account="INITIAL")
        
        conn.commit()
        return account_number
    except Exception as e:
        print(f"Database Error: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def get_account_info(account_number: str) -> Optional[Dict]:
    """Retrieves account holder name and balance."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT first_name, second_name, balance FROM accounts WHERE account_number=?", 
        (account_number,)
    )
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'first_name': result[0],
            'second_name': result[1],
            'full_name': f"{result[0]} {result[1]}",
            'balance': result[2]
        }
    return None

def _log_transaction(cursor, account_number: str, type: str, amount: float, related_account: Optional[str] = None):
    """Helper to log a transaction."""
    cursor.execute('''
        INSERT INTO transactions (account_number, type, amount, related_account)
        VALUES (?, ?, ?, ?)
    ''', (account_number, type, amount, related_account))

def update_balance_and_log(account_number: str, amount: float, type: str, related_account: Optional[str] = None) -> bool:
    """Updates balance and logs transaction for Deposit/Withdrawal."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        current_balance = get_account_info(account_number)['balance']
        
        if type == 'Deposit':
            new_balance = current_balance + amount
        elif type == 'Withdrawal':
            if current_balance < amount:
                return False # Insufficient Funds
            new_balance = current_balance - amount
        else:
            raise ValueError("Invalid transaction type for update_balance_and_log")

        # 1. Update Balance
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_number = ?", 
            (new_balance, account_number)
        )
        
        # 2. Log Transaction
        _log_transaction(cursor, account_number, type, amount, related_account)
        
        conn.commit()
        return True
    except TypeError:
        # Account not found
        return False
    except Exception as e:
        print(f"Transaction Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def transfer_money(sender_acc: str, receiver_acc: str, amount: float) -> str:
    """Handles the transfer of money between two accounts."""
    if sender_acc == receiver_acc:
        return "Cannot transfer to the same account."
        
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        sender_info = get_account_info(sender_acc)
        receiver_info = get_account_info(receiver_acc)
        
        if not sender_info:
            return "Sender account not found."
        if not receiver_info:
            return "Receiver account not found."
        if sender_info['balance'] < amount:
            return "Insufficient funds."
        
        # 1. Deduct from sender
        new_sender_balance = sender_info['balance'] - amount
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_number = ?", 
            (new_sender_balance, sender_acc)
        )
        _log_transaction(cursor, sender_acc, 'Transfer_Out', -amount, receiver_acc) # Log transfer out
        
        # 2. Add to receiver
        new_receiver_balance = receiver_info['balance'] + amount
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_number = ?", 
            (new_receiver_balance, receiver_acc)
        )
        _log_transaction(cursor, receiver_acc, 'Transfer_In', amount, sender_acc) # Log transfer in
        
        conn.commit()
        return "Success"
        
    except Exception as e:
        print(f"Transfer Error: {e}")
        conn.rollback()
        return "A system error occurred during transfer."
    finally:
        conn.close()

def get_transaction_history(account_number: str) -> List[Dict]:
    """Retrieves the transaction history for a given account."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT type, amount, timestamp, related_account FROM transactions WHERE account_number = ? ORDER BY timestamp DESC", 
        (account_number,)
    )
    history = []
    for row in cursor.fetchall():
        history.append({
            'type': row[0],
            'amount': row[1],
            'timestamp': row[2],
            'related_account': row[3]
        })
    conn.close()
    return history

def get_all_accounts_info() -> List[Dict]:
    """(Admin function) Retrieves all accounts."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT account_number, first_name, second_name, balance FROM accounts"
    )
    accounts = []
    for row in cursor.fetchall():
        accounts.append({
            'account_number': row[0],
            'full_name': f"{row[1]} {row[2]}",
            'balance': row[3]
        })
    conn.close()
    return accounts

# Initialize the database when the script is imported/run
init_db()
