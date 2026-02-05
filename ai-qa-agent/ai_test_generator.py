import json

# Sample API definition (you can change later)
api_definition = {
    "endpoint": "POST /posts",
    "request": {
        "title": "qa automation",
        "body": "restassured test",
        "userId": 1
    }
}

def generate_test_cases(api):
    endpoint = api["endpoint"]
    payload = api["request"]

    tests = []

    tests.append(f"Positive: Valid payload to {endpoint} should return success status.")
    tests.append("Negative: Missing required field 'title' should return 400.")
    tests.append("Negative: Empty values for fields should return validation error.")
    tests.append("Negative: Invalid datatype for userId (string instead of int).")
    tests.append("Edge: Very large string values for title/body.")
    tests.append("Edge: Special characters in fields.")
    tests.append("Security: SQL injection attempt in title.")
    tests.append("Security: Script injection in body.")
    tests.append("Performance: Multiple rapid POST requests should not degrade response.")

    return tests


if __name__ == "__main__":
    test_cases = generate_test_cases(api_definition)

    with open("generated_tests.txt", "w") as f:
        for tc in test_cases:
            f.write(tc + "\n")

    print("AI-generated test cases saved to generated_tests.txt")

