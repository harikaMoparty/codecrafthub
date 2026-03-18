# CodeCraftHub

A beginner-friendly REST API for developers to track courses they want to learn.
Built with Python and Flask, it stores all data in a simple JSON file — no database setup required.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Project Structure](#project-structure)
4. [Installation](#installation)
5. [Running the Application](#running-the-application)
6. [API Endpoints](#api-endpoints)
7. [Testing the API](#testing-the-api)
8. [Troubleshooting](#troubleshooting)

---

## Project Overview

CodeCraftHub is a learning exercise designed to help beginners understand how REST APIs work.
It demonstrates the four core operations every API needs — usually called **CRUD**:

| Letter | Stands For | HTTP Method | What it does |
|--------|-----------|-------------|--------------|
| C | Create | `POST` | Add a new course |
| R | Read | `GET` | Fetch one or all courses |
| U | Update | `PUT` | Edit an existing course |
| D | Delete | `DELETE` | Remove a course |

All course data is saved to a file called `courses.json` so it persists between restarts.

---

## Features

- Add courses you want to learn, track, or have completed
- Automatically generates a unique ID and timestamp for every course
- Enforces three status values: `Not Started`, `In Progress`, `Completed`
- Validates all required fields and returns helpful error messages
- Creates `courses.json` automatically on first run — no setup needed
- Fully commented source code designed for beginners

---

## Project Structure

```
codecrafthub/
├── app.py            ← Main application — all routes and logic live here
├── courses.json      ← Where course data is stored (created automatically)
├── requirements.txt  ← Python packages the project depends on
├── test_api.sh       ← Shell script to test every endpoint
└── README.md         ← This file
```

**What each file does:**

- **`app.py`** — The heart of the project. Contains the Flask application, all five API
  routes, helper functions for reading/writing JSON, and input validation.
- **`courses.json`** — A plain text file formatted as JSON. Think of it as a very simple
  spreadsheet. You can open it in any text editor to see your data.
- **`requirements.txt`** — Lists the external packages Flask needs. Used by pip to install them.
- **`test_api.sh`** — A script full of `curl` commands that test every endpoint and error case.

---

## Installation

Follow these steps in order. You only need to do this once.

### Step 1 — Make sure Python is installed

Open a terminal and run:

```bash
python3 --version
```

You should see something like `Python 3.11.x`. If you get an error, download Python from
[python.org](https://www.python.org/downloads/).

### Step 2 — Download or clone the project

If you have Git:

```bash
git clone <your-repo-url>
cd codecrafthub
```

Or just download the files and navigate to the folder in your terminal.

### Step 3 — Create a virtual environment (recommended)

A virtual environment keeps this project's packages separate from the rest of your system.

```bash
# Create the virtual environment
python3 -m venv venv

# Activate it — macOS / Linux:
source venv/bin/activate

# Activate it — Windows:
venv\Scripts\activate
```

Your terminal prompt should now start with `(venv)`.

### Step 4 — Install Flask

```bash
pip install -r requirements.txt
```

This reads `requirements.txt` and installs Flask automatically.

---

## Running the Application

Start the server with:

```bash
python3 app.py
```

You should see output similar to:

```
Starting CodeCraftHub API on port 5000
Data file: /path/to/codecrafthub/courses.json
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

The API is now running at `http://localhost:5000`.
Keep this terminal window open while you test — closing it stops the server.

> **Tip:** `debug=True` in `app.py` means the server automatically restarts whenever
> you save the file. You do not need to stop and restart it manually during development.

---

## API Endpoints

Every endpoint starts with `/api/courses`.
All request bodies must be sent as JSON with the header `Content-Type: application/json`.

### Course Object

Every course returned by the API looks like this:

```json
{
  "id": 1,
  "name": "Python for Beginners",
  "description": "Learn Python fundamentals from scratch",
  "target_date": "2026-06-01",
  "status": "In Progress",
  "created_at": "2026-03-18T08:00:00Z"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Auto-generated. Starts at 1 and counts up. |
| `name` | string | The course title. Required. |
| `description` | string | What the course covers. Required. |
| `target_date` | string | When you want to finish it. Format: `YYYY-MM-DD`. Required. |
| `status` | string | Must be `"Not Started"`, `"In Progress"`, or `"Completed"`. Required. |
| `created_at` | string | Auto-generated UTC timestamp. |

---

### GET /api/courses — List all courses

Returns every course in the data file.

```bash
curl -s http://localhost:5000/api/courses
```

**Successful response — HTTP 200:**

```json
[
  {
    "id": 1,
    "name": "Python for Beginners",
    "description": "Learn Python fundamentals from scratch",
    "target_date": "2026-06-01",
    "status": "In Progress",
    "created_at": "2026-03-18T08:00:00Z"
  },
  {
    "id": 2,
    "name": "REST API Design",
    "description": "Understand how to design and build RESTful APIs",
    "target_date": "2026-07-15",
    "status": "Not Started",
    "created_at": "2026-03-18T08:00:00Z"
  }
]
```

Returns an empty array `[]` if no courses have been added yet.

---

### POST /api/courses — Add a new course

Creates a new course. All four fields are required.

```bash
curl -s -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Git & GitHub",
    "description": "Learn version control and collaboration on GitHub",
    "target_date": "2026-06-15",
    "status": "Not Started"
  }'
```

**Successful response — HTTP 201 Created:**

```json
{
  "id": 3,
  "name": "Git & GitHub",
  "description": "Learn version control and collaboration on GitHub",
  "target_date": "2026-06-15",
  "status": "Not Started",
  "created_at": "2026-03-18T09:15:00Z"
}
```

---

### GET /api/courses/\<id\> — Get one course

Fetches a single course by its ID number.

```bash
curl -s http://localhost:5000/api/courses/1
```

**Successful response — HTTP 200:**

```json
{
  "id": 1,
  "name": "Python for Beginners",
  "description": "Learn Python fundamentals from scratch",
  "target_date": "2026-06-01",
  "status": "In Progress",
  "created_at": "2026-03-18T08:00:00Z"
}
```

**Error — course not found — HTTP 404:**

```json
{
  "error": "Course with id 99 not found"
}
```

---

### PUT /api/courses/\<id\> — Update a course

Updates an existing course. You only need to send the fields you want to change —
any field you leave out stays the same.

```bash
# Update just the status
curl -s -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Completed"
  }'
```

```bash
# Update multiple fields at once
curl -s -X PUT http://localhost:5000/api/courses/2 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "REST API Design with Flask",
    "target_date": "2026-08-01",
    "status": "In Progress"
  }'
```

**Successful response — HTTP 200** (returns the full updated course):

```json
{
  "id": 1,
  "name": "Python for Beginners",
  "description": "Learn Python fundamentals from scratch",
  "target_date": "2026-06-01",
  "status": "Completed",
  "created_at": "2026-03-18T08:00:00Z"
}
```

---

### DELETE /api/courses/\<id\> — Delete a course

Permanently removes a course by ID.

```bash
curl -s -X DELETE http://localhost:5000/api/courses/1
```

**Successful response — HTTP 200:**

```json
{
  "message": "Course 1 deleted successfully"
}
```

**Error — course not found — HTTP 404:**

```json
{
  "error": "Course with id 1 not found"
}
```

---

### Error Reference

| What went wrong | HTTP status | Example response |
|-----------------|-------------|-----------------|
| Missing required field(s) | `400` | `{"error": "Missing required fields", "details": ["'name' is required..."]}` |
| Invalid status value | `400` | `{"error": "Invalid status value", "details": "status must be one of: ..."}` |
| Wrong date format | `400` | `{"error": "Invalid date format", "details": "target_date must be YYYY-MM-DD"}` |
| Body is not JSON | `415` | `{"error": "Content-Type must be 'application/json'"}` |
| Course ID not found | `404` | `{"error": "Course with id 5 not found"}` |
| Wrong HTTP method | `405` | `{"error": "HTTP method not allowed on this endpoint"}` |

---

## Testing the API

### Option 1 — Run the test script (easiest)

The included script tests every endpoint and every error case automatically:

```bash
# Make it executable (only needed once)
chmod +x test_api.sh

# Run all tests
./test_api.sh
```

### Option 2 — Test one endpoint at a time

Copy any `curl` command from the [API Endpoints](#api-endpoints) section and paste it
directly into your terminal while the server is running.

### Option 3 — Use a GUI tool (no terminal needed)

Tools like [Postman](https://www.postman.com/) or [Insomnia](https://insomnia.rest/)
let you send API requests through a visual interface — great if you prefer not to use
the terminal.

Set the request URL to `http://localhost:5000/api/courses`, choose your HTTP method
from the dropdown, and paste the JSON body into the Body tab.

---

## Troubleshooting

### "Address already in use" when starting the server

Another program is using port 5000. Find and stop it:

```bash
# macOS / Linux — find what is on port 5000
lsof -i :5000

# Then kill it (replace 12345 with the PID from the output above)
kill 12345
```

On macOS, AirPlay Receiver uses port 5000 by default. You can turn it off in
**System Settings → General → AirDrop & Handoff → AirPlay Receiver**.

Alternatively, change the port in `app.py`:
```python
app.run(host="0.0.0.0", port=8080, debug=True)
```

---

### "ModuleNotFoundError: No module named 'flask'"

Flask is not installed in your current environment. Run:

```bash
pip install -r requirements.txt
```

If that doesn't work, make sure your virtual environment is activated (you should
see `(venv)` at the start of your terminal prompt).

---

### curl returns an empty response or connection refused

The server is not running. Start it in a separate terminal window:

```bash
python3 app.py
```

---

### "JSONDecodeError" or garbled output from curl

Make sure you include `-H "Content-Type: application/json"` in your `curl` command
and that your JSON body uses double quotes (`"`) not smart/curly quotes.

---

### courses.json contains unexpected data

You can reset it to a clean state by replacing its content with an empty array:

```bash
echo "[]" > courses.json
```

This deletes all courses — the next `POST` request will start IDs back from 1.

---

### Changes to app.py are not reflected

If `debug=True` is set, the server reloads automatically when you save. If it does not,
stop the server with `Ctrl+C` and start it again with `python3 app.py`.
