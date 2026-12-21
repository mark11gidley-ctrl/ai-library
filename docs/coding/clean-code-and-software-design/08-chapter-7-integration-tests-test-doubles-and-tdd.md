# Chapter 7: Integration tests, test doubles and TDD


Unit tests check pieces; integration tests check that the pieces, and the real systems they talk to, fit together. Test doubles let you choose which real parts to include in a test, and test-driven development uses tests to drive the design itself.

## 7.1 The shape of a test suite

Mike Cohn's **test pyramid** recommends many fast unit tests, fewer service-level integration tests, and a handful of slow end-to-end tests through the user interface ([Cohn, 2009](https://www.mountaingoatsoftware.com/books/succeeding-with-agile-software-development-using-scrum); [Vocke, 2018](https://martinfowler.com/articles/practical-test-pyramid.html)). The reasoning is cost: higher-level tests are slower, flakier and harder to diagnose, but they catch wiring mistakes no unit test can.

Others draw the shape differently. Kent C. Dodds's “testing trophy” puts most effort into integration tests for front-end code, where units alone say little ([Dodds, 2021](https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications)). The useful common rule: push each test as low as it can go while still catching the bug you care about, and keep a few tests at the top that prove the whole system starts and serves a real request.

## 7.2 Test doubles

A **test double** stands in for a real collaborator during a test. Gerard Meszaros's names are standard ([Meszaros, 2007](http://xunitpatterns.com/Test%20Double.html)):

| Double | What it does | Typical use |
| --- | --- | --- |
| Dummy | Fills a parameter; never used | A required argument irrelevant to this test |
| Stub | Returns canned answers | Make a dependency return “card declined” |
| Spy | Records how it was called | Check an email was sent, after the fact |
| Mock | Pre-programmed with expectations it verifies | Strict interaction checks |
| Fake | A working, simplified implementation | In-memory repository, fake clock |

Fakes are underrated. A fake repository backed by a dictionary behaves like the real one for most purposes, makes tests fast, and does not break when you refactor how the code calls it.

Here is a small service with two collaborators, a repository and a mailer.

```python
# file: signup.py
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class User:
    email: str
    name: str


class UserRepository(Protocol):
    def get(self, email: str) -> User | None: ...
    def add(self, user: User) -> None: ...


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class EmailTaken(Exception):
    pass


class SignupService:
    def __init__(self, users: UserRepository, mailer: Mailer):
        self._users = users
        self._mailer = mailer

    def sign_up(self, email: str, name: str) -> User:
        email = email.strip().lower()
        if self._users.get(email) is not None:
            raise EmailTaken(email)
        user = User(email, name)
        self._users.add(user)
        self._mailer.send(email, "Welcome", f"Hi {name}, thanks for joining.")
        return user


class InMemoryUserRepository:
    """A fake: real behaviour, no database."""

    def __init__(self):
        self._by_email: dict[str, User] = {}

    def get(self, email: str) -> User | None:
        return self._by_email.get(email)

    def add(self, user: User) -> None:
        self._by_email[user.email] = user
```

The `Protocol` classes describe what the service needs without tying it to any implementation ([PEP 544](https://peps.python.org/pep-0544/)). The tests use the fake repository and a `unittest.mock` spy for the mailer.

```python
# file: test_signup.py
from unittest.mock import create_autospec

import pytest

from signup import EmailTaken, InMemoryUserRepository, Mailer, SignupService


@pytest.fixture
def mailer():
    return create_autospec(Mailer, instance=True)


@pytest.fixture
def service(mailer):
    return SignupService(InMemoryUserRepository(), mailer)


def test_sign_up_normalises_email_and_sends_welcome(service, mailer):
    user = service.sign_up("  Ada@Example.COM ", "Ada")

    assert user.email == "ada@example.com"
    mailer.send.assert_called_once_with(
        "ada@example.com", "Welcome", "Hi Ada, thanks for joining."
    )


def test_duplicate_email_is_rejected_and_no_mail_sent(service, mailer):
    service.sign_up("ada@example.com", "Ada")
    mailer.reset_mock()

    with pytest.raises(EmailTaken):
        service.sign_up("ADA@example.com", "Ada again")

    mailer.send.assert_not_called()


def test_autospec_catches_calls_that_do_not_match_the_interface(mailer):
    with pytest.raises(TypeError):
        mailer.send("only-one-argument")
```

`create_autospec` builds a mock that has the same method signatures as the real interface, so a test cannot pass by calling a method that does not exist or with the wrong arguments ([unittest.mock, autospeccing](https://docs.python.org/3/library/unittest.mock.html#autospeccing)). A plain `Mock()` accepts any call at all, which lets tests drift away from reality.

Two cautions from long experience. First, **don't mock what you don't own**: wrap a third-party library behind your own small interface and mock that, rather than mocking the library's API directly ([Freeman and Pryce, 2009](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626)). Second, if a test needs five mocks, the code under test probably has too many dependencies. Listen to the test.

## 7.3 Integration tests against real dependencies

The fake proves the service's logic. It does not prove that a real database adapter works. That needs an integration test against the real technology. SQLite ships with Python and runs in memory, which makes it ideal for a fast example ([sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html)).

```python
# file: sqlite_users.py
import sqlite3

from signup import User


class SqliteUserRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, name TEXT NOT NULL)")

    def get(self, email: str) -> User | None:
        row = self._conn.execute("SELECT email, name FROM users WHERE email = ?", (email,)).fetchone()
        return User(*row) if row else None

    def add(self, user: User) -> None:
        with self._conn:
            self._conn.execute("INSERT INTO users (email, name) VALUES (?, ?)", (user.email, user.name))
```

A useful trick is to run the same **contract tests** against every implementation of an interface, so the fake and the real repository are proven to behave alike.

```python
# file: test_user_repository_contract.py
import sqlite3

import pytest

from signup import InMemoryUserRepository, User
from sqlite_users import SqliteUserRepository


@pytest.fixture(params=["memory", "sqlite"])
def repo(request):
    if request.param == "memory":
        yield InMemoryUserRepository()
    else:
        conn = sqlite3.connect(":memory:")
        yield SqliteUserRepository(conn)
        conn.close()


def test_missing_user_is_none(repo):
    assert repo.get("nobody@example.com") is None


def test_added_user_can_be_read_back(repo):
    repo.add(User("ada@example.com", "Ada"))
    assert repo.get("ada@example.com") == User("ada@example.com", "Ada")
```

For databases that cannot run in memory, such as PostgreSQL, the Testcontainers project starts a real database in a throwaway container for the test run ([Testcontainers](https://testcontainers.com/)). Real is slower than fake, so run these tests in continuous integration and before release, not on every keystroke.

Note the parameterised SQL (`?` placeholders). Building SQL by formatting strings invites SQL injection, one of the most common security flaws in web software ([OWASP, SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)).

## 7.4 Test-driven development

**Test-driven development (TDD)**, as described by Kent Beck, repeats a short cycle ([Beck, 2002](https://www.informit.com/store/test-driven-development-by-example-9780321146533)):

1. **Red:** write a small test for the next bit of behaviour, and watch it fail.
2. **Green:** write the simplest code that makes it pass.
3. **Refactor:** clean up the code and the tests while everything stays green.

Watching the test fail first matters: it proves the test can fail, and that it is checking what you think. Here is a compressed TDD session for a function that formats durations for a user interface. Each step added one test, then just enough code.

```python
# file: test_durations.py
import pytest

from durations import human_duration


# Step 1 (red, then green with: return f"{seconds}s")
def test_seconds_under_a_minute():
    assert human_duration(45) == "45s"


# Step 2: minutes appear; drove the divmod
def test_minutes_and_seconds():
    assert human_duration(125) == "2m 5s"


# Step 3: zero parts are dropped, except a lone zero
@pytest.mark.parametrize(("seconds", "text"), [(60, "1m"), (3600, "1h"), (0, "0s")])
def test_zero_parts_are_omitted(seconds, text):
    assert human_duration(seconds) == text


# Step 4: hours
def test_hours_minutes_seconds():
    assert human_duration(3725) == "1h 2m 5s"


# Step 5: the error case
def test_negative_durations_are_rejected():
    with pytest.raises(ValueError):
        human_duration(-1)
```

```python
# file: durations.py
def human_duration(seconds: int) -> str:
    """Format a whole number of seconds as e.g. '1h 2m 5s'."""
    if seconds < 0:
        raise ValueError(f"duration cannot be negative: {seconds}")
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    parts = [f"{value}{unit}" for value, unit in ((hours, "h"), (minutes, "m"), (secs, "s")) if value]
    return " ".join(parts) or "0s"
```

The final code came out of the refactor step after test 4: the first versions had a chain of `if` statements, which the table-driven comprehension replaced once all the tests were green.

What does the evidence say? Studies of TDD give mixed results. A careful 2017 experiment by Fucci and colleagues found that working in short, steady cycles explained the quality and productivity gains better than writing the test first did ([Fucci et al., 2017](https://doi.org/10.1109/TSE.2016.2616877)). A reasonable reading: small steps with fast feedback are what matter. TDD is one disciplined way to get them, and it is especially good for logic with clear inputs and outputs, bug fixes (write the failing test that reproduces the bug first) and code whose design you are unsure of.

## 7.5 End-to-end tests

End-to-end tests drive the real system as a user would: through a browser with Playwright or Selenium, or through the public HTTP API. Keep them few and focused on the paths that would hurt most if broken, such as sign-up, checkout and log-in. Give each test its own data so tests do not interfere, and treat a flaky end-to-end test as a bug in the test or the system, not as noise.

## 7.6 Exercises

1. Add a `SignupService` rule: names must be 1 to 50 characters. Drive it with TDD. How many red-green-refactor cycles did it take?
2. Write a fake `Clock` with `now()` and `advance(seconds)` methods, and use it to test a session that expires after 30 minutes.
3. Replace `create_autospec(Mailer, instance=True)` with a plain `Mock()` and change the service to call `mailer.sned(...)` by mistake. Which version of the test catches the typo?
4. Add a `delete(email)` method to the repository interface. Write the contract test first, then make both implementations pass it.
