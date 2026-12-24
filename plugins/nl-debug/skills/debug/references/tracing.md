# Tracing a bad value back to its source

Use when the error shows deep in execution: a long stack, an invalid value whose origin is unclear, or a side effect (a file, a row, a process) that lands in the wrong place.

**Never fix only where the error shows.** Walk the chain upward until you reach the place the bad value was *created*, and fix there.

## The walk

1. **Symptom** — what failed, and with which value.
2. **Immediate cause** — the line that used the bad value.
3. **Caller** — who passed it, and what did they pass?
4. Repeat 3 until you reach code that creates the value instead of passing it on.
5. That is the source. Fix there, then add the checks from [hardening.md](hardening.md) on the way back down.

```
Symptom:   report.csv written into the repo root
Cause:     open(os.path.join(out_dir, "report.csv"), "w")   # out_dir == ""
Caller:    Exporter.run(out_dir=settings.out_dir)
Caller:    settings = load_settings(env)                    # out_dir = env.get("OUT_DIR", "")
Source:    the default "" — a missing OUT_DIR should be an error, not the current directory
```

A check in `Exporter.run` would hide this; the next caller of `load_settings` gets the same empty string.

## When reading is not enough

Instrument just **before** the dangerous operation, not after it fails. Log the value, the working directory, the environment that matters and a stack trace (`traceback.format_stack()`, `new Error().stack`, `debug.Stack()`). In tests write to stderr: loggers are often silenced there. Tag the line `[DEBUG-xxxx]`, run, grep for the tag, and read which caller, test or parameter keeps turning up.

## Which test leaves this behind?

Something stray appears during the test run and you do not know which test makes it: run the test files one at a time and stop at the first one that creates it.

```bash
ARTEFACT=.git                                   # the thing that should not appear
for f in $(find tests -name 'test_*.py' | sort); do
  [ -e "$ARTEFACT" ] && { echo "already there before $f"; break; }
  python3 -m pytest -q "$f" >/dev/null 2>&1     # your runner here
  [ -e "$ARTEFACT" ] && { echo "polluter: $f"; break; }
done
```

## Dead end

The chain leaves code you own (a third-party library, another service) before you reach the source: fix at the earliest point you do own, and say in the report that the trace stopped at that boundary.
