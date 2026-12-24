# Chapter 15: Business logic flaws and race conditions


Business logic flaws are mistakes in the rules of the application itself: a shop that accepts negative quantities, a coupon that can be applied twice, a gift card that can be spent in parallel. Scanners almost never find them, because nothing about the requests looks malicious. They pay well in bug bounties for the same reason, and finding them takes curiosity about how the business works more than knowledge of payloads.

## 15.1 Common logic flaws

- **Trusting client-side values.** Prices, totals, discounts or shipping costs sent from the browser and accepted by the server.
- **Unexpected numbers.** Negative quantities, zero, fractions where integers are expected, huge values that overflow, and rounding that can be repeated for profit.
- **Skipping steps.** Going straight from "add to basket" to "order confirmed" without the payment step, or calling the final step of an approval workflow directly.
- **Repeating steps.** Applying the same discount code twice, claiming a sign-up bonus on every new account, or replaying a "refund" request.
- **State confusion.** Changing your email after verification, cancelling an order after it ships but keeping the refund, or downgrading a subscription while keeping paid features.
- **Mixed assumptions between components.** One service treats a value as dollars and another as cents, or one validates a field that another later ignores.

To find them, learn the rules first: read the help pages, terms and pricing, and complete each flow normally. Then ask, at every step, "what if I don't do what's expected?" Change one value at a time in Repeater and watch what the application believes afterwards.

## 15.2 Race conditions

A race condition occurs when the outcome depends on the timing of concurrent requests. The most common web form is a **limit overrun**: the application checks a limit (the card has a balance, the coupon is unused, the user has not voted) and then updates it, and several requests arriving together all pass the check before any of them updates the state. This is a time-of-check to time-of-use (TOCTOU) gap.

Network jitter used to make races hard to hit remotely. PortSwigger's 2023 research introduced the **single-packet attack**, which holds back the final frame of 20 to 30 HTTP/2 requests and then sends all those final frames in one TCP packet, so the requests complete almost simultaneously ([PortSwigger research](https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local)). Burp Repeater can send a group of tabs in parallel using this technique, and the Turbo Intruder extension offers finer control.

Race testing creates real side effects, such as duplicate orders or negative balances. Test with your own accounts, use small batches, and say in your report exactly how many requests you sent.

## 15.3 Lab: a negative quantity and a single-use gift card spent many times

```python
"""Chapter 15 lab: business logic flaws and a limit-overrun race condition."""
import threading
import time

from flask import Flask, jsonify, request

PRICES = {"book": 30.00, "course": 200.00}


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    state = {"gift_card_balance": 50.00, "redeemed": 0}
    lock = threading.Lock()

    @app.post("/cart/total")
    def cart_total():
        items = request.get_json(force=True)["items"]
        total = 0.0
        for item in items:
            qty = item["qty"]
            if secure and (not isinstance(qty, int) or not 1 <= qty <= 100):
                # FIX: the server enforces the business rule, not the form's min="1".
                return jsonify(error="quantity must be a whole number from 1 to 100"), 400
            total += PRICES[item["sku"]] * qty
        return jsonify(total=round(total, 2))

    @app.post("/giftcard/redeem")
    def redeem():
        amount = 50.00
        if secure:
            # FIX: check and update in one atomic step. In a database, use one
            # conditional UPDATE ... WHERE balance >= ? or a row lock.
            with lock:
                if state["gift_card_balance"] < amount:
                    return jsonify(error="card already used"), 409
                state["gift_card_balance"] -= amount
                state["redeemed"] += amount
            return jsonify(credited=amount)
        # VULNERABLE: time-of-check to time-of-use gap.
        if state["gift_card_balance"] < amount:
            return jsonify(error="card already used"), 409
        time.sleep(0.05)  # stands in for a slow database round trip
        state["gift_card_balance"] -= amount
        state["redeemed"] += amount
        return jsonify(credited=amount)

    @app.get("/giftcard/state")
    def card_state():
        return jsonify(state)

    return app
```

```python
import threading

from labs.logic import create_app


def test_negative_quantity_lowers_the_total():
    cart = {"items": [{"sku": "course", "qty": 1}, {"sku": "book", "qty": -6}]}
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.post("/cart/total", json=cart).get_json()["total"] == 20.0

    fixed = create_app(secure=True).test_client()
    assert fixed.post("/cart/total", json=cart).status_code == 400


def fire_in_parallel(app, n=10):
    """Send n requests at (nearly) the same moment, like Burp Repeater's parallel send."""
    barrier = threading.Barrier(n)
    codes = []

    def worker():
        client = app.test_client()
        barrier.wait()
        codes.append(client.post("/giftcard/redeem").status_code)

    threads = [threading.Thread(target=worker) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return codes


def test_race_redeems_a_single_use_card_many_times():
    app = create_app(secure=False)
    codes = fire_in_parallel(app)
    state = app.test_client().get("/giftcard/state").get_json()
    assert codes.count(200) > 1
    assert state["redeemed"] > 50 and state["gift_card_balance"] < 0

    app = create_app(secure=True)
    codes = fire_in_parallel(app)
    state = app.test_client().get("/giftcard/state").get_json()
    assert codes.count(200) == 1
    assert state == {"gift_card_balance": 0.0, "redeemed": 50.0}
```

1. **Negative quantity.** A course costs 200 and the attacker adds six books at quantity `-6`, so the total drops to 20. The web form's `min="1"` attribute only constrains honest browsers. The fixed version enforces the quantity rule on the server.
2. **Limit overrun.** The vulnerable redeem handler checks the gift card's balance, waits briefly to simulate a database round trip, then deducts. `fire_in_parallel` releases ten threads at once through a barrier, much as Burp Repeater's parallel group send does, and several redemptions succeed on a card worth one. The fixed version makes the check and the update one atomic step behind a lock, so exactly one request succeeds.

The `time.sleep` in the lab widens the race window to make the test reliable. Real windows are often only milliseconds wide, which is why the single-packet technique matters.

## 15.4 Practice targets

- **Juice Shop:** challenges include placing an order that makes you rich (think about quantities), using an expired coupon, and liking a review more than once, which is a race.
- **Web Security Academy:** the business logic vulnerabilities topic (excessive trust in client-side controls, flawed handling of unconventional input, inconsistent security controls, workflow validation) and the race conditions topic, starting with the Apprentice lab "Limit overrun race conditions" ([logic flaw labs](https://portswigger.net/web-security/logic-flaws), [race condition labs](https://portswigger.net/web-security/race-conditions)).

## 15.5 The fixes

**For logic flaws:**

1. Compute prices, totals and discounts on the server from trusted data; never accept them from the client.
2. Validate every input against the business rule, including type, range and sign.
3. Model workflows as explicit states and check the current state on every step.
4. Write abuse cases alongside user stories, and test them: "a user applies the same coupon twice" deserves a test as much as "a user applies a coupon".

**For race conditions:**

1. **Make check-and-update atomic.** In SQL, a single conditional statement such as `UPDATE cards SET balance = balance - 50 WHERE id = ? AND balance >= 50` succeeds for at most one request; check the number of rows it changed.
2. **Use database constraints.** A unique index on `(user_id, coupon_id)` lets the database refuse the second redemption even if application code races.
3. **Lock deliberately.** `SELECT ... FOR UPDATE` inside a transaction, or a distributed lock for state spread across services.
4. **Use idempotency keys** for operations that clients may retry, such as payments, so a repeated request returns the first result instead of acting twice.

## 15.6 Exercises

1. Remove the `time.sleep` from the vulnerable lab and run the race test twenty times. How often does it still succeed, and what does that tell you about real-world race windows?
2. Rewrite the fixed redeem handler to use an SQLite table and a single conditional `UPDATE`, without a Python lock. Test it with `fire_in_parallel`.
3. Find two more ways to abuse the `/cart/total` endpoint in the vulnerable lab besides a negative quantity. Does the fixed version stop them?
4. A referral program gives both users 10 credits when a new user signs up with a referral code. List three ways it could be abused, and a control for each.
5. Explain to a product manager, in plain words, why a race condition is a real bug and not "just a timing issue".
