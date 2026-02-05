from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ValidationError


# ----------------------------
# Models (validated input)
# ----------------------------

class PropertySpec(BaseModel):
    type: str
    min: Optional[int] = None
    max: Optional[int] = None
    maxLength: Optional[int] = None


class RequestSchema(BaseModel):
    required: List[str] = Field(default_factory=list)
    properties: Dict[str, PropertySpec] = Field(default_factory=dict)


class EndpointSpec(BaseModel):
    name: str
    method: str
    path: str
    headers: Optional[Dict[str, str]] = None
    requestSchema: Optional[RequestSchema] = None
    pathParams: Optional[Dict[str, PropertySpec]] = None
    expected: Dict[str, Any]


class ApiSpec(BaseModel):
    baseUrl: str
    endpoints: List[EndpointSpec]


# ----------------------------
# Output test case model
# ----------------------------

@dataclass
class TestCase:
    id: str
    title: str
    method: str
    url: str
    headers: Dict[str, str]
    payload: Optional[Dict[str, Any]]
    expected_status: int
    tags: List[str]
    notes: str


# ----------------------------
# Test generation logic
# ----------------------------

SQLI_STRINGS = ["' OR '1'='1", "\" OR \"1\"=\"1", "admin'--"]
XSS_STRINGS = ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>"]


def _make_id(prefix: str, idx: int) -> str:
    return f"{prefix}-{idx:03d}"


def _build_url(base: str, path: str, path_params: Optional[Dict[str, Any]] = None) -> str:
    if not path_params:
        return base.rstrip("/") + path
    url = path
    for k, v in path_params.items():
        url = url.replace("{" + k + "}", str(v))
    return base.rstrip("/") + url


def _sample_valid_payload(schema: RequestSchema) -> Dict[str, Any]:
    payload: Dict[str, Any] = {}
    for field_name, spec in schema.properties.items():
        if spec.type == "string":
            payload[field_name] = "sample"
        elif spec.type == "integer":
            payload[field_name] = max(spec.min or 1, 1)
        else:
            payload[field_name] = "sample"
    # ensure required are present
    for r in schema.required:
        payload.setdefault(r, "sample")
    return payload


def generate_for_endpoint(api: ApiSpec, ep: EndpointSpec) -> List[TestCase]:
    cases: List[TestCase] = []
    method = ep.method.upper()
    expected_status = int(ep.expected.get("status", 200))
    headers = ep.headers or {}

    # Path param default
    path_params: Optional[Dict[str, Any]] = None
    if ep.pathParams:
        path_params = {}
        for k, spec in ep.pathParams.items():
            if spec.type == "integer":
                path_params[k] = max(spec.min or 1, 1)
            else:
                path_params[k] = "1"

    base_url = api.baseUrl
    url = _build_url(base_url, ep.path, path_params)

    idx = 1

    # 1) Happy path
    payload = None
    if ep.requestSchema:
        payload = _sample_valid_payload(ep.requestSchema)

    cases.append(TestCase(
        id=_make_id(ep.name, idx),
        title=f"{ep.name}: Happy path should return {expected_status}",
        method=method,
        url=url,
        headers=headers,
        payload=payload,
        expected_status=expected_status,
        tags=["positive", "smoke"],
        notes="Valid request with expected response status."
    ))
    idx += 1

    # 2) Missing required fields (if POST/PUT/PATCH and schema present)
    if ep.requestSchema and method in ("POST", "PUT", "PATCH"):
        for r in ep.requestSchema.required[:3]:  # limit to keep output reasonable
            bad = dict(payload or {})
            bad.pop(r, None)
            cases.append(TestCase(
                id=_make_id(ep.name, idx),
                title=f"{ep.name}: Missing required field '{r}' should fail",
                method=method,
                url=url,
                headers=headers,
                payload=bad,
                expected_status=400,  # typical validation status; adjust per API
                tags=["negative", "validation"],
                notes=f"Remove required field '{r}'. Expect validation error."
            ))
            idx += 1

    # 3) Type mismatch (if schema present)
    if ep.requestSchema and method in ("POST", "PUT", "PATCH"):
        for field_name, spec in list(ep.requestSchema.properties.items())[:3]:
            bad = dict(payload or {})
            if spec.type == "integer":
                bad[field_name] = "not-an-int"
                cases.append(TestCase(
                    id=_make_id(ep.name, idx),
                    title=f"{ep.name}: Type mismatch for '{field_name}' should fail",
                    method=method,
                    url=url,
                    headers=headers,
                    payload=bad,
                    expected_status=400,
                    tags=["negative", "validation"],
                    notes=f"Send string for integer field '{field_name}'."
                ))
                idx += 1

    # 4) Boundary tests (integer min/max, string maxLength)
    if ep.requestSchema and method in ("POST", "PUT", "PATCH"):
        for field_name, spec in ep.requestSchema.properties.items():
            if spec.type == "integer":
                if spec.min is not None:
                    bad = dict(payload or {})
                    bad[field_name] = spec.min - 1
                    cases.append(TestCase(
                        id=_make_id(ep.name, idx),
                        title=f"{ep.name}: '{field_name}' below min should fail",
                        method=method,
                        url=url,
                        headers=headers,
                        payload=bad,
                        expected_status=400,
                        tags=["negative", "boundary"],
                        notes=f"'{field_name}' below min {spec.min}."
                    ))
                    idx += 1
                if spec.max is not None:
                    bad = dict(payload or {})
                    bad[field_name] = spec.max + 1
                    cases.append(TestCase(
                        id=_make_id(ep.name, idx),
                        title=f"{ep.name}: '{field_name}' above max should fail",
                        method=method,
                        url=url,
                        headers=headers,
                        payload=bad,
                        expected_status=400,
                        tags=["negative", "boundary"],
                        notes=f"'{field_name}' above max {spec.max}."
                    ))
                    idx += 1

            if spec.type == "string" and spec.maxLength is not None:
                bad = dict(payload or {})
                bad[field_name] = "A" * (spec.maxLength + 1)
                cases.append(TestCase(
                    id=_make_id(ep.name, idx),
                    title=f"{ep.name}: '{field_name}' exceeds maxLength should fail",
                    method=method,
                    url=url,
                    headers=headers,
                    payload=bad,
                    expected_status=400,
                    tags=["negative", "boundary"],
                    notes=f"'{field_name}' exceeds maxLength {spec.maxLength}."
                ))
                idx += 1

    # 5) Security strings (SQLi/XSS) for string fields
    if ep.requestSchema and method in ("POST", "PUT", "PATCH"):
        string_fields = [k for k, v in ep.requestSchema.properties.items() if v.type == "string"]
        if string_fields:
            f1 = string_fields[0]
            bad = dict(payload or {})
            bad[f1] = SQLI_STRINGS[0]
            cases.append(TestCase(
                id=_make_id(ep.name, idx),
                title=f"{ep.name}: SQLi string in '{f1}' should be handled safely",
                method=method,
                url=url,
                headers=headers,
                payload=bad,
                expected_status=expected_status,  # often still 2xx but should not break/reflect
                tags=["security", "sqli"],
                notes="Inject SQL-like input; verify no crash, no leaked errors, and output is sanitized."
            ))
            idx += 1

            bad2 = dict(payload or {})
            bad2[f1] = XSS_STRINGS[0]
            cases.append(TestCase(
                id=_make_id(ep.name, idx),
                title=f"{ep.name}: XSS string in '{f1}' should be handled safely",
                method=method,
                url=url,
                headers=headers,
                payload=bad2,
                expected_status=expected_status,
                tags=["security", "xss"],
                notes="Inject script; verify response doesn't reflect script unsafely."
            ))
            idx += 1

    # 6) Path param boundary for GET endpoints
    if ep.pathParams and method == "GET":
        for k, spec in ep.pathParams.items():
            if spec.type == "integer" and spec.min is not None:
                bad_url = _build_url(base_url, ep.path, {k: spec.min - 1})
                cases.append(TestCase(
                    id=_make_id(ep.name, idx),
                    title=f"{ep.name}: Path param '{k}' below min should fail",
                    method=method,
                    url=bad_url,
                    headers=headers,
                    payload=None,
                    expected_status=404,  # typical for missing id
                    tags=["negative", "boundary"],
                    notes=f"'{k}' below min {spec.min}. Expect not found/validation."
                ))
                idx += 1

    return cases


# ----------------------------
# Reporting
# ----------------------------

def write_outputs(out_dir: str, cases: List[TestCase]) -> None:
    os.makedirs(out_dir, exist_ok=True)

    # JSON output
    json_path = os.path.join(out_dir, "test_cases.json")
    with open(json_path, "w") as f:
        json.dump([case.__dict__ for case in cases], f, indent=2)

    # Markdown output
    md_path = os.path.join(out_dir, "test_cases.md")
    with open(md_path, "w") as f:
        f.write("# Generated Test Cases\n\n")
        f.write(f"Generated on: {datetime.now().isoformat(timespec='seconds')}\n\n")
        for c in cases:
            f.write(f"## {c.id} — {c.title}\n")
            f.write(f"- **Method:** {c.method}\n")
            f.write(f"- **URL:** {c.url}\n")
            f.write(f"- **Expected Status:** {c.expected_status}\n")
            f.write(f"- **Tags:** {', '.join(c.tags)}\n")
            if c.payload is not None:
                f.write(f"- **Payload:**\n```json\n{json.dumps(c.payload, indent=2)}\n```\n")
            f.write(f"- **Notes:** {c.notes}\n\n")

    # JMeter CSV (optional data-driven input example)
    csv_path = os.path.join(out_dir, "jmeter_data.csv")
    with open(csv_path, "w") as f:
        f.write("id,method,url,expected_status,payload\n")
        for c in cases:
            payload_str = json.dumps(c.payload) if c.payload is not None else ""
            payload_str = payload_str.replace('"', '""')  # CSV escape
            f.write(f"\"{c.id}\",\"{c.method}\",\"{c.url}\",\"{c.expected_status}\",\"{payload_str}\"\n")


def main():
    parser = argparse.ArgumentParser(description="AI-QA Agent: Generate test cases from a lightweight API spec.")
    parser.add_argument("--spec", default="spec.json", help="Path to API spec JSON")
    parser.add_argument("--out", default="out", help="Output directory")
    args = parser.parse_args()

    try:
        with open(args.spec, "r") as f:
            data = json.load(f)
        api = ApiSpec(**data)
    except (OSError, json.JSONDecodeError, ValidationError) as e:
        print("Failed to read/validate spec:", e)
        raise SystemExit(1)

    all_cases: List[TestCase] = []
    for ep in api.endpoints:
        all_cases.extend(generate_for_endpoint(api, ep))

    write_outputs(args.out, all_cases)
    print(f"Generated {len(all_cases)} test cases -> {args.out}/test_cases.md and test_cases.json")


if __name__ == "__main__":
    main()

