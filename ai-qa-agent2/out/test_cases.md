# Generated Test Cases

Generated on: 2026-02-05T12:10:08

## CreatePost-001 — CreatePost: Happy path should return 201
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 201
- **Tags:** positive, smoke
- **Payload:**
```json
{
  "title": "sample",
  "body": "sample",
  "userId": 1
}
```
- **Notes:** Valid request with expected response status.

## CreatePost-002 — CreatePost: Missing required field 'title' should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, validation
- **Payload:**
```json
{
  "body": "sample",
  "userId": 1
}
```
- **Notes:** Remove required field 'title'. Expect validation error.

## CreatePost-003 — CreatePost: Missing required field 'body' should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, validation
- **Payload:**
```json
{
  "title": "sample",
  "userId": 1
}
```
- **Notes:** Remove required field 'body'. Expect validation error.

## CreatePost-004 — CreatePost: Missing required field 'userId' should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, validation
- **Payload:**
```json
{
  "title": "sample",
  "body": "sample"
}
```
- **Notes:** Remove required field 'userId'. Expect validation error.

## CreatePost-005 — CreatePost: Type mismatch for 'userId' should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, validation
- **Payload:**
```json
{
  "title": "sample",
  "body": "sample",
  "userId": "not-an-int"
}
```
- **Notes:** Send string for integer field 'userId'.

## CreatePost-006 — CreatePost: 'title' exceeds maxLength should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, boundary
- **Payload:**
```json
{
  "title": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
  "body": "sample",
  "userId": 1
}
```
- **Notes:** 'title' exceeds maxLength 120.

## CreatePost-007 — CreatePost: 'body' exceeds maxLength should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, boundary
- **Payload:**
```json
{
  "title": "sample",
  "body": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
  "userId": 1
}
```
- **Notes:** 'body' exceeds maxLength 2000.

## CreatePost-008 — CreatePost: 'userId' below min should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, boundary
- **Payload:**
```json
{
  "title": "sample",
  "body": "sample",
  "userId": 0
}
```
- **Notes:** 'userId' below min 1.

## CreatePost-009 — CreatePost: 'userId' above max should fail
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 400
- **Tags:** negative, boundary
- **Payload:**
```json
{
  "title": "sample",
  "body": "sample",
  "userId": 1001
}
```
- **Notes:** 'userId' above max 1000.

## CreatePost-010 — CreatePost: SQLi string in 'title' should be handled safely
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 201
- **Tags:** security, sqli
- **Payload:**
```json
{
  "title": "' OR '1'='1",
  "body": "sample",
  "userId": 1
}
```
- **Notes:** Inject SQL-like input; verify no crash, no leaked errors, and output is sanitized.

## CreatePost-011 — CreatePost: XSS string in 'title' should be handled safely
- **Method:** POST
- **URL:** https://jsonplaceholder.typicode.com/posts
- **Expected Status:** 201
- **Tags:** security, xss
- **Payload:**
```json
{
  "title": "<script>alert(1)</script>",
  "body": "sample",
  "userId": 1
}
```
- **Notes:** Inject script; verify response doesn't reflect script unsafely.

## GetPost-001 — GetPost: Happy path should return 200
- **Method:** GET
- **URL:** https://jsonplaceholder.typicode.com/posts/1
- **Expected Status:** 200
- **Tags:** positive, smoke
- **Notes:** Valid request with expected response status.

## GetPost-002 — GetPost: Path param 'id' below min should fail
- **Method:** GET
- **URL:** https://jsonplaceholder.typicode.com/posts/0
- **Expected Status:** 404
- **Tags:** negative, boundary
- **Notes:** 'id' below min 1. Expect not found/validation.

