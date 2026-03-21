"""
CodeCraftHub - Course Tracker API
A beginner-friendly Flask REST API that stores course data in a JSON file.
"""

import json
import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

# Initialize the Flask application
app = Flask(__name__)

# Enable CORS so the dashboard HTML file can call this API from any origin
# (needed when opening dashboard.html directly in a browser)
CORS(app)

# Path to our JSON data file (in the same folder as this script)
DATA_FILE = os.path.join(os.path.dirname(__file__), "courses.json")

# The only valid status values for a course
VALID_STATUSES = ["Not Started", "In Progress", "Completed"]


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------

def load_courses():
    """
    Read all courses from the JSON file and return them as a Python list.
    If the file does not exist yet, create it with an empty list first.
    """
    # Create the file automatically if it doesn't exist yet
    if not os.path.exists(DATA_FILE):
        save_courses([])
        return []

    try:
        with open(DATA_FILE, "r") as f:
            content = f.read().strip()
            # Handle the case where the file is empty
            if not content:
                return []
            return json.loads(content)
    except json.JSONDecodeError:
        # The file exists but contains invalid JSON
        return [], "File contains invalid JSON"
    except OSError as e:
        # Could not open/read the file (permissions, etc.)
        raise RuntimeError(f"Could not read courses file: {e}")


def save_courses(courses):
    """
    Write the given list of courses back to the JSON file.
    Uses indent=2 so the file is human-readable.
    """
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(courses, f, indent=2)
    except OSError as e:
        raise RuntimeError(f"Could not save courses file: {e}")


def get_next_id(courses):
    """
    Generate the next integer ID by finding the highest existing ID and adding 1.
    If there are no courses yet, start at 1.
    """
    if not courses:
        return 1
    return max(course["id"] for course in courses) + 1


def validate_required_fields(data, fields):
    """
    Check that all required field names are present and non-empty in 'data'.
    Returns a list of error messages (empty list means everything is fine).
    """
    errors = []
    for field in fields:
        value = data.get(field)
        # Field is missing entirely, or is an empty/whitespace-only string
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append(f"'{field}' is required and cannot be empty")
    return errors


# ---------------------------------------------------------------------------
# Error Handlers
# Make Flask return JSON instead of HTML for common HTTP errors.
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "HTTP method not allowed on this endpoint"}), 405

@app.errorhandler(415)
def unsupported_media_type(e):
    return jsonify({"error": "Content-Type must be 'application/json'"}), 415


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/api/courses", methods=["POST"])
def create_course():
    """
    POST /api/courses
    Add a new course.

    Expected JSON body:
    {
        "name":        "Course title",
        "description": "What you will learn",
        "target_date": "YYYY-MM-DD",
        "status":      "Not Started" | "In Progress" | "Completed"
    }
    """
    # Make sure the client sent JSON
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # Check that all required fields are present and non-empty
    required_fields = ["name", "description", "target_date", "status"]
    errors = validate_required_fields(data, required_fields)
    if errors:
        return jsonify({"error": "Missing required fields", "details": errors}), 400

    # Validate the status value
    status = data["status"].strip()
    if status not in VALID_STATUSES:
        return jsonify({
            "error": "Invalid status value",
            "details": f"status must be one of: {', '.join(VALID_STATUSES)}"
        }), 400

    # Validate the date format (YYYY-MM-DD)
    target_date = data["target_date"].strip()
    try:
        datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        return jsonify({
            "error": "Invalid date format",
            "details": "target_date must be in YYYY-MM-DD format (e.g. 2026-06-01)"
        }), 400

    # Load existing courses so we can calculate the next ID
    try:
        courses = load_courses()
        if isinstance(courses, tuple):
            return jsonify({"error": courses[1]}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    # Build the new course object
    new_course = {
        "id": get_next_id(courses),
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": target_date,
        "status": status,
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    }

    # Append the new course and persist it
    courses.append(new_course)
    try:
        save_courses(courses)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    # Return the newly created course with HTTP 201 Created
    return jsonify(new_course), 201


@app.route("/api/courses", methods=["GET"])
def get_courses():
    """
    GET /api/courses
    Return a list of all courses stored in courses.json.
    """
    try:
        courses = load_courses()
        if isinstance(courses, tuple):
            return jsonify({"error": courses[1]}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify(courses), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """
    GET /api/courses/<id>
    Return a single course by its integer ID.
    Returns 404 if no course with that ID exists.
    """
    try:
        courses = load_courses()
        if isinstance(courses, tuple):
            return jsonify({"error": courses[1]}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    # Search for a course whose 'id' matches the requested ID
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        return jsonify({"error": f"Course with id {course_id} not found"}), 404

    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """
    PUT /api/courses/<id>
    Update one or more fields of an existing course.
    Only the fields you include in the request body will be changed.

    Optional JSON body fields:
    {
        "name":        "Updated title",
        "description": "Updated description",
        "target_date": "YYYY-MM-DD",
        "status":      "Not Started" | "In Progress" | "Completed"
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    try:
        courses = load_courses()
        if isinstance(courses, tuple):
            return jsonify({"error": courses[1]}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    # Find the index of the course to update
    index = next((i for i, c in enumerate(courses) if c["id"] == course_id), None)
    if index is None:
        return jsonify({"error": f"Course with id {course_id} not found"}), 404

    course = courses[index]

    # Update 'name' if provided
    if "name" in data:
        name = data["name"].strip()
        if not name:
            return jsonify({"error": "'name' cannot be empty"}), 400
        course["name"] = name

    # Update 'description' if provided
    if "description" in data:
        description = data["description"].strip()
        if not description:
            return jsonify({"error": "'description' cannot be empty"}), 400
        course["description"] = description

    # Update 'target_date' if provided, with format validation
    if "target_date" in data:
        target_date = data["target_date"].strip()
        try:
            datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError:
            return jsonify({
                "error": "Invalid date format",
                "details": "target_date must be in YYYY-MM-DD format (e.g. 2026-06-01)"
            }), 400
        course["target_date"] = target_date

    # Update 'status' if provided, with allowed-values validation
    if "status" in data:
        status = data["status"].strip()
        if status not in VALID_STATUSES:
            return jsonify({
                "error": "Invalid status value",
                "details": f"status must be one of: {', '.join(VALID_STATUSES)}"
            }), 400
        course["status"] = status

    # Save the updated list back to the file
    courses[index] = course
    try:
        save_courses(courses)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """
    DELETE /api/courses/<id>
    Remove a course permanently by its integer ID.
    Returns 404 if no course with that ID exists.
    """
    try:
        courses = load_courses()
        if isinstance(courses, tuple):
            return jsonify({"error": courses[1]}), 500
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    # Filter out the course with the matching ID
    updated_courses = [c for c in courses if c["id"] != course_id]

    # If nothing was removed, the ID didn't exist
    if len(updated_courses) == len(courses):
        return jsonify({"error": f"Course with id {course_id} not found"}), 404

    try:
        save_courses(updated_courses)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": f"Course {course_id} deleted successfully"}), 200


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Read the port from the environment (Replit sets this automatically),
    # falling back to 5000 for local development.
    port = int(os.environ.get("PORT", 5000))

    print(f"- CodeCraftHub API is starting...")
    print(f"- Data will be stored in: {DATA_FILE}")
    print(f"- API will be available at: http://localhost:{port}")

    # debug=True enables auto-reload when you save the file and
    # shows detailed error pages — great for learning, but turn it
    # off before going to production.
    app.run(host="0.0.0.0", port=port, debug=True)
