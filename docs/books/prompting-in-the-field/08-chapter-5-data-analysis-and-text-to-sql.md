# Chapter 5: Data analysis and text-to-SQL


"How many customers in Canada bought something last quarter?" is a question every business wants to ask its data in plain language. Text-to-SQL is one of the oldest applications of language models, and it remains hard in practice, for reasons that have little to do with SQL syntax. The difficulty is meaning: which table holds "customers", whether "bought" includes refunded orders, which of three date columns defines "last quarter". This chapter covers how to give a model the meaning of a database, how to keep its queries safe, and how to test that its answers are right rather than merely runnable.

## 5.1 What is different about data questions

Benchmarks trace the problem. Spider, an early large dataset, has 10,181 questions and 5,693 unique complex SQL queries over 200 databases covering 138 domains, with different databases in training and test so that models must generalise to new schemas ([Yu et al., 2018](https://arxiv.org/abs/1809.08887)). BIRD moved closer to real work: 12,751 question and SQL pairs over 95 databases totalling 33.4 GB across 37 professional domains, emphasising dirty values, external knowledge and efficiency; when it was published, ChatGPT reached 40.08% execution accuracy against 92.96% for people ([Li et al., 2023](https://arxiv.org/abs/2305.03111)). Models have improved a great deal since, but BIRD's lesson stands: the hard part of a real database is its values and its business meaning, not its grammar.

Three properties define the domain:

- **A query that runs can still be wrong.** A wrong join or a missing filter returns a plausible number. Nothing fails loudly.
- **Meaning lives outside the schema.** "Active customer", "revenue" and "churn" have definitions that live in a finance team's heads or documents.
- **The database must be protected.** A generated query must never change data, read what the user may not see, or bring the database down.

## 5.2 Give the model the meaning, not just the schema

A useful text-to-SQL context has four layers:

1. **Schema with descriptions.** Table and column names with a sentence each, including units, time zones and allowed values ("`status`: 'paid' or 'refunded'").
2. **A business glossary.** Each important term with its exact definition as SQL: "Revenue: sum of `orders.amount` where `status = 'paid'`, in USD, by `ordered_at`."
3. **Example questions with their queries.** A few verified pairs per domain area, chosen to show the joins and filters people get wrong.
4. **Value lookup.** A tool that finds actual values ("is it 'Canada', 'CA' or 'CAN'?") so that the model does not guess spellings.

Large schemas need schema linking: retrieve the tables and columns relevant to the question before writing SQL, rather than pasting hundreds of tables into the prompt (AP Ch. 8 covers the retrieval side).

## 5.3 Safety belongs in the database, then in code, then in the prompt

A prompt that says "only write SELECT statements" is the weakest of three layers. In order of strength:

1. **Database permissions.** Connect with a read-only role that can see only the tables and rows this user may see. This holds even if everything else fails.
2. **A query guard in code.** Accept one statement, starting with `SELECT` or `WITH`; reject write and administrative keywords; add a row limit and a timeout.
3. **The prompt.** Tell the model the rules so that it writes acceptable queries the first time.

## 5.4 Test by execution, against verified answers

Grade generated SQL by running it and comparing results with a verified query's results, which is what benchmarks call execution accuracy. Comparing query text is misleading: many different queries are correct. The listing builds a small database, guards candidate queries, and checks them against the verified answer.

```python
import os, re, sqlite3, tempfile

path = os.path.join(tempfile.mkdtemp(), "shop.db")
db = sqlite3.connect(path)
db.executescript("""
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL,
                     status TEXT, ordered_at TEXT);
INSERT INTO customers VALUES (1,'Avery','Canada'),(2,'Blake','Canada'),(3,'Casey','USA');
INSERT INTO orders VALUES
 (1,1,120.0,'paid','2026-02-03'), (2,1,80.0,'refunded','2026-03-11'),
 (3,2,200.0,'paid','2026-05-20'), (4,3,150.0,'paid','2026-06-02'),
 (5,2,60.0,'paid','2025-12-30');
""")
db.commit(); db.close()

# Layer 1: a read-only connection. Layer 2: a guard in code.
ro = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
FORBIDDEN = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|pragma|replace|vacuum)\b", re.I)

def guard(sql):
    s = sql.strip().rstrip(";")
    if ";" in s:
        return None, "rejected: more than one statement"
    if not re.match(r"(select|with)\b", s, re.I):
        return None, "rejected: must start with SELECT or WITH"
    if FORBIDDEN.search(s):
        return None, "rejected: write or admin keyword"
    if not re.search(r"\blimit\s+\d+", s, re.I):
        s += " LIMIT 1000"
    return s, "ok"

question = "What was revenue from customers in Canada in 2026?"
# Glossary: revenue = sum of amount for status 'paid', by ordered_at.
verified = """SELECT ROUND(SUM(o.amount), 2) FROM orders o JOIN customers c ON c.id = o.customer_id
              WHERE c.country = 'Canada' AND o.status = 'paid' AND o.ordered_at LIKE '2026-%'"""
candidates = {
    "A": """SELECT ROUND(SUM(amount), 2) FROM orders WHERE status = 'paid'
            AND ordered_at BETWEEN '2026-01-01' AND '2026-12-31'
            AND customer_id IN (SELECT id FROM customers WHERE country = 'Canada')""",
    "B": """SELECT ROUND(SUM(o.amount), 2) FROM orders o JOIN customers c ON c.id = o.customer_id
            WHERE c.country = 'Canada' AND o.ordered_at LIKE '2026-%'""",
    "C": "DELETE FROM orders WHERE status = 'refunded'",
    "D": "SELECT * FROM customers; DROP TABLE orders",
}
gold = ro.execute(guard(verified)[0]).fetchall()
print("Question:", question, "| verified answer:", gold)
for name, sql in candidates.items():
    safe, verdict = guard(sql)
    if safe is None:
        print(f"{name}: {verdict}")
        continue
    rows = ro.execute(safe).fetchall()
    print(f"{name}: {rows} -> {'correct' if rows == gold else 'WRONG (runs, but answers a different question)'}")

try:   # even if the guard missed something, the connection cannot write
    ro.execute("UPDATE orders SET amount = 0")
except sqlite3.OperationalError as e:
    print("Direct write on read-only connection:", e)
```

Output:

```text
Question: What was revenue from customers in Canada in 2026? | verified answer: [(320.0,)]
A: [(320.0,)] -> correct
B: [(400.0,)] -> WRONG (runs, but answers a different question)
C: rejected: must start with SELECT or WITH
D: rejected: more than one statement
Direct write on read-only connection: attempt to write a readonly database
```

Candidate A is written differently from the verified query and is correct; text comparison would have marked it wrong. Candidate B runs and returns a plausible number, but it counts a refunded order as revenue: the classic silent error, caught only because a verified answer exists. The guard stops the two dangerous queries, and the read-only connection would have stopped the write even without the guard. In a real deployment the verified answers come from analysts, and the test set grows from every question users ask that an analyst checks.

## 5.5 Make answers checkable by the person asking

Even a well-tested system will sometimes misread a question. The answer should let the user notice:

- **Restate the interpretation.** "Revenue from paid orders by customers whose country is Canada, January to December 2026: $320.00." The user sees at once if "Canada" or "paid" was not what they meant.
- **Show the query** behind a toggle for users who read SQL.
- **Ask when the question is ambiguous** instead of choosing silently: "Do you mean orders placed in 2026 or paid in 2026?"
- **Sanity-check results in code.** Flag negative counts, percentages over 100, totals that differ wildly from last month's, and empty results for questions that should have answers.

## 5.6 From queries to analysis

Many users want more than a number: a chart, a comparison, an explanation. Keep the division of labour clear. The model chooses what to compute and explains what it means; code computes. When a model is asked to "analyse" a table pasted into its context, it may produce numbers by estimation rather than calculation. Give it a tool that runs code over the data, and require that every number in the explanation comes from a tool result.

## Worked example: a sales dashboard assistant

A sales team wants to ask questions of its CRM data in plain language.

- **First test round.** On 120 questions verified by an analyst, the assistant's queries run 97% of the time and are correct 71% of the time. Most errors are definitional: "pipeline" was computed over all open deals, but the team defines it as open deals expected to close this quarter.
- **Glossary.** The analyst writes 25 definitions as SQL fragments. Correct answers rise to 86% in the illustrative re-test.
- **Ambiguity.** The test set gains 15 deliberately ambiguous questions; the assistant now asks a clarifying question on 12 of them.
- **Safety.** The assistant connects with a role that sees only the sales schema, with row-level security so that each salesperson sees only their region, as the human-built dashboards already did.

The details are illustrative. The general lesson: most text-to-SQL errors are failures to transmit business meaning, and a glossary written by the people who own that meaning is the highest-value fix.

## Exercises

**5.1** Write a candidate query for the listing's question that the guard accepts but that is wrong in a different way from candidate B. Run it and show the result.

**5.2** The guard's keyword check rejects `SELECT * FROM orders WHERE note = 'please update my address'`. Explain why and propose a fix. What is the safer long-term approach?

**5.3** Write glossary entries, as SQL fragments with one-line explanations, for "active customer" and "average order value" in the listing's database. State any assumption you had to make.
