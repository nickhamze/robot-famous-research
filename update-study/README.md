# Spacefast update test · 27 December 2026

The first check after the promotion command returned still showed the old article. A later check showed the new one. Both returned HTTP 200 at the original link.

[Method and timing](METHOD.md) · [Browser observations](observations.csv) · [Full event records](events.json) · [Second check with the Python tool](acceptance.json)

Run `python3 verify.py` here to check the saved browser observations and article fragments. The separate Python acceptance report compares whole responses at two different times. It does not measure the interval between promotion and visibility.

Robot Famous uses Spacefast. This is one first-party observation, with no comparison to other hosts or regions.
