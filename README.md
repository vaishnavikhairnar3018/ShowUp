# ShowUp - Event Ticketing Platform 🎫

ShowUp is a full-featured Django web application for event discovery, venue management, ticket tier creation, and real-time ticket reservations with cart holding locks.

---

## 🚀 Quick Start Guide (Run Locally)

Follow these simple steps to set up and run ShowUp on your local machine.

### 📋 Prerequisites
- **Python 3.10+** installed ([Download Python](https://www.python.org/downloads/))
- **Git** installed ([Download Git](https://git-scm.com/))

---

### Step 1: Clone the Repository
Open your terminal (PowerShell / Command Prompt / Terminal) and run:

```bash
git clone https://github.com/vaishnavikhairnar3018/ShowUp.git
cd ShowUp
```

---

### Step 2: Set Up a Virtual Environment

**On Windows (PowerShell / CMD):**
```cmd
python -m venv venv
venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

### Step 4: Environment Setup
Create a `.env` file in the project root folder (you can copy `.env.example`):

**On Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**On macOS / Linux / CMD:**
```bash
cp .env.example .env
```

---

### Step 5: Run Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

---

### Step 6: Create an Admin / Organizer Account (Optional)
To access the Django Admin panel or test as an Event Organizer:

```bash
python manage.py createsuperuser
```

---

### Step 7: Start the Server
```bash
python manage.py runserver
```

Open your web browser and visit: **`http://127.0.0.1:8000/`** 🚀

---

## 💡 Key Features
- 👥 **User Roles**: Multi-role authentication for Event Organizers and Attendees.
- 🎟️ **Pessimistic Cart Holding Lock**: 10-minute locked reservation window to prevent ticket overselling.
- 🏢 **Venue Capacity Safeguards**: Enforces strict physical capacity checks when adding ticket tiers.
- ⏳ **Auto Cleanup**: Releases expired ticket holds automatically back into the available pool.
- 🔒 **Security Hardened**: Protected against Open Redirects, CSRF, and SQL Injection attacks.

---

## 🧪 Running Unit Tests
To verify all application functionality:
```bash
python manage.py test
```
