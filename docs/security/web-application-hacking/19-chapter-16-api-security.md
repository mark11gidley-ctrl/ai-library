# Chapter 16: API security


Most modern applications are an API with a front end on top, and mobile apps, partners and other services call the same API directly. APIs expose the application's real logic with nothing in the way, so access control and data exposure flaws show up there first. OWASP maintains a separate API Security Top 10, last updated in 2023.

## 16.1 The OWASP API Security Top 10 (2023)

| ID | Risk | Where this book covers it |
| --- | --- | --- |
| API1:2023 | Broken Object Level Authorization | Chapter 9 (IDOR) |
| API2:2023 | Broken Authentication | Chapter 10 |
| API3:2023 | Broken Object Property Level Authorization | This chapter and Chapter 9 (mass assignment) |
| API4:2023 | Unrestricted Resource Consumption | This chapter |
| API5:2023 | Broken Function Level Authorization | Chapter 9 |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | This chapter and Chapter 15 |
| API7:2023 | Server Side Request Forgery | Chapter 12 |
| API8:2023 | Security Misconfiguration | Chapter 14 |
| API9:2023 | Improper Inventory Management | This chapter |
| API10:2023 | Unsafe Consumption of APIs | This chapter |

Source: [OWASP API Security Project](https://owasp.org/www-project-api-security/).

## 16.2 Finding and reading the API

Start with the traffic the front end produces, then look for documentation: OpenAPI files (`/openapi.json`, `/swagger.json`, `/api-docs`), Postman collections in public repositories, and GraphQL endpoints (`/graphql`). Import an OpenAPI file into Burp or Postman and you have a list of every operation, including those the interface never calls. Mobile apps often talk to older or less protected API versions than the website.

**Improper inventory management (API9)** is about forgotten endpoints: `/api/v1/` still running beside `/api/v2/` without the newer authorization checks, staging hosts with production data, or debug endpoints left deployed. Whether you may test such hosts depends on the program's scope.

## 16.3 Property-level authorization (API3)

API3 merges two older risks:

- **Excessive data exposure.** The API returns whole database records and relies on the front end to show only some fields. Look at raw responses in Burp, not at the page: password hashes, email addresses, internal flags and other users' details often sit in JSON the interface ignores.
- **Mass assignment.** The API accepts fields the client should not set (Chapter 9).

Both are fixed with explicit response and request schemas: the API states which fields each role may read and write.

## 16.4 Unrestricted resource consumption (API4) and business flows (API6)

APIs that do work for each request can be pushed into doing too much: page sizes with no maximum, uploads with no size limit, expensive searches, or operations that cost the owner money per call, such as sending text messages or emails. A `limit=100000` that returns the whole user table is both a data exposure and a denial-of-service risk. Test with modest values; you only need to show that a limit is missing, not to exhaust the server.

API6 covers flows that are legitimate one at a time but harmful at scale: bots buying all limited stock, mass account creation for bonuses, or automated reservations. Fixes are business-level: rate limits per account and device, bot detection and purchase limits.

## 16.5 Unsafe consumption of APIs (API10)

Applications trust data from third-party and internal APIs more than user input, even when those APIs can be influenced by attackers, for example a partner's API that returns user-supplied names. Treat every API response as untrusted input: validate it, encode it on output, enforce timeouts, and do not follow redirects blindly.

## 16.6 GraphQL

GraphQL exposes one endpoint and lets the client ask for exactly the fields it wants. It brings its own testing points:

- **Introspection.** If enabled, a `__schema` query returns the whole schema, including types and fields the interface never uses. Even with introspection off, many servers suggest field names in error messages ("Did you mean `password`?").
- **Authorization per resolver.** Every field and nested object needs its own check. A `user(id: 5) { orders { cardLast4 } }` query can reach data through a relationship that skips the check on `orders`.
- **Batching and aliases.** One request can contain many operations, or the same field many times under different aliases. That lets attackers try hundreds of passwords or one-time codes in a single HTTP request, past rate limits that count requests.
- **Query depth and cost.** Deeply nested queries can exhaust the server; limit depth and cost.

The InQL Burp extension and the Web Security Academy's GraphQL topic are good places to practise ([GraphQL labs](https://portswigger.net/web-security/graphql)).

## 16.7 Lab: an API that returns too much

The Chapter 16 lab lists users with paging. The vulnerable version returns entire user records and accepts any page size.

```python
"""Chapter 16 lab: API flaws: excessive data exposure and unrestricted resource use."""
from flask import Flask, jsonify, request

USERS = [{"id": i, "username": f"user{i}", "email": f"user{i}@shop.example",
          "password_hash": f"$argon2id$v=19$m=65536,t=3,p=4$lab{i}", "is_admin": i == 1}
         for i in range(1, 2001)]
PUBLIC_FIELDS = ("id", "username")
MAX_PAGE_SIZE = 50


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)

    @app.get("/api/v1/users")
    def list_users():
        try:
            limit = int(request.args.get("limit", 20))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return jsonify(error="limit and offset must be integers"), 400
        if secure:
            # FIX: clamp page size and reject nonsense values.
            if limit < 1 or offset < 0:
                return jsonify(error="limit must be >= 1 and offset >= 0"), 400
            limit = min(limit, MAX_PAGE_SIZE)
        page = USERS[offset:offset + limit]
        if secure:
            # FIX: return only the fields this caller needs (an explicit response schema).
            page = [{k: u[k] for k in PUBLIC_FIELDS} for u in page]
        # VULNERABLE when not secure: whole database records go to the client and the
        # front end is trusted to hide the sensitive fields.
        return jsonify(users=page, count=len(page))

    return app
```

```python
from labs.api import create_app


def test_excessive_data_exposure():
    vulnerable = create_app(secure=False).test_client()
    user = vulnerable.get("/api/v1/users").get_json()["users"][0]
    assert "password_hash" in user and "email" in user

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/v1/users").get_json()["users"][0] == {"id": 1, "username": "user1"}


def test_unbounded_page_size():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/v1/users?limit=100000").get_json()["count"] == 2000

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/v1/users?limit=100000").get_json()["count"] == 50
    assert fixed.get("/api/v1/users?limit=-1").status_code == 400
```

1. **Excessive data exposure.** Each record in the vulnerable response includes the user's email, password hash and admin flag. The fixed version builds each response from an explicit list of public fields.
2. **Unbounded page size.** `limit=100000` returns all 2,000 users in one response from the vulnerable version. The fixed version clamps the page size to 50 and rejects negative values.

## 16.8 Practice targets

- **Juice Shop:** its REST API under `/rest/` and `/api/` exposes more than its interface; several challenges involve reading other users' data and finding endpoints the interface does not use.
- **crAPI** (Completely Ridiculous API) is an OWASP project built to teach the API Security Top 10, with a vehicle-owner app and a shop, run locally with Docker ([OWASP crAPI](https://owasp.org/www-project-crapi/)).
- **Web Security Academy:** the API testing topic (documentation discovery, mass assignment, server-side parameter pollution) and the GraphQL topic ([API testing labs](https://portswigger.net/web-security/api-testing)).

## 16.9 The fixes in summary

- Authorize every object, property and function on the server (Chapters 9 and 10).
- Define explicit request and response schemas per role, and serialize from them.
- Cap page sizes, upload sizes, query depth and cost; rate-limit per user and per client.
- Keep an inventory of every API version and host, retire old versions, and apply the same controls to all of them.
- Treat third-party API data as untrusted input.
- For GraphQL, disable introspection in production if the schema is not public, authorize in each resolver, and limit batching, aliases and depth.

## 16.10 Exercises

1. Add a `GET /api/v1/users/<id>` endpoint to the lab that returns one user. Make the fixed version return the full record only when the caller asks for their own ID, and public fields otherwise. Use a header to identify the caller.
2. Why does the lab clamp an oversized `limit` to 50 instead of rejecting it with an error? When would rejecting be better?
3. Write a GraphQL query that uses aliases to try three different one-time codes in a single request against a hypothetical `verifyCode(code: String!)` mutation. Why might this bypass a rate limit?
4. Pick three API Security Top 10 risks and describe, for each, one test you would run against Juice Shop's API.
5. Explain the difference between API1 and API3 with an example of each.
