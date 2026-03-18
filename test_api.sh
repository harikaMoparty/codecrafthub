#!/bin/bash
# =============================================================================
# CodeCraftHub API - Test Suite
# =============================================================================
# How to run:
#   chmod +x test_api.sh   (make it executable — only needed once)
#   ./test_api.sh          (run all tests)
#
# Or run a single curl command by copying it directly into your terminal.
# The API must be running on port 5000 before you start.
# =============================================================================

BASE_URL="http://localhost:5000/api/courses"

# Helper: print a section header
section() {
  echo ""
  echo "============================================================"
  echo "  $1"
  echo "============================================================"
}

# Helper: print a test label then run the curl command
test_case() {
  echo ""
  echo "--- $1 ---"
  shift
  "$@" | python3 -m json.tool 2>/dev/null || "$@"
  echo ""
}


# =============================================================================
# 1. GET ALL COURSES
# =============================================================================
section "1. GET ALL COURSES  —  GET /api/courses"

# Returns the full list of courses stored in courses.json.
# Expected: HTTP 200 with a JSON array of course objects.
test_case "Fetch every course" \
  curl -s -X GET "$BASE_URL"


# =============================================================================
# 2. CREATE A NEW COURSE
# =============================================================================
section "2. CREATE A COURSE  —  POST /api/courses"

# ----- 2a. Successful creation -----
# All four required fields are present and valid.
# Expected: HTTP 201 with the new course object including auto-generated id and created_at.
test_case "Create 'Git & GitHub' (success)" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "Git & GitHub",
          "description": "Learn version control with Git and collaborate on GitHub",
          "target_date": "2026-06-15",
          "status": "Not Started"
        }'

# ----- 2b. Another successful creation -----
test_case "Create 'JavaScript Essentials' (success)" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "JavaScript Essentials",
          "description": "Master variables, functions, DOM manipulation, and async/await",
          "target_date": "2026-08-01",
          "status": "In Progress"
        }'

# ----- Error: missing required fields -----
# 'description', 'target_date', and 'status' are all missing.
# Expected: HTTP 400 with a list of missing field names.
test_case "ERROR — missing description, target_date, and status" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "Incomplete Course"
        }'

# ----- Error: empty required field -----
# 'name' is present but blank — treated the same as missing.
# Expected: HTTP 400 with an error about 'name'.
test_case "ERROR — name is empty string" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "   ",
          "description": "Some description",
          "target_date": "2026-06-01",
          "status": "Not Started"
        }'

# ----- Error: invalid status -----
# 'status' must be exactly: "Not Started", "In Progress", or "Completed".
# Expected: HTTP 400 explaining the allowed values.
test_case "ERROR — invalid status value 'Pending'" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "Bad Status Course",
          "description": "Testing invalid status",
          "target_date": "2026-06-01",
          "status": "Pending"
        }'

# ----- Error: wrong date format -----
# Dates must be YYYY-MM-DD. DD-MM-YYYY and MM/DD/YYYY are rejected.
# Expected: HTTP 400 explaining the correct format.
test_case "ERROR — date in wrong format (DD-MM-YYYY)" \
  curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "Wrong Date Course",
          "description": "Testing bad date format",
          "target_date": "15-06-2026",
          "status": "Not Started"
        }'

# ----- Error: non-JSON body -----
# Content-Type header is missing so the body is not parsed as JSON.
# Expected: HTTP 400 asking for valid JSON.
test_case "ERROR — body is not JSON" \
  curl -s -X POST "$BASE_URL" \
    -d "this is plain text"


# =============================================================================
# 3. GET A SINGLE COURSE
# =============================================================================
section "3. GET ONE COURSE  —  GET /api/courses/<id>"

# ----- 3a. Successful fetch -----
# Replace '1' with any valid course ID from step 1 or 2.
# Expected: HTTP 200 with the course object for that ID.
test_case "Fetch course with id=1 (success)" \
  curl -s -X GET "$BASE_URL/1"

# ----- Error: course does not exist -----
# ID 9999 does not exist in the data file.
# Expected: HTTP 404 with a "not found" message.
test_case "ERROR — id=9999 does not exist" \
  curl -s -X GET "$BASE_URL/9999"


# =============================================================================
# 4. UPDATE A COURSE
# =============================================================================
section "4. UPDATE A COURSE  —  PUT /api/courses/<id>"

# ----- 4a. Update status only -----
# You can send just the fields you want to change — others stay the same.
# Expected: HTTP 200 with the full updated course object.
test_case "Update status of course 1 to 'Completed'" \
  curl -s -X PUT "$BASE_URL/1" \
    -H "Content-Type: application/json" \
    -d '{
          "status": "Completed"
        }'

# ----- 4b. Update multiple fields -----
# Update name, description, and target_date all at once.
# Expected: HTTP 200 with all changed fields reflected.
test_case "Update name, description, and target_date of course 2" \
  curl -s -X PUT "$BASE_URL/2" \
    -H "Content-Type: application/json" \
    -d '{
          "name": "REST API Design with Flask",
          "description": "Deep dive into building REST APIs using Python and Flask",
          "target_date": "2026-06-30"
        }'

# ----- Error: course not found -----
# Expected: HTTP 404.
test_case "ERROR — update id=9999 which does not exist" \
  curl -s -X PUT "$BASE_URL/9999" \
    -H "Content-Type: application/json" \
    -d '{
          "status": "Completed"
        }'

# ----- Error: invalid status on update -----
# The same status validation applies to PUT requests.
# Expected: HTTP 400 with allowed values.
test_case "ERROR — invalid status 'done' on update" \
  curl -s -X PUT "$BASE_URL/1" \
    -H "Content-Type: application/json" \
    -d '{
          "status": "done"
        }'

# ----- Error: empty name on update -----
# Sending an empty name is rejected the same as on creation.
# Expected: HTTP 400.
test_case "ERROR — empty name on update" \
  curl -s -X PUT "$BASE_URL/1" \
    -H "Content-Type: application/json" \
    -d '{
          "name": ""
        }'


# =============================================================================
# 5. DELETE A COURSE
# =============================================================================
section "5. DELETE A COURSE  —  DELETE /api/courses/<id>"

# ----- 5a. Successful delete -----
# Creates a temporary course first, then deletes it.
# Expected: HTTP 201 for create, then HTTP 200 for delete.
echo ""
echo "--- Creating a temporary course to delete ---"
TEMP=$(curl -s -X POST "$BASE_URL" \
  -H "Content-Type: application/json" \
  -d '{
        "name": "Temporary Course",
        "description": "This course will be deleted right away",
        "target_date": "2026-12-31",
        "status": "Not Started"
      }')
echo "$TEMP" | python3 -m json.tool 2>/dev/null

# Pull the id out of the response
TEMP_ID=$(echo "$TEMP" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)
echo ""
echo "--- Delete the temporary course (id=$TEMP_ID) ---"
curl -s -X DELETE "$BASE_URL/$TEMP_ID" | python3 -m json.tool 2>/dev/null

# ----- Error: course not found -----
# Expected: HTTP 404.
test_case "ERROR — delete id=9999 which does not exist" \
  curl -s -X DELETE "$BASE_URL/9999"


# =============================================================================
# 6. FINAL STATE — GET ALL COURSES
# =============================================================================
section "6. FINAL STATE  —  GET /api/courses"

echo ""
echo "All courses after running the full test suite:"
curl -s -X GET "$BASE_URL" | python3 -m json.tool 2>/dev/null

echo ""
echo "============================================================"
echo "  Test suite complete!"
echo "============================================================"
echo ""
