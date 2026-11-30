# Test behaviour, not implementation

A test claims what users of the code can observe: return values, errors callers branch on, state they can read back, effects on outside systems. Private helpers, call order, and intermediate data are implementation.

Judge each test against two imagined edits:

- **Break the behaviour** (wrong value, skipped or doubled effect). If the test still passes, it proves nothing. Usual causes: a loose assertion, an expected value computed by the code under test, an assertion on data the test built itself.
- **Change only the internals**, keeping every observable result. If the test fails, it is pinned to the implementation.

Keep tests that catch the first and survive the second; rewrite or delete the rest. Drive the code through its public interface with concrete inputs and derive expected values from the spec. Pair "this never happens" with a case where it does. Assert the error type callers branch on, not the message, unless the message is in the spec.
