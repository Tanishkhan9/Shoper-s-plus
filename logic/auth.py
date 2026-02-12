import hashlib
import binascii
import os
import random
import re
from logic import database

CURRENT_USER = None
PENDING_OTPS = {} # {email: otp}

def hash_password(password):
    """Hash a password for storing."""
    salt = hashlib.sha256(os.urandom(60)).hexdigest().encode('ascii')
    pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), 
                                salt, 100000)
    pwdhash = binascii.hexlify(pwdhash)
    return (salt + pwdhash).decode('ascii')

def is_valid_email(email):
    """Check if the email format is valid."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_strong_password(password):
    """
    Check if the password is strong:
    - At least 8 characters long
    - Contains at least one uppercase letter
    - Contains at least one lowercase letter
    - Contains at least one digit
    - Contains at least one special character
    """
    if len(password) < 8:
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"\d", password):
        return False
    if not re.search(r"[ !@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True

def verify_password(stored_password, provided_password):
    """Verify a stored password against one provided by user"""
    try:
        salt = stored_password[:64]
        stored_pwd = stored_password[64:]
        pwdhash = hashlib.pbkdf2_hmac('sha256', 
                                    provided_password.encode('utf-8'), 
                                    salt.encode('ascii'), 
                                    100000)
        pwdhash = binascii.hexlify(pwdhash).decode('ascii')
        return pwdhash == stored_pwd
    except Exception:
        return False

def login(username, password):
    global CURRENT_USER
    user = database.verify_user(username)
    if user:
        user_id, stored_hash, role, store_id, city = user
        if verify_password(stored_hash, password):
            CURRENT_USER = {
                "id": user_id, 
                "username": username, 
                "role": role,
                "store_id": store_id,
                "city": city
            }
            return True
    return False

def register_user(username, password, email, role="user", store_id=None, city=None):
    """Register a new user with validation."""
    if not is_valid_email(email):
        raise ValueError("Invalid email format")
    if not is_strong_password(password):
        raise ValueError("Password is not strong enough (min 8 chars, incl. upper, lower, digit, special)")
    
    pwd_hash = hash_password(password)
    return database.add_user(username, pwd_hash, email, role, store_id, city)

def generate_otp():
    """Generate a 6-digit OTP."""
    return str(random.randint(100000, 999999))

def send_otp(email):
    """Simulate sending OTP to email."""
    otp = generate_otp()
    PENDING_OTPS[email] = otp
    print(f"\n[SIMULATION] OTP for {email}: {otp}\n")
    return True

def verify_otp(email, user_otp):
    """Verify the provided OTP for the email."""
    if email in PENDING_OTPS and PENDING_OTPS[email] == user_otp:
        del PENDING_OTPS[email] # OTP valid only once
        return True
    return False

def logout():
    global CURRENT_USER
    CURRENT_USER = None

def init_admin():
    """Create default admin if not exists"""
    if not database.verify_user("admin"):
        pwd_hash = hash_password("admin123")
        database.add_user("admin", pwd_hash, "admin@example.com", "admin")
