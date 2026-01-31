# Training and Placement Management System (TPMS)

A web-based system for managing student training details, placement drives, and company data efficiently.

## Features

- **Student Portal** — Register, view companies, apply for placements, enroll in trainings, track status and notifications
- **Company Portal** — Register, log in, view applications, accept or reject students
- **Admin Dashboard** — Manage students, companies, trainings, and placements; view analytics
- **Training Programs** — Create and manage trainings; students can enroll/unenroll
- **Placement Tracking** — Applications with status: Applied, Selected, Rejected
- **Dark mode** — Toggle for light/dark theme with proper contrast

## Tech Stack

- **Frontend:** HTML, CSS, Bootstrap 5
- **Backend:** Python (Flask)
- **Database:** MySQL
- **Auth:** Flask-Login (admin/student), session (company)

## Prerequisites

- Python 3.7+
- MySQL Server (running)
- pip

## Installation

### 1. Clone and enter the project

```bash
git clone <repository-url>
cd DBMS
```

### 2. Create a virtual environment

Create the venv **inside this project folder** (so paths stay correct if you move the project):

```bash
python -m venv venv
```

**Activate it:**

- **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
- **Windows (CMD):** `venv\Scripts\activate.bat`
- **Linux/macOS:** `source venv/bin/activate`

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

*(Requirements pin SQLAlchemy to 1.x for compatibility with Flask-SQLAlchemy 2.5.)*

### 4. Set up MySQL

Create the database:

```sql
CREATE DATABASE tpms_db;
```

**Optional:** Run `setup.sql` in MySQL to create tables and load sample data (including admin user and demo students/companies/trainings).  
If you skip this, the app will create tables on first run (`db.create_all()` in `app.py`); you will need to add an admin user manually.

### 5. Configure database connection (no credentials in code)

Copy the example env file and add your MySQL credentials:

```bash
copy .env.example .env   # Windows
# or: cp .env.example .env   # Linux/macOS
```

Edit `.env` and set:

- `SECRET_KEY` — any random string for Flask sessions
- `DATABASE_URI` — e.g. `mysql+mysqlconnector://root:YOUR_PASSWORD@localhost/tpms_db`  
  If the password contains `@`, use `%40` (e.g. `Pass@word` → `Pass%40word`).

The `.env` file is gitignored and will not be pushed to GitHub.

### 6. Run the application

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

## Usage

### Home page

- **Admin Login** — Full dashboard, manage all data
- **Student Login** / **Register** — Student dashboard, companies, placements, trainings
- **Company Login** / **Register** — Company dashboard, view and decide on applications

### Default admin (if you used `setup.sql`)

- **Username:** `admin`
- **Password:** `admin123`

### Roles

| Role    | Capabilities |
|---------|----------------|
| **Admin**  | Add/edit/delete students, companies, trainings; view all placements |
| **Student**| Register, apply to companies, enroll in trainings, see notifications |
| **Company**| View applications for own company, accept or reject students |

## Project Structure

```
DBMS/
├── app.py              # Flask app, models, routes
├── requirements.txt    # Python dependencies (includes SQLAlchemy 1.x)
├── setup.sql           # Optional: create DB, tables, sample data
├── README.md
├── static/
│   └── style.css       # Custom styles, dark mode
└── templates/
    ├── base.html
    ├── index.html
    ├── admin_login.html
    ├── admin_dashboard.html
    ├── student_login.html
    ├── student_dashboard.html
    ├── register.html
    ├── company_login.html
    ├── company_register.html
    ├── company_dashboard.html
    ├── students.html
    ├── companies.html
    ├── trainings.html
    ├── placements.html
    ├── add_student.html
    ├── add_company.html
    ├── add_training.html
    ├── edit_student.html
    ├── edit_company.html
    └── edit_training.html
```

## License

This project is licensed under the MIT License.
