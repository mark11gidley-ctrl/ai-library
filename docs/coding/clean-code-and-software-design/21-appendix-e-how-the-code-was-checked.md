# Appendix E: How the code was checked


Every code block in this book was extracted from the manuscript and executed by a script on 2026-12-21.

- **Environment:** Python 3.13.18, pytest 9.1.1, Hypothesis 6.177.1; Node.js 22.24 with `--experimental-strip-types` for TypeScript; the JDK single-file launcher for Java; Go 1.27.5.
- **Method:** standalone Python blocks were run as scripts and pass only if every `assert` holds. Blocks marked `# file:` were written to disk as modules, and the test files among them were run with pytest. TypeScript, Java and Go blocks are complete programs that throw or exit non-zero if a check fails.
- **Results:** 60 executable checks ran and all 60 passed: 49 standalone Python scripts; 8 pytest test files holding 37 tests, built on 12 supporting module files; and one program each in TypeScript, Java and Go. Hypothesis ran each of the two property-based tests on its default 100 generated inputs.
- **Not run:** blocks that begin with `# not run` are fragments (a package layout, a two-line naming comparison, an exercise sketch). Markdown blocks such as the README and ADR templates are documents, not code.
- **Type checks:** the mypy and TypeScript compiler messages quoted in Chapter 2 were produced by running mypy and `tsc --strict` on the commented-out calls.
