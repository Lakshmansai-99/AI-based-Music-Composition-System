import json
from pathlib import Path
from datetime import datetime

USERS_FILE = "users.json"

def load_users():
    if not Path(USERS_FILE).exists():
        with open(USERS_FILE, "w") as f:
            json.dump({"users": []}, f)
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(data):
    with open(USERS_FILE, "w") as f:
        json.dump(data, f, indent=4)

def signup(username, password):
    data = load_users()
    if any(u['username'] == username for u in data['users']):
        return False, "Username already exists."
    data['users'].append({"username": username, "password": password, "history": []})
    save_users(data)
    return True, "Signup successful!"

def login(username, password):
    data = load_users()
    user = next((u for u in data['users'] if u['username'] == username and u['password'] == password), None)
    if user:
        return True, user
    return False, "Invalid credentials."

def add_history(username, prompt, file_path):
    data = load_users()
    user = next(u for u in data['users'] if u['username'] == username)
    user['history'].append({
        "prompt": prompt,
        "file_path": file_path,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    save_users(data)
