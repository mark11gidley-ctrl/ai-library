# Chapter 14: Capstone: An Ecosystem Health Study


Every chapter so far answered one question. This one answers all of them together, the way a platform team or a research group would: one script from snapshot to report, every number in the report produced by code, and a write-up that says what the numbers mean and how far to trust them.

## 14.1 The pipeline

`tinklab/study.py` runs the whole study:

1. **Collect** with Chapter 2's polite client and record the snapshot hash.
2. **Structure:** reach and author reach from Chapter 3.
3. **Maintenance:** Kaplan-Meier from Chapter 4, and the share of mods the 2.0 update broke.
4. **Static analysis:** conflicts from Chapter 6, checked dynamically on a random sample of 3,000 pairs, and capability audits from Chapter 7.
5. **Testing plan:** a pairwise covering suite for the 60 most-installed mods from Chapter 10.
6. **Risk:** Chapter 11's model, trained on what 2.0 did, scoring the mods still maintained, to produce a watch list for the next breaking update.

```python
"""Capstone: an ecosystem health study of Tinkerton 3, run end to end from a
snapshot, with every number in the report produced by this code."""
import itertools
import os
import random
import tempfile
from tinklab import (ecosystem, collect, graph, survival as sv, scan, conflicts,
                     capabilities, combi, ml, features)


def run(seed=3, conflict_sample=3000):
    out = {}
    mods = ecosystem.generate(seed)
    # 1. Data: crawl politely, snapshot, and record the hash.
    server = collect.FakeRepository(mods)
    records = collect.PoliteClient(server, "tinklab/0.4 (ecosystem study)").crawl()
    path = os.path.join(tempfile.mkdtemp(), "snapshot.jsonl")
    out["snapshot"] = collect.snapshot(records, path)[:16]
    out["mods"], out["authors"] = len(mods), len({m["author"] for m in mods})

    # 2. Structure: who everything rests on.
    far = graph.reach(mods)
    out["critical"] = sorted(far.items(), key=lambda kv: -kv[1])[:3]
    risk = graph.author_risk(mods)
    out["top_author"] = max(risk.items(), key=lambda kv: kv[1][1])

    # 3. Maintenance: how long mods stay alive.
    life = [(m["last_update"] - m["created"], m["abandoned"]) for m in mods]
    curve = sv.kaplan_meier(*zip(*life))
    out["median_life"] = sv.median_survival(curve)
    out["one_year"] = sv.survival_at(curve, 365)
    before = [m for m in mods if m["created"] < ecosystem.BREAKING_UPDATE]
    out["broke"] = (sum(m["broke_on_2_0"] for m in before), len(before))

    # 4. Static analysis: conflicts (sampled pairs, checked dynamically) and capabilities.
    content = [m for m in mods if m["category"] != "library"]
    rng = random.Random(seed)
    pairs = rng.sample(list(itertools.combinations(content, 2)), conflict_sample)
    codes = {m["id"]: compile(m["script"], m["id"], "exec") for m in content}
    scans = {m["id"]: scan.scan(m["script"]) for m in content}
    rows = [(a["id"], b["id"], conflicts.dynamic_conflict(a, b, codes), None,
             bool(conflicts.static_conflicts(scans[a["id"]], scans[b["id"]])))
            for a, b in pairs]
    out["conflicts"] = conflicts.scores(rows, 4)
    out["conflict_rate"] = sum(r[2] for r in rows) / len(rows)
    audits = [capabilities.audit(m) for m in mods]
    out["undeclared"] = sum(1 for a in audits if a["undeclared"])
    out["review"] = sum(1 for a in audits if a["verdict"] == "manual review")

    # 5. Testing plan for the 60 most-installed mods.
    popular = [m["id"] for m in sorted(content, key=lambda m: -m["installs"])[:60]]
    out["suite"] = len(combi.pairwise_suite(popular, 15))

    # 6. Risk model for the next breaking update, trained on what 2.0 did.
    feats = features.breakage_features
    old = [m for m in before if m["created"] < 250]
    new = [m for m in before if m["created"] >= 250]
    model = ml.LogisticRegression().fit([feats(m) for m in old],
                                        [int(m["broke_on_2_0"]) for m in old])
    p = [model.predict_proba(feats(m)) for m in new]
    y = [int(m["broke_on_2_0"]) for m in new]
    out["auc"] = ml.auc(p, y), ml.bootstrap_auc(p, y)
    alive = [m for m in mods if not m["abandoned"]]
    out["watchlist"] = sorted(alive, key=lambda m: -model.predict_proba(feats(m)))[:5]
    return out


def report(r):
    tp, fp, fn, prec, rec = r["conflicts"]
    lines = [
        "# Tinkerton 3 ecosystem health, day 720",
        f"Data: snapshot {r['snapshot']}..., {r['mods']} mods by {r['authors']} authors.",
        "",
        "## Findings",
        f"1. Concentration: {r['critical'][0][0]} is needed, directly or not, by"
        f" {r['critical'][0][1]} mods ({r['critical'][0][1] / r['mods']:.0%});"
        f" {r['critical'][1][0]} by {r['critical'][1][1]}. One account, {r['top_author'][0]},"
        f" could affect {r['top_author'][1][1]} mods.",
        f"2. Maintenance: half of all mods stop being updated within {r['median_life']} days;"
        f" {r['one_year']:.0%} are still maintained after a year.",
        f"3. Breaking updates: 2.0 broke {r['broke'][0]} of {r['broke'][1]} mods"
        f" ({r['broke'][0] / r['broke'][1]:.0%}).",
        f"4. Conflicts: {r['conflict_rate']:.1%} of sampled pairs conflict at run time; the"
        f" static checker finds {rec:.0%} of them with {prec:.0%} precision.",
        f"5. Permissions: {r['undeclared']} mods use capabilities they do not declare;"
        f" {r['review']} run code that static analysis cannot see.",
        f"6. Testing: {r['suite']} launches cover every pair of the 60 most-installed mods.",
        f"7. Risk model: AUC {r['auc'][0]:.2f} (95% interval {r['auc'][1][0]:.2f}-{r['auc'][1][1]:.2f})"
        " on mods it never saw.",
        "",
        "## Watch list for the next breaking update",
    ]
    lines += [f"- {m['id']} {m['name']} ({m['installs']} installs)" for m in r["watchlist"]]
    return "\n".join(lines)
```

The whole study is one call:

```python
import time
from tinklab import study

t0 = time.perf_counter()
results = study.run()
print(study.report(results))
print(f"\n(study ran in {time.perf_counter() - t0:.1f} s)")
```

It prints:

```
Output
# Tinkerton 3 ecosystem health, day 720
Data: snapshot 9ae1d3525420540d..., 300 mods by 54 authors.

## Findings
1. Concentration: m000 is needed, directly or not, by 113 mods (38%); m005 by 68. One account, author11, could affect 117 mods.
2. Maintenance: half of all mods stop being updated within 201 days; 30% are still maintained after a year.
3. Breaking updates: 2.0 broke 51 of 211 mods (24%).
4. Conflicts: 13.6% of sampled pairs conflict at run time; the static checker finds 94% of them with 79% precision.
5. Permissions: 42 mods use capabilities they do not declare; 10 run code that static analysis cannot see.
6. Testing: 28 launches cover every pair of the 60 most-installed mods.
7. Risk model: AUC 0.89 (95% interval 0.78-0.97) on mods it never saw.

## Watch list for the next breaking update
- m000 Ultimate Config (67977 installs)
- m002 Smart Shared (36213 installs)
- m062 Lively Sky (2724 installs)
- m188 Tiny Tooltip (218 installs)
- m147 Simple Font (472 installs)

(study ran in 1.4 s)
```

Every number in the report matches the chapter that computed it, because it is computed by the same code. The study runs in about a second, so it can run every night and the report can be a page the platform team reads every morning.

## 14.2 From report to paper

A report tells the team what is true today. A paper tells other people what you found, how, and how far it can be trusted. The ACM SIGSOFT Empirical Standards are a good checklist for what reviewers expect. A paper on this study would have these sections:

1. **Introduction:** the questions from Chapter 1's plan, and why the answers matter to platforms and modders.
2. **Data:** the source, the collection method, the dates, the snapshot hash, and what was excluded and why. Here: 300 mods, snapshot `9ae1d352...`, collected through the repository API at 60 requests a minute.
3. **Methods:** one paragraph per analysis, naming the method (reach and PageRank; Kaplan-Meier with Greenwood intervals and the log-rank test; AST scanning; precision and recall against a dynamic check; greedy pairwise covering; logistic regression with a time split and bootstrap intervals) and citing where it comes from.
4. **Results:** the seven findings, each with its uncertainty. Not "the model works" but "AUC 0.89, 95% interval 0.78 to 0.97, on 63 mods made after the training period".
5. **Threats to validity:** see 14.3.
6. **Implications:** what a platform should do. Here: protect the two libraries a third of the ecosystem rests on, warn authors whose mods are on the watch list before the next breaking update, enforce manifests at run time, and test the popular mods with a 28-launch covering suite rather than by hand.
7. **Replication package:** the code, the snapshot or how to get it, and the exact command that reproduces every number.

## 14.3 Threats to validity

Write this section as if a sceptical reviewer were reading it, because one will be.

- **Construct:** "last update" stands in for "maintained" and "breaks on 2.0" for whatever the test harness detects. A mod that loads but behaves wrongly counts as unbroken.
- **Internal:** the conflict check uses default settings only, so it undercounts conflicts that need a setting (Chapter 6). The hooks comparison in Chapter 4 shows how a single test can produce a chance result; the report makes no claim from it.
- **External:** one game, one site, one two-year window, and in this book's case a generated ecosystem. Nothing here proves anything about real games; the methods are the contribution.
- **Reliability:** every number comes from a script and a hashed snapshot, so anyone can rerun it. The fuzzing and property tests depend on random seeds, so the seeds are recorded.

## 14.4 Ethics of publishing the study

The report names `author11` because Tinkerton 3's authors are invented. A real paper would not. It would say "one account could affect 39% of mods", tell the site privately which account, and help that author secure it. The watch list would go to the mods' authors as a private early warning, not onto a public page. Capability findings that look like hidden behaviour would go through responsible disclosure, as Chapter 1 described. The aim of studying an ecosystem is to make it healthier for the people in it.

## 14.5 Where to go from here

The methods in this book scale to real ecosystems with little change: the collector needs a real API client, the scanner a parser for the game's script language, and the dynamic checks a harness that launches the real game. Three directions are open research problems worth a project of their own:

1. **Semantic conflicts:** two mods that never write the same path but still break each other's intent, such as one doubling prices and another tuning an economy around the old prices.
2. **Learned conflict prediction:** combining Chapter 6's rules with Chapter 11's models, trained on conflict reports from players.
3. **Assistant-written mods at scale:** measuring how often verified assistant output still contains bugs a person must catch, and which verifier checks catch the most.

## Exercises

1. Add an eighth finding to the report: how many mods use each capability, and what share of installs they account for.
2. Run the study on seeds 1 to 5 and put each finding in a table, one row per seed. Which findings are stable across ecosystems, and which change a lot?
3. Write the threats-to-validity paragraph for Chapter 11's breakage model alone, in at most 150 words.

# Appendices
