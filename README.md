# Cyber Bureau Investigator — CTF Platform

A full-stack, Terminal Noir-themed Capture The Flag (CTF) competition platform built with Python/Flask, MongoDB Atlas, and vanilla HTML/CSS/JavaScript.

## Features
- **Hacker Command Center Aesthetics**: Animated falling matrix rain (canvas-based), CRT scanlines, flicker effects, custom typography, and glowing borders.
- **Dynamic Student Views**: Dashboard progress stats, active challenge list (AJAX validation and rate limiting protection), scoreboard (live standings and freeze mode banners), profile settings (team name updates and member roster management), and a toolkit directory.
- **Admin Control Panel**: Real-time registration statistics, aggregations, settings configurations (schedule times, registration states, and challenge visibilities), CRUD handlers for challenges, and an identical flag-collision cheat-detector.
- **Accent Theming System**: CSS-variable hook swapping from cyan/green (students) to crimson/amber (admins).

---

## Getting Started

### 1. Requirements & Prerequisites
Ensure you have Python 3.9+ and a MongoDB Atlas Cloud Database account.

### 2. Installation
Clone or navigate to the project directory, then create a Python virtual environment and install the required modules:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows Powershell:
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy the template `.env.example` file to `.env`:

```bash
cp .env.example .env
```

Open `.env` in a text editor and fill in the values:
1. **`SECRET_KEY`**: Set this to a random hexadecimal string (e.g. `395a1209b552...`).
2. **`MONGODB_URI`**: Put your Python PyMongo MongoDB Atlas connection string. Make sure to:
   - Replace `<password>` with your Atlas database user password.
   - Whitelist your current public IP address in Atlas (Atlas &rarr; Network Access).

### 4. Running the Platform
Launch the Flask development server:

```bash
python app.py
```

The server will initialize on `http://127.0.0.1:5000`.

---

## Administrative Credentials & Initial Seeding

On the very first startup, if the `admins` collection is empty, the application automatically registers a default administrator:

- **Admin Login Route**: `/admin/login`
- **Default Username**: `admin`
- **Default Password**: `ChangeMe123!`

> [!WARNING]
> Please log in to `/admin/login` using the credentials above and update the passcode immediately to secure the root platform.

---

## Adding CTF Challenges
To populate the platform with challenges, use the **Admin Panel**:
1. Log in at `/admin/login`.
2. Go to **Challenges** in the sidebar.
3. Scroll down to the **Add New Challenge** form.
4. Input details (name, category, points, description, flag, resource download URL).
5. Add hints dynamically by clicking **+ ADD_HINT** (specify hints text and point penalty deductions).
6. Click **Initialize Objective** to save.

*Note: Flags are hashed using SHA-256 upon submission; the plaintext flag is never saved in the database or exposed to the client frontend.*
