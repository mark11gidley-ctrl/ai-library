# Chapter 9: Broken access control


Broken access control means a user can do or see something their role should not allow. It has been number one in the OWASP Top 10 since the 2021 edition and is one of the most frequently reported flaws in bug bounty programs, because it needs no clever payload, only a changed ID or a request the interface never offered. Authentication answers "who are you?"; access control answers "are you allowed to do this, to this object, right now?", and must answer it on every request.

## 9.1 The shapes it takes

- **Insecure direct object references (IDOR).** The application takes an object identifier from the request (`/api/invoices/102`) and returns the object without checking that it belongs to the caller. API security calls the same flaw broken object level authorization, or BOLA (Chapter 16).
- **Horizontal escalation.** Acting on another user at your own privilege level: reading their messages, changing their address.
- **Vertical escalation.** Gaining a higher role: reaching admin functions as a normal user.
- **Missing function-level checks.** The admin page hides its link from normal users but never checks their role when the request arrives.
- **Mass assignment.** The server copies every field from a request body into a database record, so a user can set fields they should not, such as `role`, `is_verified` or `balance`.
- **Trusting the client for decisions.** Checks based on a cookie like `admin=false`, a hidden field, the `Referer` header or a front-end route guard.
- **Step skipping.** A multi-step process (checkout, approval, password change) checks permissions on step one but not on the final request.
- **Path traversal**, which reaches files rather than records, is covered in Chapter 13.

## 9.2 How to test

Access control testing is methodical rather than clever:

1. **Create at least two accounts per role**: user A and user B, and an admin if you can.
2. **Browse as the most privileged account**, capturing every request in Burp. This builds a list of everything the application can do.
3. **Replay each request with a less privileged session.** Swap the cookie or `Authorization` header for user B's or an anonymous session's. Compare the responses. The Autorize extension automates this replay as you browse.
4. **Change identifiers.** For every ID in a path, query, body or header, substitute one belonging to user B. Try sequential numbers, IDs from elsewhere in the app, and IDs in other formats the app accepts.
5. **Change methods and paths.** If `POST /api/users/5/delete` is blocked, try `DELETE /api/users/5`. Try `/admin` and `/ADMIN/`, and older API versions such as `/api/v1/` when the app uses `/api/v2/`.
6. **Add fields.** Send `"role": "admin"` or `"isAdmin": true` in profile updates and registration. Look at what fields the API returns for clues about what it might accept.

Unguessable identifiers such as random UUIDs make IDOR harder to exploit but do not fix it, because IDs leak through URLs, shared links, logs and other API responses. A missing check is a finding even when the ID is hard to guess, though programs may rate its severity lower.

## 9.3 Lab: IDOR, a hidden admin endpoint and mass assignment

The Chapter 9 lab authenticates users by bearer token and offers three endpoints. The vulnerable version authenticates every request but authorizes none of them.

```python
"""Chapter 9 lab: IDOR, missing function-level checks and mass assignment."""
from flask import Flask, abort, g, jsonify, request

USERS = {
    "token-alice": {"id": 1, "name": "alice", "role": "user"},
    "token-bob": {"id": 2, "name": "bob", "role": "user"},
    "token-admin": {"id": 3, "name": "admin", "role": "admin"},
}
INVOICES = {
    101: {"id": 101, "owner_id": 1, "total": 40.00},
    102: {"id": 102, "owner_id": 2, "total": 980.00},
}
EDITABLE_PROFILE_FIELDS = {"name"}


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    users = {k: dict(v) for k, v in USERS.items()}  # per-app copy

    @app.before_request
    def authenticate():
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        g.user = users.get(token)
        if g.user is None:
            abort(401)

    @app.get("/api/invoices/<int:invoice_id>")
    def get_invoice(invoice_id):
        invoice = INVOICES.get(invoice_id)
        if invoice is None:
            abort(404)
        # FIX: object-level authorization on every request for an object.
        # Return 404, not 403, so outsiders cannot even learn which ids exist.
        if secure and invoice["owner_id"] != g.user["id"] and g.user["role"] != "admin":
            abort(404)
        return jsonify(invoice)

    @app.get("/api/admin/users")
    def list_users():
        # FIX: function-level authorization. The UI hiding the admin link is not a check.
        if secure and g.user["role"] != "admin":
            abort(403)
        return jsonify(sorted(u["name"] for u in users.values()))

    @app.patch("/api/me")
    def update_me():
        changes = request.get_json(force=True) or {}
        if secure:
            # FIX: an allowlist of fields a user may change.
            changes = {k: v for k, v in changes.items() if k in EDITABLE_PROFILE_FIELDS}
        # VULNERABLE when not secure: every field in the request is copied, role included.
        g.user.update(changes)
        return jsonify(g.user)

    return app
```

```python
from labs.access import create_app

ALICE = {"Authorization": "Bearer token-alice"}


def test_idor_reads_another_users_invoice():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/invoices/102", headers=ALICE).get_json()["owner_id"] == 2

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/invoices/101", headers=ALICE).status_code == 200
    assert fixed.get("/api/invoices/102", headers=ALICE).status_code == 404


def test_hidden_admin_endpoint_is_reachable_by_a_normal_user():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/admin/users", headers=ALICE).status_code == 200

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/admin/users", headers=ALICE).status_code == 403
    assert fixed.get("/api/admin/users",
                     headers={"Authorization": "Bearer token-admin"}).status_code == 200


def test_mass_assignment_promotes_to_admin():
    vulnerable = create_app(secure=False).test_client()
    me = vulnerable.patch("/api/me", json={"name": "alice", "role": "admin"}, headers=ALICE).get_json()
    assert me["role"] == "admin"
    assert vulnerable.get("/api/admin/users", headers=ALICE).status_code == 200

    fixed = create_app(secure=True).test_client()
    me = fixed.patch("/api/me", json={"name": "Alice A.", "role": "admin"}, headers=ALICE).get_json()
    assert me == {"id": 1, "name": "Alice A.", "role": "user"}


def test_unauthenticated_requests_are_rejected():
    for secure in (False, True):
        assert create_app(secure).test_client().get("/api/invoices/101").status_code == 401
```

What happens in each test:

1. **IDOR.** Alice fetches invoice 102, which belongs to Bob. The fixed version checks ownership and answers `404`, so Alice cannot even tell whether invoice 102 exists.
2. **Function-level access.** `/api/admin/users` is never linked in a normal user's interface, but the vulnerable version serves it to anyone logged in. The fix checks the role on the server.
3. **Mass assignment.** Alice sends `{"role": "admin"}` with her profile update and the vulnerable version copies it in, after which the admin endpoint opens to her. The fix applies an allowlist of editable fields and silently drops the rest.

To try them in Burp, run `python run_lab.py access` and send requests with the header `Authorization: Bearer token-alice`.

## 9.4 Practice targets

- **Juice Shop:** several challenges are pure access control. The "View Basket" challenge asks you to view another user's shopping basket; look at how the front end tells the API which basket to load. "Admin Section" asks you to reach the administration page, whose route is in the JavaScript. Other challenges ask you to post feedback or a review in another user's name, which comes down to a user ID field the server trusts.
- **DVWA:** recent versions include an Authorisation Bypass module, in which a low-privileged user must reach data meant only for the administrator.
- **Web Security Academy:** the access control topic covers unprotected functionality, parameter-based and URL-based controls, IDOR, multi-step processes and `Referer`-based checks ([access control labs](https://portswigger.net/web-security/access-control)).

## 9.5 The fix: deny by default, check every object

1. **Enforce access control on the server, on every request.** Front-end checks are user experience, not security.
2. **Deny by default.** New endpoints should require an explicit permission to be reachable. A framework-level decorator or middleware that every route must declare makes forgetting visible.
3. **Scope data access to the caller.** The most reliable IDOR fix is in the query itself: `SELECT * FROM invoices WHERE id = ? AND owner_id = ?`. Code that fetches by ID and checks afterwards is easier to get wrong.
4. **Centralise the policy.** Put "who may do what to which object" in one place, so a rule change does not need edits in fifty handlers. Libraries and services such as Casbin, Open Policy Agent or a framework's own permission system help at scale.
5. **Bind explicitly.** Use allowlists or dedicated input models (data transfer objects) for what a request may change, never a blanket copy into the database model.
6. **Test authorization automatically.** For each endpoint, write tests that call it as every role and as a different owner and assert the expected answer, exactly as the lab's tests do. These tests catch regressions that manual review misses.
7. **Log and alert** on access control failures; a burst of `403`s from one account is someone probing.

The OWASP Authorization Cheat Sheet expands on these principles ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)).

## 9.6 Exercises

1. Add an endpoint `DELETE /api/invoices/<id>` to the lab, first vulnerable, then fixed. Write two tests: Alice cannot delete Bob's invoice, and Bob can delete his own.
2. Rewrite the fixed `get_invoice` so the ownership check happens in the data lookup itself, as Section 9.5 point 3 recommends.
3. The fixed version answers `404` for another user's invoice but `403` for the admin endpoint. Explain the reasoning behind each choice.
4. A mobile app's API uses random UUIDs for order IDs and a security team says IDOR is therefore impossible. Name three ways a UUID might leak to an attacker.
5. In Juice Shop, solve "View Basket" and write down the request you changed, as you would for a report.
