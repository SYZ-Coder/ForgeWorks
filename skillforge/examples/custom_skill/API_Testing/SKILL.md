---
name: API Testing
description: This skill should be used when the user asks to "test an API", "verify API endpoints", "test REST endpoints", "check API responses", or mentions API testing, endpoint verification, or integration testing.
version: 0.1.0
---

# API Testing Skill

This skill provides systematic API testing methodology.

## Testing Methodology

### Step 1: Endpoint Discovery
- Identify all API endpoints (from OpenAPI spec or code)
- Map HTTP methods (GET/POST/PUT/DELETE)
- Document request/response schemas

### Step 2: Authentication Testing
- Valid auth → expected access
- Invalid auth → 401/403
- Expired token → proper error
- Missing auth → proper error

### Step 3: Happy Path
- Valid input → expected output
- Correct status codes
- Correct response structure

### Step 4: Error Paths
- Invalid input → 400
- Unauthorized → 401
- Forbidden → 403
- Not found → 404
- Server error → 500

### Step 5: Edge Cases
- Empty input
- Max length input
- Special characters
- Concurrent requests

## Output Guidelines
- Always include HTTP status codes
- Document request/response examples
- Categorize issues by severity
