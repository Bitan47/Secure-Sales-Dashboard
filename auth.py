import json
import os

USERS_FILE = "data/users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    else:
        users = {
            "Bitan": {"password": "hifijo4774", "role": "admin"},
            "Romi": {"password": "hifijo", "role": "user"}
        }
        save_users(users)
        return users

def save_users(users):
    os.makedirs("data", exist_ok=True)
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def authenticate(username, password):
    """Check if username and password match."""
    users = load_users()
    if username in users and users[username]["password"] == password:
        return users[username]["role"]
    return None

def register_user(username, password, role="user"):
    """Register new user if username doesn’t exist."""
    users = load_users()
    if username in users:
        return False  # already exists
    users[username] = {"password": password, "role": role}
    save_users(users)
    return True
