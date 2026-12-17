# ❤️ LifeLink - Next-Gen Donor Management System

LifeLink is a full-stack blood donor management system designed
to demonstrate how technology can connect blood donors and recipients.

## Project Status

🚧 Under Active Development

Phase 5 of 14 completed.

## Completed Features

- Responsive landing page
- User registration
- Secure password hashing
- Login and logout
- SQLite database integration
- Role-based dashboard
- Donor and recipient accounts
- Profile management
- Donor availability management
- CSRF protection

## Upcoming Features

- Blood request management
- Smart donor matching
- Admin dashboard
- Data analytics and visualization
- Machine learning blood demand prediction
- LLM and NLP chatbot
- Security testing
- Cloud deployment

## Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript
- Jinja2

### Backend
- Python
- Flask
- Flask-Login
- SQLAlchemy

### Database
- SQLite

### Development Tools
- Visual Studio Code
- Git
- GitHub

## Installation

Clone the repository:

```bash
git clone https://github.com/ps9189/next-gen-donor-management.git
cd next-gen-donor-management
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Create a .env file in the project root and add:

```env
SECRET_KEY=your_generated_secret_key
```

Run the application:

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Disclaimer

This project is an academic demonstration.
Use fictional data only.
It is not a medically validated platform or emergency service.

## Developer

Parkesh S

GitHub: https://github.com/ps9189
