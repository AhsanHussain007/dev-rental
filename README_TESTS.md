Running automated Selenium tests (Chrome headless)

Prerequisites
- Python 3.8+
- The application server running locally on `http://localhost:5000` (run `node server.js`).
- A MongoDB instance accessible to the app (the app defaults to `mongodb://127.0.0.1:27017`).

Quick local run

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate; pip install -r requirements.txt
```

2. Start the app and ensure MongoDB is running:

```powershell
node server.js
```

3. In another shell run tests:

```powershell
pytest tests -q
```

Notes for CI / Jenkins on AWS EC2
- The tests require Chrome and ChromeDriver available in the runtime. On Jenkins agents you can either:
  - Use a Docker image that already contains Chrome + ChromeDriver (or the official Selenium standalone images), or
  - Build a custom Docker image that installs Chrome and ChromeDriver and then runs the tests.

Test design
- Tests are implemented in `tests/test_selenium.py` and cover navigation, registration, login, manager/customer flows, DVD CRUD and rental/payment flows.
