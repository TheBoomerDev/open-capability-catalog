---
name: test-first
description: "Develops behaviour in short cycles: a failing test, the minimal code and clean-up. Use it to add a feature, fix a bug or change behaviour (TDD, test-driven, write tests, red green refactor)."
---

# Tests first, in slices

A test describes what the system does, seen from outside. If you change the inside and behaviour stays, the test must keep passing.

## Before the first cycle

1. Find out how this project is tested: command, structure, existing helpers. Use them.
2. Choose where to test. The fewer points and the higher up, the better.
3. List the behaviours, errors included, and order them by risk. Agree on them with the person if they change the scope.

## The cycle

1. **Red.** Write a single test. Run it and see that it fails for the expected reason, not for a syntax or import error.
2. **Green.** Write the simplest code that makes it pass. Run the whole suite.
3. **Clean.** With everything green, improve names and duplication. Do not add behaviour.
4. Repeat with the next slice.

Writing all the tests at once produces tests of the design you imagined. The first slice should cross the system end to end.

## What makes a test good

- Its name reads like a rule of the domain.
- The expected value is worked out another way. Copying the code's formula only checks that it is copied.
- It uses real pieces when they are fast. Fake what leaves the process: network, clock, randomness, payments.
- It checks results, not which methods were called.
- It covers empty, limit, error and repetition.

## If there is already code

- **Bug:** first the test that reproduces it.
- **Legacy code without tests:** capture what it does today at the edge you will touch, then change it.
- **You wrote the code first:** take it out, check that the test fails and put it back.

## Beware of

Changing an existing test so your change passes. If the test is wrong, explain why and ask for it to be accepted as a change in behaviour.
