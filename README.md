# KickJudge Backend

KickJudge is a web application for scoring kickboxing matches. This repository contains the FastAPI backend. It manages users, fighters, matches, scores and the match timer.

## Features

- Login for one administrator and three judges
- Create, read, update and delete fighters
- Match creation, round control and scoring
- Undo the last score for each judge
- Calculate the winner and decision type
- SQLite database using SQLAlchemy
- Automated tests using pytest

## Run locally

Install Python 3 and open a terminal in this repository. The following commands are for Windows PowerShell.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
.\venv\Scripts\python.exe -m app.create_users
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The account setup script prompts for passwords for any missing accounts: admin, judge1, judge2 and judge3. Use your own passwords of at least eight characters. Keep the same secret key for a running environment and do not commit it to GitHub. Changing it invalidates existing login tokens.

The default database is `kickjudge.db`. A different database can be configured using the `DATABASE_URL` environment variable.

Open http://127.0.0.1:8000/docs to view the Swagger API documentation.

## Testing

In a terminal at the backend repository, set a temporary secret key if one is not already set and run:

```powershell
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
.\venv\Scripts\python.exe -m pytest
```

Tests cover authentication, fighter management, matches, scoring and the timer. The GitHub Actions workflow runs Flake8 and pytest.

## Related repositories

- [Frontend](https://github.com/rossp2005/kickJudge-frontend)
- [Deployment](https://github.com/rossp2005/kickJudge-deployment)

Developed by Ross Prizeman for Cloud Application Development at NCI.
