# SPEC: <feature name>

> Written <date> from an interview session. Owner: <you>. Status: draft | agreed

## Problem

<One or two sentences: who has what problem today.>

## Goal

<One sentence: what's true when this ships.>

## Scope

**In scope**
- ...

**Out of scope** (explicitly not doing now)
- ...

## Behaviour

<Numbered rules, each one testable.>

1. ...
2. ...

## Edge cases

| Case | Expected behaviour |
| --- | --- |
| Empty input | ... |
| Too long / too many | ... |
| Unauthorised user | ... |
| Concurrent requests | ... |

## Constraints

- <Libraries allowed or forbidden, performance limits, patterns to follow, files not to touch>

## Done when

Each item is checkable by a command or an observable result.

- [ ] `<test command>` passes, including tests for every edge case above
- [ ] `<typecheck command>` and `<lint command>` are clean
- [ ] In the running app: <what you can see or do>

## Open questions

- <Anything the interview didn't settle. Resolve before building.>
