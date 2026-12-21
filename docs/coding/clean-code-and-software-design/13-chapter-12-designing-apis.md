# Chapter 12: Designing APIs


An API is a promise to other programmers, and promises are hard to take back. Design every public interface, from a function signature to an HTTP endpoint, so that it is easy to use correctly, hard to use wrongly, and able to grow without breaking the people who already depend on it.

## 12.1 What makes an API good

Joshua Bloch's talk *How to Design a Good API and Why it Matters* summarises decades of library design at Sun and Google ([Bloch, 2006](https://doi.org/10.1145/1176617.1176622)). Its main points hold for any language:

- **Easy to learn and use, even without documentation.** Names and shapes should follow the conventions of the language and of the rest of the API.
- **Hard to misuse.** The easiest call to write should be the correct one. Invalid combinations should be impossible to express or should fail immediately.
- **As small as possible, but no smaller.** “When in doubt, leave it out.” You can add a function later; you can almost never remove one.
- **Implementation details stay hidden.** Anything callers can observe, they will come to rely on.

That last point has a name. **Hyrum's law**: with enough users, every observable behaviour of your system will be depended on by somebody, whatever the documentation promises ([Wright, hyrumslaw.com](https://www.hyrumslaw.com/)). The order of a dictionary you return, the exact text of an error message and how long a call takes all become part of your API in practice.

## 12.2 Function and library APIs in Python

Earlier chapters covered the building blocks: clear names (Chapter 2), few parameters and keyword-only flags (Chapter 3), and precise exceptions (Chapter 5). Three more habits matter for code other people import.

**Accept general types, return specific ones.** A function that only iterates should accept any `Iterable`, not just `list`. A function should return a concrete, documented type, so callers know what they can do with it.

**Make the safe choice the default.** If a function can verify TLS certificates, verification is on unless a caller explicitly turns it off, and the parameter to turn it off has an alarming name.

**Evolve without breaking.** Add new parameters with defaults at the end, or as keyword-only. When you must remove or rename something, deprecate it first: keep it working for at least one release, emit a `DeprecationWarning` that says what to use instead, and remove it later ([Python, warnings module](https://docs.python.org/3/library/warnings.html)).

```python
import warnings


def fetch_report(report_id: str, *, timeout_seconds: float = 30.0, timeout: float | None = None) -> str:
    if timeout is not None:
        warnings.warn(
            "fetch_report(timeout=...) is deprecated; use timeout_seconds=... instead",
            DeprecationWarning,
            stacklevel=2,           # point the warning at the caller's line
        )
        timeout_seconds = timeout
    return f"report {report_id} (timeout {timeout_seconds:g}s)"


assert fetch_report("r1") == "report r1 (timeout 30s)"
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert fetch_report("r1", timeout=5) == "report r1 (timeout 5s)"
assert caught[0].category is DeprecationWarning
assert "timeout_seconds" in str(caught[0].message)
```

## 12.3 Version numbers that mean something

**Semantic Versioning** gives version numbers a contract: MAJOR.MINOR.PATCH, where you bump PATCH for backwards-compatible bug fixes, MINOR for backwards-compatible additions, and MAJOR for anything that breaks existing callers ([Semantic Versioning 2.0.0](https://semver.org/)). Python packaging uses its own version scheme, which is compatible with this style ([PEP 440](https://peps.python.org/pep-0440/)).

The hard part is honesty about what counts as breaking. Removing a function obviously breaks callers. So, by Hyrum's law, can changing a default, raising a different exception, or returning results in a different order. Keep a changelog that lists such changes under each release ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)).

## 12.4 HTTP APIs: resources and methods

For web APIs, the most common style organises the API around **resources** (nouns such as `/orders` and `/orders/42`) acted on by the standard HTTP **methods**. The meanings of the methods are defined in RFC 9110, *HTTP Semantics* ([Fielding, Nottingham and Reschke, 2022](https://www.rfc-editor.org/rfc/rfc9110)). The style descends from Roy Fielding's description of REST ([Fielding, 2000](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm)), although most “REST APIs” use only part of it.

| Method | Use | Safe | Idempotent |
| --- | --- | --- | --- |
| GET | Read a resource or collection | Yes | Yes |
| POST | Create a resource, or run an action | No | No |
| PUT | Replace a resource completely | No | Yes |
| PATCH | Change part of a resource | No | Not necessarily |
| DELETE | Remove a resource | No | Yes |

**Safe** means the request does not change server state, so clients, caches and crawlers may repeat it freely. **Idempotent** means sending it twice has the same effect as sending it once, so clients may retry it after a timeout. A `GET` that deletes something, a pattern that turns up surprisingly often, breaks both promises.

Status codes tell clients what happened without parsing the body: `200 OK`, `201 Created` (with a `Location` header), `204 No Content`, `400 Bad Request` for malformed input, `401` for missing authentication, `403` for an authenticated caller without permission, `404 Not Found`, `409 Conflict`, `422 Unprocessable Content` for well-formed but invalid input, `429 Too Many Requests`, and `5xx` for server failures.

## 12.5 Errors that clients can act on

Return errors in one consistent, machine-readable shape. RFC 9457, *Problem Details for HTTP APIs*, defines a standard JSON format with `type`, `title`, `status`, `detail` and `instance` fields, plus any extension fields you need ([Nottingham, Wilde and Dalal, 2023](https://www.rfc-editor.org/rfc/rfc9457)).

Here is a small orders API written as a WSGI application, using only the standard library so it can be tested without a network ([PEP 3333](https://peps.python.org/pep-3333/)). Real projects would use a framework such as Flask, FastAPI or Django, but the design questions are the same.

```python
import io
import json
from wsgiref.util import setup_testing_defaults

ORDERS: dict[int, dict] = {}


def problem(start_response, status: int, title: str, detail: str, **extra):
    body = json.dumps({"type": "about:blank", "title": title, "status": status, "detail": detail, **extra})
    start_response(f"{status} {title}", [("Content-Type", "application/problem+json")])
    return [body.encode()]


def send_json(start_response, status: str, payload, headers=()):
    start_response(status, [("Content-Type", "application/json"), *headers])
    return [json.dumps(payload).encode()]


def app(environ, start_response):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    if path == "/orders" and method == "POST":
        try:
            size = int(environ.get("CONTENT_LENGTH") or 0)
            data = json.loads(environ["wsgi.input"].read(size))
        except json.JSONDecodeError:
            return problem(start_response, 400, "Bad Request", "body is not valid JSON")
        errors = {}
        if not isinstance(data.get("sku"), str) or not data["sku"]:
            errors["sku"] = "required, non-empty string"
        if not isinstance(data.get("quantity"), int) or data["quantity"] < 1:
            errors["quantity"] = "required, integer of at least 1"
        if errors:
            return problem(start_response, 422, "Unprocessable Content", "order is invalid", errors=errors)
        order_id = len(ORDERS) + 1
        ORDERS[order_id] = {"id": order_id, "sku": data["sku"], "quantity": data["quantity"]}
        return send_json(start_response, "201 Created", ORDERS[order_id], [("Location", f"/orders/{order_id}")])
    if path.startswith("/orders/") and method == "GET":
        order = ORDERS.get(int(path.rsplit("/", 1)[1])) if path.rsplit("/", 1)[1].isdigit() else None
        if order is None:
            return problem(start_response, 404, "Not Found", f"no order at {path}")
        return send_json(start_response, "200 OK", order)
    return problem(start_response, 405, "Method Not Allowed", f"{method} {path} is not supported")


def call(method: str, path: str, body: dict | bytes | None = None):
    raw = body if isinstance(body, bytes) else json.dumps(body).encode() if body is not None else b""
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path,
               "CONTENT_LENGTH": str(len(raw)), "wsgi.input": io.BytesIO(raw)}
    setup_testing_defaults(environ)
    seen = {}
    def start_response(status, headers):
        seen["status"], seen["headers"] = status, dict(headers)
    payload = json.loads(b"".join(app(environ, start_response)))
    return seen["status"], seen["headers"], payload


status, headers, order = call("POST", "/orders", {"sku": "pen", "quantity": 2})
assert status == "201 Created" and headers["Location"] == "/orders/1"
assert call("GET", "/orders/1")[2] == {"id": 1, "sku": "pen", "quantity": 2}

status, headers, err = call("POST", "/orders", {"sku": "", "quantity": 0})
assert status.startswith("422") and headers["Content-Type"] == "application/problem+json"
assert set(err["errors"]) == {"sku", "quantity"}           # every problem reported at once

assert call("POST", "/orders", b"{not json")[0].startswith("400")
assert call("GET", "/orders/99")[0].startswith("404")
```

Notice three choices. Validation reports every invalid field at once, so a client fixes them in one round trip. The `201` response says where the new resource lives. And every error, whatever went wrong, has the same shape, so a client needs one error-handling path.

## 12.6 Pagination, retries and versioning

**Paginate every collection** from day one. Adding pagination later breaks every client that assumed it got everything. **Cursor-based pagination** returns an opaque token pointing just past the last item; unlike page numbers, it stays correct when items are inserted or deleted between requests.

```python
import base64
import json


def encode_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"after": last_id}).encode()).decode()


def decode_cursor(cursor: str | None) -> int:
    return json.loads(base64.urlsafe_b64decode(cursor))["after"] if cursor else 0


def list_page(items: list[dict], cursor: str | None = None, limit: int = 2) -> dict:
    after = decode_cursor(cursor)
    page = [item for item in items if item["id"] > after][:limit]
    more = bool(page) and any(item["id"] > page[-1]["id"] for item in items)
    return {"items": page, "next_cursor": encode_cursor(page[-1]["id"]) if more else None}


items = [{"id": n} for n in range(1, 6)]
first = list_page(items)
items.insert(0, {"id": 0})                    # a new item arrives between requests
second = list_page(items, first["next_cursor"])
assert [i["id"] for i in first["items"]] == [1, 2]
assert [i["id"] for i in second["items"]] == [3, 4]    # nothing skipped or repeated
```

The cursor is base64-encoded so clients treat it as opaque. That leaves you free to change what is inside it later, which is the whole point.

**Make unsafe requests retryable.** Networks drop responses, so clients retry. For `POST` requests that create things or move money, accept an **idempotency key** header: the server stores the result for each key and returns the same result if the key is seen again, as payment providers such as Stripe do ([Stripe API, idempotent requests](https://docs.stripe.com/api/idempotent_requests)).

**Version only when you must break.** Most changes can be additive: new endpoints, new optional fields, new optional parameters. Clients should ignore fields they do not recognise. When you truly must break compatibility, put the major version in the path (`/v2/orders`) or a header, run old and new side by side, and give clients a published deprecation date.

## 12.7 Describe the contract

An API's contract should be written down in a machine-readable form that generates documentation, client libraries and tests. For HTTP APIs the standard is the **OpenAPI Specification** ([OpenAPI Initiative](https://spec.openapis.org/oas/latest.html)); for RPC-style APIs, Protocol Buffers with gRPC is common. Frameworks such as FastAPI generate OpenAPI documents from type hints. Whether you write the specification first or generate it, check it into the repository and review changes to it as carefully as changes to code, because it is the part other teams depend on.

## 12.8 Exercises

1. Add `GET /orders` to the WSGI example, returning a page of orders with a cursor. Write tests for the first page, a middle page and the last page.
2. Add idempotency-key support to `POST /orders`: the same key with the same body returns the original order, and the same key with a different body returns `409 Conflict`.
3. Look at a public API you use (GitHub, Stripe, a weather service). List three design decisions it made about errors, pagination or versioning, and say whether you would copy them.
4. A colleague wants to rename a widely used function `get_users(active)` to `list_users(*, include_inactive=False)`. Plan the deprecation: what ships in each release, what warnings say, and when the old name disappears.
