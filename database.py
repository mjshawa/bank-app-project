import sqlite3
from datetime import datetime
import random

DB_NAME = 'smb_bank.db'

def setup():
    """Initializes the database and tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Accounts Table (No change needed here)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            account_number TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            second_name TEXT NOT NULL,
            full_name TEXT NOT NULL,
            balance REAL DEFAULT 0.00
        )
    ''')
    
    # 2. Transactions Table - CRITICAL UPDATE
    # The 'operator_id' column is added to store the Agent ID (e.g., AGT100) 
    # or NULL if the client initiated it.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_number TEXT NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            timestamp TEXT NOT NULL,
            operator_id TEXT,  -- <-- NEW COLUMN: Stores Agent ID or NULL 
            FOREIGN KEY (account_number) REFERENCES accounts (account_number)
        )
    ''')

    conn.commit()
    conn.close()

def _generate_account_number():
    """Generates a unique 10-digit account number."""
    while True:
        # Simple 10-digit number generation
        new_num = str(random.randint(1000000000, 9999999999))
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT account_number FROM accounts WHERE account_number = ?", (new_num,))
        if cursor.fetchone() is None:
            conn.close()
            return new_num
        conn.close()

def create_new_account(first_name, second_name, initial_deposit):
    """Creates a new account and logs the initial deposit."""
    acc_num = _generate_account_number()
    full_name = f"{first_name} {second_name}"
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # 1. Create the account
        cursor.execute(
            "INSERT INTO accounts (account_number, first_name, second_name, full_name, balance) VALUES (?, ?, ?, ?, ?)",
            (acc_num, first_name, second_name, full_name, initial_deposit)
        )
        
        # 2. Log the initial deposit (No operator_id needed here, assumed client/internal)
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO transactions (account_number, type, amount, timestamp, operator_id) VALUES (?, ?, ?, ?, ?)",
            (acc_num, 'Initial Deposit', initial_deposit, timestamp, None)
        )
        
        conn.commit()
        return acc_num
    except sqlite3.Error as e:
        print(f"Database error during account creation: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

# CRITICAL CHANGE: Added operator_id to the function signature
def update_balance_and_log(account_number, amount, transaction_type, is_withdrawal=False, operator_id=None):
    """Updates account balance and logs a transaction, optionally with an operator ID."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT balance FROM accounts WHERE account_number = ?", (account_number,))
    result = cursor.fetchone()
    
    if result is None:
        conn.close()
        return False # Account not found
        
    current_balance = result[0]
    
    if is_withdrawal:
        if current_balance < amount:
            conn.close()
            return "Insufficient Funds"
        new_balance = current_balance - amount
        log_amount = -amount # Store withdrawal as negative for history
    else: # Deposit
        new_balance = current_balance + amount
        log_amount = amount

    try:
        # 1. Update the balance
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_number = ?",
            (new_balance, account_number)
        )
        
        # 2. Log the transaction - NOTE: Now includes operator_id
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO transactions (account_number, type, amount, timestamp, operator_id) VALUES (?, ?, ?, ?, ?)",
            (account_number, transaction_type, log_amount, timestamp, operator_id) # <-- operator_id is passed here
        )
        
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Database error during transaction: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def transfer_money(sender_acc, receiver_acc, amount):
    """Handles money transfer between two accounts."""
    if sender_acc == receiver_acc:
        return "Cannot transfer to the same account."

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        # 1. Check sender balance
        cursor.execute("SELECT balance FROM accounts WHERE account_number = ?", (sender_acc,))
        sender_result = cursor.fetchone()
        if not sender_result:
            return "Sender account not found."
        sender_balance = sender_result[0]
        
        if sender_balance < amount:
            return "Insufficient Funds"

        # 2. Check receiver existence
        cursor.execute("SELECT account_number FROM accounts WHERE account_number = ?", (receiver_acc,))
        if not cursor.fetchone():
            return "Receiver account not found."
        
        timestamp = datetime.now().isoformat()

        # 3. Debit Sender
        new_sender_balance = sender_balance - amount
        cursor.execute(
            "UPDATE accounts SET balance = ? WHERE account_number = ?",
            (new_sender_balance, sender_acc)
        )
        # Log Sender Debit (operator_id is None, assumed client-initiated)
        cursor.execute(
            "INSERT INTO transactions (account_number, type, amount, timestamp, operator_id) VALUES (?, ?, ?, ?, ?)",
            (sender_acc, 'Transfer Out', -amount, timestamp, None) 
        )

        # 4. Credit Receiver
        cursor.execute(
            "UPDATE accounts SET balance = balance + ? WHERE account_number = ?",
            (amount, receiver_acc)
        )
        # Log Receiver Credit (operator_id is None)
        cursor.execute(
            "INSERT INTO transactions (account_number, type, amount, timestamp, operator_id) VALUES (?, ?, ?, ?, ?)",
            (receiver_acc, 'Transfer In', amount, timestamp, None)
        )
        
        conn.commit()
        return "Success"
    
    except sqlite3.Error as e:
        print(f"Database error during transfer: {e}")
        conn.rollback()
        return "System error during transfer."
    finally:
        conn.close()

def get_account_info(account_number):
    """Retrieves account details."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT account_number, full_name, balance FROM accounts WHERE account_number = ?", 
        (account_number,)
    )
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'account_number': result[0],
            'full_name': result[1],
            'balance': result[2]
        }
    return None

# CRITICAL CHANGE: Updated to select the new operator_id column
def get_transaction_history(account_number):
    """Retrieves all transaction history for an account."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT type, amount, timestamp, operator_id FROM transactions WHERE account_number = ? ORDER BY timestamp DESC", 
        (account_number,)
    )
    history = cursor.fetchall()
    conn.close()
    
    # Map the results to a list of dictionaries
    return [{
        'type': row[0], 
        'amount': row[1], 
        'timestamp': row[2],
        'operator_id': row[3] # <-- New field
    } for row in history]

def get_all_accounts_info():
    """Retrieves account number, full name, and balance for all accounts."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT account_number, full_name, balance FROM accounts ORDER BY account_number ASC")
    accounts = cursor.fetchall()
    conn.close()
    
    return [{
        'account_number': row[0],
        'full_name': row[1],
        'balance': row[2]
    } for row in accounts]

if __name__ == '__main__':
    # Initial setup run when executing this file directly
    setup()
    print("Database setup complete.")