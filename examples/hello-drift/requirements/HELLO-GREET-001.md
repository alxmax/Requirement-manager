---
id: HELLO-GREET-001
status: confirmed
layer: feature
owner: you
---

# Greet a user by name

## Description
> The one behaviour this demo has, so the one drift it shows is easy to see.

Every bullet below is binding.
- `greet(name)` returns `Hello, <name>!`, with spaces around `name` removed first.
- An empty `name` greets `Hello, there!`.

## Cases
CASE-1 — a name with stray spaces is greeted cleanly
  Given  the name " Ada "
  When   `greet(" Ada ")` runs
  Then   it returns "Hello, Ada!"

CASE-2 — an empty name is greeted with a fallback
  Given  an empty name
  When   `greet("")` runs
  Then   it returns "Hello, there!"
