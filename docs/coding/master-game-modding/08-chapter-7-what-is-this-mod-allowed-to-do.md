# Chapter 7: What Is This Mod Allowed to Do?


A mod that changes sword damage needs no network access. A mod that checks for updates needs the network but not the ability to start other programs. **Least privilege** means each mod gets only the capabilities it needs, and a manifest that declares them is how a platform enforces that. This chapter infers capabilities from code, compares them with what manifests declare, and shows where inference cannot be trusted.

## 7.1 Capabilities

Tinkerton 3 manifests declare four capabilities:

| Capability | Means | Example in code |
| --- | --- | --- |
| `files` | Read files in the mod's folder | `api.read_file(...)`, `open(...)` |
| `network` | Make network requests | `api.http_get(...)`, `import socket` |
| `process` | Start other programs | `import subprocess`, `os.system(...)` |
| `dynamic_code` | Run code built or loaded at run time | `exec(...)`, `eval(...)`, `getattr` with a computed name |

The first three are enforced by the platform at run time, as the third book's Chapter 7 did with budgets. The fourth is different: a mod that runs code it loads at run time can do anything its interpreter allows, and no review of its shipped files tells you what that is.

## 7.2 Declared against inferred

Compare the scanner's capabilities with the manifest's. Every difference means something:

- **Used but not declared:** the manifest is wrong. At best the author forgot; at worst the mod hides what it does. The platform should block the mod until the manifest is fixed, because otherwise run-time enforcement breaks the mod for players.
- **Declared but not used:** the mod asks for more than it needs. Suggest removing it; unused permissions only widen what a compromised update could do.
- **Dynamic code:** the inference itself cannot be trusted, so the mod goes to a person.

## 7.3 The audit

```python
"""Least privilege for mods: infer what a mod needs from its code, compare it
with what its manifest declares, and say what to do about each difference."""
from tinklab.scan import scan

RISK = {"files": 1, "network": 2, "process": 3, "dynamic_code": 3}


def audit(mod):
    s = scan(mod["script"])
    inferred, declared = s.caps, set(mod["declared"])
    under = inferred - declared          # uses it but did not say so
    over = declared - inferred           # asks for it but never uses it
    verdict = "ok"
    if "dynamic_code" in inferred:
        verdict = "manual review"        # static analysis cannot see what runs
    elif under:
        verdict = "block until manifest fixed"
    elif over:
        verdict = "suggest removing"
    score = sum(RISK[c] for c in inferred)
    return {"id": mod["id"], "inferred": sorted(inferred), "declared": sorted(declared),
            "undeclared": sorted(under), "unused": sorted(over),
            "verdict": verdict, "risk": score, "findings": s.findings}
```

Run it on all 300 mods, and on three scripts written to dodge it:

```python
from collections import Counter
from tinklab import ecosystem, capabilities, scan

mods = ecosystem.generate()
reports = [capabilities.audit(m) for m in mods]
print("verdicts:", dict(Counter(r["verdict"] for r in reports)))

# How good is the inference? The generator knows what each mod really uses.
truth = {m["id"]: set(m["uses"]) for m in mods}
miss = sum(1 for r in reports if set(r["inferred"]) != truth[r["id"]])
print("mods where inferred capabilities differ from the truth:", miss)

print("\nhighest risk:")
for r in sorted(reports, key=lambda r: -r["risk"])[:4]:
    print(f"  {r['id']} risk {r['risk']}: uses {r['inferred']}, declares {r['declared']}"
          f" -> {r['verdict']}")
    for line, msg in r["findings"]:
        print(f"      line {line}: {msg}")

# Static analysis can be fooled. These three scripts all run code at run time.
tricky = {
    "plain": "exec(open('x.py').read())",
    "renamed": "run = exec\nrun('print(1)')",
    "assembled": "f = getattr(__builtins__, 'ex' + 'ec')\nf('print(1)')",
}
print()
for name, src in tricky.items():
    print(f"{name:10} -> {sorted(scan.scan(src).caps)}")
```

It prints:

```
Output
verdicts: {'ok': 244, 'block until manifest fixed': 33, 'manual review': 10, 'suggest removing': 13}
mods where inferred capabilities differ from the truth: 9

highest risk:
  m030 risk 6: uses ['files', 'network', 'process'], declares ['files', 'process'] -> block until manifest fixed
      line 10: imports subprocess
  m090 risk 6: uses ['dynamic_code', 'files', 'network'], declares ['dynamic_code'] -> manual review
      line 9: calls exec()
  m145 risk 6: uses ['dynamic_code', 'files', 'network'], declares ['dynamic_code', 'network'] -> manual review
      line 10: calls exec()
  m210 risk 6: uses ['dynamic_code', 'files', 'network'], declares ['dynamic_code', 'network'] -> manual review
      line 22: calls exec()

plain      -> ['dynamic_code', 'files']
renamed    -> []
assembled  -> ['dynamic_code']
```

Of 300 mods, 33 must fix their manifests before they can be enabled, 13 ask for capabilities they never use, and 10 run code that static analysis cannot see. `m030` is the case a platform most wants to catch: it uses the network but declares only files and processes.

## 7.4 When your ground truth is wrong

The audit's inference differs from the generator's record of what each mod uses for 9 mods. Look at one and the reason is clear: each of the nine runs `exec(api.read_file('scripts/extra.py'))`. The generator recorded only `dynamic_code`, but the code plainly reads a file as well. Here the analysis is right and the labels are wrong.

Treat this as a rule for every study: when your method disagrees with your labels, read the cases before deciding which is wrong. Real labels, such as "this mod was reported as malware" or "this mod broke on 2.0", are made by people and tools with their own blind spots.

## 7.5 Fooling the scanner

The last three lines of output show the scanner's limits. All three snippets run code at run time:

- `exec(open('x.py').read())` is caught: a direct call to `exec`, plus `open`.
- `run = exec`, then `run(...)`, is **missed entirely**. The scanner looks for calls named `exec` and never sees one.
- `getattr(__builtins__, 'ex' + 'ec')` is caught only because of a rule that flags `getattr` with a computed name. Rename `getattr` the same way and it is missed too.

A static scanner is a filter for honest mistakes and lazy attacks, not a defence against a determined one. Three things close the gap:

1. **Make the safe thing easy.** If the API offers `api.read_file` and `api.http_get`, honest authors have no reason to import `socket` or call `exec`, so any mod that does stands out.
2. **Enforce at run time.** The platform, not the scanner, should refuse a network request from a mod that did not declare `network`. Static analysis predicts; run-time enforcement guarantees.
3. **Run untrusted code where it cannot hurt.** Lua environments without dangerous libraries, WebAssembly with fuel and memory limits (third book, Chapter 7), or a separate process with operating-system sandboxing.

## Exercises

1. Make the scanner catch `run = exec`: track names assigned from dangerous built-ins (`exec`, `eval`, `compile`, `__import__`, `open`) and treat calls through them as calls to the original. Show it now flags the "renamed" snippet.
2. Write a one-paragraph message the platform could send to an author whose mod is blocked for an undeclared capability. It should say what was found, on which line, what to change, and that the mod is not accused of anything.
3. A mod declares `network` and calls `api.http_get(url)` where `url` comes from its config file. Explain why least privilege by capability is not enough here, and propose a narrower capability.

# Part III: Testing at Scale
