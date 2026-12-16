# LeadFlow – Configurable CRM

LeadFlow is a configurable Customer Relationship Management
system for managing leads, follow-ups, documents and business
workflows across multiple industries.

## Live Application

Production: https://leadflow-prod.onrender.com

Development: https://leadflow-1-8hxe.onrender.com

## Supported Industries

- Finance
- Education
- Healthcare

## Features

- User authentication
- Role-based access control
- Lead creation and editing
- Lead search and filtering
- Configurable industry stages
- Branch management
- Lead assignment
- Follow-up management
- Document checklist management
- Dynamic dashboard
- Activity and audit logs

## User Roles

- Admin: Access to all leads and branches.
- Manager: Access to leads within the assigned branch.
- Agent: Access to assigned leads.

## Technology Stack

- Python 3.13
- Django 5.2
- HTML, CSS and Bootstrap
- Supabase PostgreSQL
- Docker
- Docker Hub
- Git and GitHub
- GitHub Actions
- Render

## System Architecture

User Browser
    |
Render Web Service
    |
Gunicorn + Django Application
    |
Supabase PostgreSQL Database

## Environment Separation

| Component | Development | Production |
|---|---|---|
| Git Branch | developer | main |
| Database | LLDev | LLProduction |
| Render Service | LeadFlow-1 | LeadFlow-Prod |

## Local Installation

```bash
git clone https://github.com/shrujanp46-stack/LoanLead.git
cd LoanLead
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env.dev` using `.env.example` and configure
your Supabase development database credentials.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Docker

```bash
docker build -t leadflow:1.0.0 .
docker run --env-file .env.dev -p 8000:8000 leadflow:1.0.0
```

## Automated Testing

```bash
python manage.py test crm --settings=config.test_settings -v 2
```

Initial automated test results: 9 out of 9 tests passed.

## CI/CD Pipeline

Git Push
    |
GitHub Actions
    |
Automated Testing
    |
Docker Build
    |
Render Deployment

## Monitoring

- Render application logs
- Render resource metrics
- Application availability checks
- Supabase database monitoring

## Security

- Django authentication
- Role-based authorization
- CSRF protection
- Environment-based credentials
- Separate development and production databases
- HTTPS deployment

## Known Limitations

- Free Render instances may experience cold starts.
- Documents are managed through checklists.
- Automated tests use an isolated SQLite test database.
- Full production regression testing is recommended.

## Developer

S46HRUJAN

## Project Status

Core CRM implemented and deployed.