# After the cause is found

Two ways a fixed bug comes back, and how to close each.

## Bad data: validate at every layer

One check in one place is bypassed by the next code path, a refactor, or a mock. Check the value at every layer it passes through, so the bug becomes impossible instead of merely fixed.

| Layer | What it does | Example |
|---|---|---|
| Entry point | Rejects invalid input at the boundary | empty, wrong type, a path that does not exist |
| Business logic | Checks the value makes sense for *this* operation | "an export needs a non-empty output directory" |
| Environment guard | Refuses the dangerous operation in the wrong context | under test, refuse to write outside the temp directory |
| Instrumentation | Logs the value, context and stack before the dangerous operation | for the day the other three are bypassed |

1. List every point the value passes through, from where it is created to where it did damage.
2. Add the check that belongs to each layer.
3. Test each layer by going around the one before it: call the inner function directly with the bad value and see it refuse.

## Timing: wait for the condition, not the clock

A `sleep` in a test or a retry path is a guess at how long something takes: it passes on a fast machine and fails under load or in CI. Poll for the state you are actually waiting for, with a timeout that fails loudly.

```python
def wait_for(condition, description, timeout=5.0, interval=0.01):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = condition()          # evaluate fresh on every pass
        if result:
            return result
        time.sleep(interval)
    raise TimeoutError(f"timed out after {timeout}s waiting for {description}")

wait_for(lambda: queue.done_count >= 5, "5 jobs done")
```

- Always a timeout, and an error that names what never happened.
- Read the state inside the loop; a value captured before the loop never changes.
- Poll every ~10 ms, not every 1 ms.

A fixed wait is right only when time itself is under test (a debounce, a tick interval). Then wait for the triggering condition first, wait the known interval second, and write the reason next to the number.
