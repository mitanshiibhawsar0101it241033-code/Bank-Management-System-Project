import streamlit as st
from pathlib import Path
import json
import random
import string

# ------------------ PAGE CONFIG ------------------
st.set_page_config(
    page_title="NovaBank - Smart Digital Banking",
    page_icon="💳",
    layout="centered"
)

# ------------------ CUSTOM CSS ------------------
st.markdown("""
    <style>
    .main {
        background-color: #f4f6f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 45px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------ BANK CLASS ------------------
class Bank:
    database = 'database.json'
    data = []

    if Path(database).exists():
        with open(database) as fs:
            data = json.loads(fs.read())

    @classmethod
    def update(cls):
        with open(cls.database, 'w') as fs:
            fs.write(json.dumps(cls.data))

    @staticmethod
    def accountno():
        alpha = random.choices(string.ascii_letters, k=5)
        digits = random.choices(string.digits, k=4)
        acc = alpha + digits
        random.shuffle(acc)
        return "".join(acc)

    @classmethod
    def create_account(cls, name, email, phone, pin):
        if len(str(pin)) != 4:
            return "Pin must be 4 digits"
        if len(str(phone)) != 10:
            return "Phone must be 10 digits"

        acc_no = cls.accountno()
        d = {
            "name": name,
            "email": email,
            "phone No.": phone,
            "pin": pin,
            "Account No.": acc_no,
            "balance": 0
        }
        cls.data.append(d)
        cls.update()
        return acc_no

    @classmethod
    def verify_user(cls, acc, pin):
        user = [i for i in cls.data if i["Account No."] == acc and i["pin"] == pin]
        return user[0] if user else None

    @classmethod
    def deposit(cls, user, amount):
        if amount <= 0:
            return "Invalid amount"
        if amount > 10000:
            return "Deposit limit is 10000"
        user["balance"] += amount
        cls.update()
        return "Amount Credited Successfully"

    @classmethod
    def withdraw(cls, user, amount):
        if amount <= 0:
            return "Invalid amount"
        if amount > 10000:
            return "Withdraw limit is 10000"
        if user["balance"] < amount:
            return "Insufficient Balance"
        user["balance"] -= amount
        cls.update()
        return "Amount Debited Successfully"

    @classmethod
    def delete_account(cls, user):
        cls.data.remove(user)
        cls.update()

# ------------------ UI ------------------

st.title("💳 NovaBank")
st.subheader("Smart Digital Banking System")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Home", "Create Account", "Login", "Deposit", "Withdraw",
     "View Details", "Delete Account"]
)

if "user" not in st.session_state:
    st.session_state.user = None

# ------------------ HOME ------------------
if menu == "Home":
    st.success("Welcome to NovaBank 🚀")
    st.write("Secure • Fast • Reliable Banking Experience")

# ------------------ CREATE ACCOUNT ------------------
elif menu == "Create Account":
    st.header("Create New Account")

    name = st.text_input("Full Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone Number")
    pin = st.text_input("4 Digit PIN", type="password")

    if st.button("Create Account"):
        acc = Bank.create_account(name, email, phone, int(pin))
        if len(acc) > 10:
            st.success(f"Account Created Successfully 🎉")
            st.info(f"Your Account Number: {acc}")
        else:
            st.error(acc)

# ------------------ LOGIN ------------------
elif menu == "Login":
    st.header("Login to Your Account")

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")

    if st.button("Login"):
        user = Bank.verify_user(acc, int(pin))
        if user:
            st.session_state.user = user
            st.success("Login Successful ✅")
        else:
            st.error("Invalid Credentials")

# ------------------ DEPOSIT ------------------
elif menu == "Deposit":
    if st.session_state.user:
        amount = st.number_input("Enter Amount", min_value=0)
        if st.button("Deposit"):
            msg = Bank.deposit(st.session_state.user, amount)
            if "Successfully" in msg:
                st.success(msg)
            else:
                st.error(msg)
    else:
        st.warning("Please login first")

# ------------------ WITHDRAW ------------------
elif menu == "Withdraw":
    if st.session_state.user:
        amount = st.number_input("Enter Amount", min_value=0)
        if st.button("Withdraw"):
            msg = Bank.withdraw(st.session_state.user, amount)
            if "Successfully" in msg:
                st.success(msg)
            else:
                st.error(msg)
    else:
        st.warning("Please login first")

# ------------------ VIEW DETAILS ------------------
elif menu == "View Details":
    if st.session_state.user:
        st.subheader("Account Information")
        st.write("Name:", st.session_state.user["name"])
        st.write("Email:", st.session_state.user["email"])
        st.write("Phone:", st.session_state.user["phone No."])
        st.write("Account Number:", st.session_state.user["Account No."])
        st.write("Balance:", st.session_state.user["balance"])
    else:
        st.warning("Please login first")

# ------------------ DELETE ACCOUNT ------------------
elif menu == "Delete Account":
    if st.session_state.user:
        confirm = st.radio("Are you sure?", ["No", "Yes"])
        if confirm == "Yes":
            if st.button("Delete"):
                Bank.delete_account(st.session_state.user)
                st.session_state.user = None
                st.success("Account Deleted Successfully")
    else:
        st.warning("Please login first")