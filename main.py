from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
#from kivymd.uix.manager import MDScreenManager
# NEW, correct line
from kivy.uix.screenmanager import ScreenManager
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.list import OneLineListItem
from kivy.lang import Builder
from kivy.properties import ObjectProperty, StringProperty, NumericProperty
from kivy.clock import Clock
import database # Import the updated database logic

# KivyMD Design Language (KV) for ALL screens
KV = '''
#:set NORM_WIDTH 0.8
#:set NORM_POS {'center_x': 0.5}

<HomeScreen>:
    name: 'home'
    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "Welcome to KivyBank"
            font_style: "H4"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            
        MDLabel:
            text: "Please select an option:"
            font_style: "Subtitle1"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        # Main Menu Options (using a grid for better layout)
        MDGridLayout:
            cols: 2
            spacing: "10dp"
            size_hint_y: None
            height: self.minimum_height
            padding: "10dp"

            # Row 1
            MDRaisedButton:
                text: "1. Create Account"
                on_release: app.root.current = 'create_account'
            MDRaisedButton:
                text: "2. Deposit Money"
                on_release: app.root.current = 'deposit'
            
            # Row 2
            MDRaisedButton:
                text: "3. Withdraw Money"
                on_release: app.root.current = 'withdraw'
            MDRaisedButton:
                text: "4. Send Money"
                on_release: app.root.current = 'transfer_verify'
                
            # Row 3
            MDRaisedButton:
                text: "5. Check Balance"
                on_release: app.root.current = 'check_balance'
            MDRaisedButton:
                text: "6. Transaction History"
                on_release: app.root.current = 'history_verify'
                
            # Row 4
            MDRaisedButton:
                text: "7. Admin Panel"
                on_release: app.root.current = 'admin'
            MDRaisedButton:
                text: "8. Exit"
                on_release: app.stop()

# --- Common Account Verification Screen ---
<AccountVerifyScreen>:
    account_input: account_input
    name_label: name_label
    next_screen_name: '' # Must be set by the calling function/screen

    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: root.title_text
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            
        MDTextField:
            id: account_input
            hint_text: "Enter Your Account Number"
            mode: "rectangle"
            input_type: 'number'
            max_text_length: 10
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
            on_text: root.verify_account_number(self.text)
            
        MDLabel:
            id: name_label
            text: "Account Holder: [i]Enter account number...[/i]"
            font_style: "Subtitle1"
            markup: True
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            color: app.theme_cls.secondary_text_color
            
        MDRaisedButton:
            text: "Proceed"
            on_release: root.proceed_to_next()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
            md_bg_color: app.theme_cls.primary_color if name_label.text.startswith("Account Holder: ") and not name_label.text.endswith("...") and not name_label.text.endswith("not found.") else [0.5, 0.5, 0.5, 1]
            disabled: True if name_label.text.startswith("Account Holder: ") and (name_label.text.endswith("...") or name_label.text.endswith("not found.")) else False
            
        MDRaisedButton:
            text: "Back to Home"
            style: "text"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- DEPOSIT SCREEN (Uses AccountVerifyScreen) ---
<DepositScreen>:
    name: 'deposit'
    account_number: '' # Temporary store the verified number
    deposit_input: deposit_input

    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "💰 Deposit Money"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
        
        MDLabel:
            text: f"Account: {root.account_number}"
            font_style: "Subtitle1"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        MDTextField:
            id: deposit_input
            hint_text: "Enter Deposit Amount"
            mode: "rectangle"
            input_type: 'number'
            required: True
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Submit Deposit"
            on_release: root.submit_deposit()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Cancel / Back"
            style: "text"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- WITHDRAW SCREEN (Similar to Deposit) ---
<WithdrawScreen>:
    name: 'withdraw'
    account_number: '' 
    withdraw_input: withdraw_input

    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "💸 Withdraw Money"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
        
        MDLabel:
            text: f"Account: {root.account_number}"
            font_style: "Subtitle1"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        MDTextField:
            id: withdraw_input
            hint_text: "Enter Withdrawal Amount"
            mode: "rectangle"
            input_type: 'number'
            required: True
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Submit Withdrawal"
            on_release: root.submit_withdraw()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Cancel / Back"
            style: "text"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- TRANSFER SCREEN ---
<TransferScreen>:
    name: 'transfer'
    sender_account_number: ''
    receiver_input: receiver_input
    amount_input: amount_input
    receiver_name_label: receiver_name_label
    
    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "➡️ Send Money"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
        
        MDLabel:
            text: f"Sending From: {root.sender_account_number}"
            font_style: "Subtitle1"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            
        MDTextField:
            id: receiver_input
            hint_text: "Enter Receiver Account Number"
            mode: "rectangle"
            input_type: 'number'
            max_text_length: 10
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
            on_text: root.verify_receiver_account(self.text)
            
        MDLabel:
            id: receiver_name_label
            text: "Receiver: [i]Enter account number...[/i]"
            font_style: "Subtitle2"
            markup: True
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            color: app.theme_cls.secondary_text_color

        MDTextField:
            id: amount_input
            hint_text: "Enter Amount to Send"
            mode: "rectangle"
            input_type: 'number'
            required: True
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Confirm Transfer"
            on_release: root.submit_transfer()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Cancel / Back"
            style: "text"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- CHECK BALANCE SCREEN (Uses AccountVerifyScreen) ---
<CheckBalanceScreen>:
    name: 'check_balance'
    balance_label: balance_label
    
    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "💵 Account Balance"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        MDLabel:
            id: balance_label
            text: "Please enter your account number to check your balance."
            font_style: "H3"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            color: app.theme_cls.primary_color
            
        MDRaisedButton:
            text: "Done"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- TRANSACTION HISTORY SCREEN (Uses AccountVerifyScreen) ---
<HistoryScreen>:
    name: 'history'
    history_list: history_list
    account_number: ''
    
    MDBoxLayout:
        orientation: 'vertical'
        padding: "10dp"
        spacing: "10dp"
        
        MDLabel:
            text: "📜 Transaction History"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
        
        MDLabel:
            text: f"Account: {root.account_number}"
            font_style: "Subtitle1"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        ScrollView:
            MDList:
                id: history_list
                padding: "10dp"
                
        MDRaisedButton:
            text: "Back to Home"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
            
# --- ADMIN PANEL ---
<AdminPanelScreen>:
    name: 'admin'
    admin_list: admin_list

    MDBoxLayout:
        orientation: 'vertical'
        padding: "10dp"
        spacing: "10dp"
        
        MDLabel:
            text: "👑 Admin Panel (All Accounts)"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]

        ScrollView:
            MDList:
                id: admin_list
                padding: "10dp"
                
        MDRaisedButton:
            text: "Refresh Data"
            on_release: root.load_accounts()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
            
        MDRaisedButton:
            text: "Back to Home"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

# --- CREATE ACCOUNT SCREEN (From previous iteration) ---
<CreateAccountScreen>:
    name: 'create_account'
    first_name_input: first_name_input
    second_name_input: second_name_input
    deposit_input: deposit_input

    MDBoxLayout:
        orientation: 'vertical'
        padding: "30dp"
        spacing: "15dp"
        
        MDLabel:
            text: "🏦 Create New Account"
            font_style: "H5"
            halign: "center"
            size_hint_y: None
            height: self.texture_size[1]
            
        MDTextField:
            id: first_name_input
            hint_text: "Enter First Name"
            mode: "rectangle"
            max_text_length: 50
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDTextField:
            id: second_name_input
            hint_text: "Enter Second Name"
            mode: "rectangle"
            max_text_length: 50
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDTextField:
            id: deposit_input
            hint_text: "Enter Initial Deposit Amount (min 10.00)"
            mode: "rectangle"
            input_type: 'number'
            required: True
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Create Account"
            on_release: root.submit_account()
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS

        MDRaisedButton:
            text: "Back to Home"
            style: "text"
            on_release: app.root.current = 'home'
            size_hint_x: NORM_WIDTH
            pos_hint: NORM_POS
'''

# --- SCREEN CLASSES ---

class HomeScreen(MDScreen):
    pass

class CreateAccountScreen(MDScreen):
    first_name_input = ObjectProperty(None)
    second_name_input = ObjectProperty(None)
    deposit_input = ObjectProperty(None)
    dialog = None
    
    def show_dialog(self, title, text):
        if self.dialog: self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title, text=text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())],
        )
        self.dialog.open()
        
    def validate_inputs(self) -> tuple[bool, float]:
        first_name = self.first_name_input.text.strip()
        second_name = self.second_name_input.text.strip()
        deposit_text = self.deposit_input.text.strip()
        
        if not first_name or not second_name:
            self.show_dialog("Input Error", "**First Name** and **Second Name** are required.")
            return False, 0.0

        try:
            deposit = float(deposit_text)
            if deposit < 10.00:
                self.show_dialog("Deposit Error", "Initial deposit must be at least **10.00**.")
                return False, 0.0
        except ValueError:
            self.show_dialog("Deposit Error", "Initial deposit must be a valid number.")
            return False, 0.0
            
        return True, deposit

    def submit_account(self):
        is_valid, initial_deposit = self.validate_inputs()
        if not is_valid: return
            
        first_name = self.first_name_input.text.strip()
        second_name = self.second_name_input.text.strip()
        
        new_acc_num = database.create_new_account(first_name, second_name, initial_deposit)
        
        if new_acc_num:
            self.first_name_input.text = ""
            self.second_name_input.text = ""
            self.deposit_input.text = ""
            self.show_dialog(
                "✅ Account Created Successfully",
                f"Account created for **{first_name} {second_name}**.\n\n"
                f"**Account Number:** {new_acc_num}\n"
                f"**Initial Balance:** ${initial_deposit:.2f}"
            )
        else:
            self.show_dialog("Error", "Could not create account due to a system error.")

# --- Generic Account Verification Screen Class ---
class AccountVerifyScreen(MDScreen):
    account_input = ObjectProperty(None)
    name_label = ObjectProperty(None)
    title_text = StringProperty("")
    next_screen_name = StringProperty("")
    verified_account = StringProperty("")
    dialog = None

    def show_dialog(self, title, text):
        if self.dialog: self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title, text=text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())],
        )
        self.dialog.open()
        
    def on_enter(self):
        # Reset inputs when entering the screen
        if self.account_input:
            self.account_input.text = ""
            self.name_label.text = "Account Holder: [i]Enter account number...[/i]"
            self.verified_account = ""

    def verify_account_number(self, account_number):
        acc_num = account_number.strip()
        if len(acc_num) == 10:
            info = database.get_account_info(acc_num)
            if info:
                self.name_label.text = f"Account Holder: **{info['full_name']}**"
                self.verified_account = acc_num
            else:
                self.name_label.text = "Account Holder: [color=ff0000]Account not found.[/color]"
                self.verified_account = ""
        else:
            self.name_label.text = "Account Holder: [i]Enter account number...[/i]"
            self.verified_account = ""

    def proceed_to_next(self):
        if self.verified_account:
            # Pass the verified account number to the next screen before changing screens
            next_screen = self.manager.get_screen(self.next_screen_name)
            if hasattr(next_screen, 'account_number'):
                next_screen.account_number = self.verified_account
            if hasattr(next_screen, 'sender_account_number'):
                next_screen.sender_account_number = self.verified_account

            if self.next_screen_name == 'check_balance':
                info = database.get_account_info(self.verified_account)
                if info:
                    next_screen.balance_label.text = f"${info['balance']:.2f}"
                else:
                    next_screen.balance_label.text = "Error fetching balance."
            
            if self.next_screen_name == 'history':
                next_screen.load_history()
            
            self.manager.current = self.next_screen_name
        else:
            self.show_dialog("Verification Required", "Please enter a valid, existing 10-digit account number.")

# --- Individual Transaction Screens ---

class DepositVerifyScreen(AccountVerifyScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title_text = "Deposit: Enter Your Account"
        self.next_screen_name = 'deposit'

class WithdrawVerifyScreen(AccountVerifyScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title_text = "Withdraw: Enter Your Account"
        self.next_screen_name = 'withdraw'

class TransferVerifyScreen(AccountVerifyScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title_text = "Send Money: Enter Your Account"
        self.next_screen_name = 'transfer'

class BalanceVerifyScreen(AccountVerifyScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title_text = "Check Balance: Enter Your Account"
        self.next_screen_name = 'check_balance'

class HistoryVerifyScreen(AccountVerifyScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title_text = "History: Enter Your Account"
        self.next_screen_name = 'history'

class DepositScreen(MDScreen):
    account_number = StringProperty('')
    deposit_input = ObjectProperty(None)
    dialog = None

    def show_dialog(self, title, text):
        if self.dialog: self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title, text=text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())],
        )
        self.dialog.open()
        
    def on_enter(self):
        # Clear the input field when entering
        if self.deposit_input:
            self.deposit_input.text = ""
            
    def submit_deposit(self):
        try:
            amount = float(self.deposit_input.text.strip())
            if amount <= 0:
                self.show_dialog("Input Error", "Deposit amount must be positive.")
                return
            
            if database.update_balance_and_log(self.account_number, amount, 'Deposit'):
                self.show_dialog("✅ Success", f"Successfully deposited **${amount:.2f}** into account **{self.account_number}**.")
                self.deposit_input.text = ""
                Clock.schedule_once(lambda dt: self.manager.current_screen.manager.current('home'), 1.5)
            else:
                self.show_dialog("Transaction Failed", "Account not found or system error.")
        except ValueError:
            self.show_dialog("Input Error", "Please enter a valid numerical amount.")

class WithdrawScreen(MDScreen):
    account_number = StringProperty('')
    withdraw_input = ObjectProperty(None)
    dialog = None

    def show_dialog(self, title, text):
        if self.dialog: self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title, text=text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())],
        )
        self.dialog.open()
        
    def on_enter(self):
        if self.withdraw_input:
            self.withdraw_input.text = ""

    def submit_withdraw(self):
        try:
            amount = float(self.withdraw_input.text.strip())
            if amount <= 0:
                self.show_dialog("Input Error", "Withdrawal amount must be positive.")
                return

            # Note: update_balance_and_log returns False for Insufficient Funds
            result = database.update_balance_and_log(self.account_number, amount, 'Withdrawal')
            
            if result is True:
                self.show_dialog("✅ Success", f"Successfully withdrew **${amount:.2f}** from account **{self.account_number}**.")
                self.withdraw_input.text = ""
                Clock.schedule_once(lambda dt: self.manager.current_screen.manager.current('home'), 1.5)
            elif result is False:
                # Check for Insufficient Funds (more precise error handling would be better in DB)
                current_balance = database.get_account_info(self.account_number)['balance']
                if current_balance < amount:
                    self.show_dialog("Transaction Failed", "Insufficient funds.")
                else:
                    self.show_dialog("Transaction Failed", "Account not found or system error.")
        except ValueError:
            self.show_dialog("Input Error", "Please enter a valid numerical amount.")

class TransferScreen(MDScreen):
    sender_account_number = StringProperty('')
    receiver_input = ObjectProperty(None)
    amount_input = ObjectProperty(None)
    receiver_name_label = ObjectProperty(None)
    dialog = None
    
    def on_enter(self):
        self.receiver_input.text = ""
        self.amount_input.text = ""
        self.receiver_name_label.text = "Receiver: [i]Enter account number...[/i]"

    def show_dialog(self, title, text):
        if self.dialog: self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title, text=text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: self.dialog.dismiss())],
        )
        self.dialog.open()
        
    def verify_receiver_account(self, account_number):
        acc_num = account_number.strip()
        if len(acc_num) == 10:
            info = database.get_account_info(acc_num)
            if info:
                self.receiver_name_label.text = f"Receiver: **{info['full_name']}**"
            else:
                self.receiver_name_label.text = "Receiver: [color=ff0000]Account not found.[/color]"
        else:
            self.receiver_name_label.text = "Receiver: [i]Enter account number...[/i]"

    def submit_transfer(self):
        receiver_acc = self.receiver_input.text.strip()
        amount_text = self.amount_input.text.strip()
        
        # Validation checks
        if not database.get_account_info(receiver_acc):
            self.show_dialog("Validation Error", "Receiver account is invalid.")
            return

        try:
            amount = float(amount_text)
            if amount <= 0:
                self.show_dialog("Validation Error", "Transfer amount must be positive.")
                return
        except ValueError:
            self.show_dialog("Validation Error", "Please enter a valid numerical amount.")
            return

        # Execute transfer
        result = database.transfer_money(self.sender_account_number, receiver_acc, amount)
        
        if result == "Success":
            self.show_dialog("✅ Transfer Successful", f"Sent **${amount:.2f}** to account **{receiver_acc}**.")
            self.receiver_input.text = ""
            self.amount_input.text = ""
            Clock.schedule_once(lambda dt: self.manager.current_screen.manager.current('home'), 1.5)
        else:
            self.show_dialog("Transfer Failed", result)

class CheckBalanceScreen(MDScreen):
    balance_label = ObjectProperty(None)
    # account_number property is set by BalanceVerifyScreen

class HistoryScreen(MDScreen):
    history_list = ObjectProperty(None)
    account_number = StringProperty('')
    
    def load_history(self):
        self.history_list.clear_widgets()
        history = database.get_transaction_history(self.account_number)
        
        if not history:
            self.history_list.add_widget(OneLineListItem(text="No transactions found for this account."))
            return
            
        for transaction in history:
            type = transaction['type']
            amount = transaction['amount']
            timestamp = transaction['timestamp']
            related = transaction['related_account']
            
            if type == 'Transfer_Out':
                text = f"[color=ff0000]Sent -${abs(amount):.2f}[/color] to {related}"
            elif type == 'Transfer_In':
                text = f"[color=00ff00]Received +${amount:.2f}[/color] from {related}"
            elif type == 'Withdrawal':
                text = f"[color=ff0000]Withdrawal -${amount:.2f}[/color]"
            elif type == 'Deposit':
                text = f"[color=00ff00]Deposit +${amount:.2f}[/color]"
            else: # INITIAL or unknown
                text = f"Transaction: {type} ${amount:.2f}"
            
            item = OneLineListItem(
                text=text, 
                secondary_text=f"Date: {timestamp[:10]} | Type: {type}", 
                markup=True
            )
            self.history_list.add_widget(item)

class AdminPanelScreen(MDScreen):
    admin_list = ObjectProperty(None)
    
    def on_enter(self):
        self.load_accounts()
        
    def load_accounts(self):
        self.admin_list.clear_widgets()
        accounts = database.get_all_accounts_info()
        
        if not accounts:
            self.admin_list.add_widget(OneLineListItem(text="No accounts in the database."))
            return
            
        for account in accounts:
            text = f"Acc: **{account['account_number']}** | Name: **{account['full_name']}**"
            secondary_text = f"Balance: **${account['balance']:.2f}**"
            
            item = OneLineListItem(
                text=text,
                secondary_text=secondary_text,
                #markup=True
            )
            self.admin_list.add_widget(item)

class BankingApp(MDApp):
    def build(self):
        self.title = "KivyBank System"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Teal"
        
        Builder.load_string(KV)
        
        # Setup Screen Manager
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(CreateAccountScreen(name='create_account'))
        
        # Add Verification Screens
        sm.add_widget(DepositVerifyScreen(name='deposit_verify'))
        sm.add_widget(WithdrawVerifyScreen(name='withdraw_verify'))
        sm.add_widget(TransferVerifyScreen(name='transfer_verify'))
        sm.add_widget(BalanceVerifyScreen(name='balance_verify'))
        sm.add_widget(HistoryVerifyScreen(name='history_verify'))

        # Add Functionality Screens
        sm.add_widget(DepositScreen(name='deposit'))
        sm.add_widget(WithdrawScreen(name='withdraw'))
        sm.add_widget(TransferScreen(name='transfer'))
        sm.add_widget(CheckBalanceScreen(name='check_balance'))
        sm.add_widget(HistoryScreen(name='history'))
        sm.add_widget(AdminPanelScreen(name='admin'))
        
        return sm

if __name__ == '__main__':
    BankingApp().run()
