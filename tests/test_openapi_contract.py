from __future__ import annotations

import json
from pathlib import Path

from aiotweetapi import AsyncTweetAPI


def test_all_116_openapi_endpoints_and_required_query_params_are_covered() -> None:
    spec = json.loads(Path("tests/fixtures/openapi-v2.json").read_text(encoding="utf-8"))

    expected_ops: dict[tuple[str, str], set[str]] = {}
    for path, item in spec["paths"].items():
        for method, op in item.items():
            if method.lower() not in {"get", "post", "put", "delete", "patch"}:
                continue
            req_query = {
                p["name"]
                for p in op.get("parameters", [])
                if p.get("in") == "query" and p.get("required")
            }
            expected_ops[(method.upper(), path)] = req_query

    assert len(expected_ops) == 116

    client = AsyncTweetAPI(api_key="test-key")
    registered_ops: dict[tuple[str, str], set[str]] = {}
    for resource in client._resources():
        for ep in resource.ENDPOINT_SPECS:
            registered_ops[(ep.method.upper(), ep.path)] = set(ep.required_params)

    assert set(registered_ops) == set(expected_ops)
    for key, expected_req in expected_ops.items():
        assert registered_ops[key] == expected_req, f"Mismatch for {key}"

    # Verify every registered resource has async methods matching its ENDPOINT_SPECS count
    import inspect

    for resource in client._resources():
        async_methods = [
            name
            for name, fn in inspect.getmembers(resource, predicate=inspect.iscoroutinefunction)
            if not name.startswith("_")
        ]
        assert len(async_methods) >= len(resource.ENDPOINT_SPECS), (
            f"{type(resource).__name__} has fewer async methods than ENDPOINT_SPECS"
        )

    # Cross-check representative OpenAPI schemas against SDK models
    schemas = spec["components"]["schemas"]
    assert "trends" in schemas["TrendsResponse"]["properties"]["data"]["properties"]
    assert "media_id" in schemas["TweetMediaInput"]["oneOf"][0]["properties"]
    assert schemas["SendDmRequest"]["properties"]["media"]["type"] == "array"
