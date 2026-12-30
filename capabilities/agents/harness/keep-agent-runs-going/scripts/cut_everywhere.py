#!/usr/bin/env python3
"""Kills the process that runs a thread at every point where it can be cut, lets another one go on, and looks at what a
person would notice: each effect once, each message once, and nothing left to do.

Then it takes each rule out: something has to go wrong without it, or this check proves nothing about that rule.
To check a runner of your own, put it in the place of `Threads` and `go_on` and leave the rest."""
import itertools
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from threads import RULES, Lost, Threads, go_on

ASK = ("send",)  # what needs the yes of a person


class Cut(BaseException):
    """What a kill does to the memory, without leaving the process."""


def opened(folder, late=0.0, rules=RULES, clock=None):
    t = Threads(Path(folder) / "threads.db", clock=clock or (lambda: time.time() + late), rules=rules)
    t.db.execute("pragma synchronous=off")  # it is the process that dies here, not the machine
    return t


def world(ledger):
    """What is outside: a ledger where each effect leaves a line, and a model that does the first thing still to be done."""
    def act(tool):
        def run(what):
            with open(ledger, "a", encoding="utf-8") as f:
                f.write(f"{tool} {what}\n")
            return "done"
        return run

    def model(log):
        for m in (e for e in log if e["is"] == "message"):
            how = [e["is"] for e in log if e.get("tool") == m["do"]][-1:]
            there = f"{m['do']} {m['what']}" in Path(ledger).read_text("utf-8").splitlines()
            if how not in (["result"], ["cut"]) or how == ["cut"] and not there:  # after a cut it was told to check, and it does
                return {"tool": m["do"], "with": {"what": m["what"]}}
        return {"say": "There it is."}
    return model, {"pay": act("pay"), "send": act("send")}


def session(folder, rules, at=0, kill=False, late=0.0):
    """One process that takes the thread. At the point number `at` it is cut."""
    count = 0

    def step(where):
        nonlocal count
        count += 1
        if count == at:
            if kill:
                os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
            raise Cut(where)
    model, tools = world(Path(folder) / "ledger")
    go_on(opened(folder, late, rules), "t", model, tools, ASK, step)
    return count


def play(folder, rules, cuts=(), kill=False):
    """Two messages, one of them sent twice, a question with its answer, and the cuts. Returns how many points there were to cut at."""
    (Path(folder) / "ledger").write_text("", "utf-8")
    late, points = 0.0, 0
    people = opened(folder, rules=rules)
    people.put("t", "m1", {"is": "message", "do": "pay", "what": "invoice 7"})
    people.put("t", "m1", {"is": "message", "do": "pay", "what": "invoice 7"})
    people.put("t", "m2", {"is": "message", "do": "send", "what": "the receipt"})
    for _ in range(12):
        people.clock = lambda: time.time() + late
        if not people.to_pick_up():
            if people.state("t") != "waiting":
                break
            people.put("t", f"a{len(people.read('t'))}", {"is": "answer", "yes": True})
        rest = next((at - points for at in cuts if at > points), 0)
        if kill:
            code = f"import sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); import cut_everywhere as c; print(c.session({str(folder)!r}, c.RULES, {rest}, True, {late}))"
            done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
            points += int(done.stdout or rest)
        else:
            try:
                points += session(folder, rules, rest, late=late)
            except Cut:
                points += rest
        late += 31  # the time of whoever was cut runs out
    return points


def faults(folder):
    """What a person would notice."""
    seen, t = [], opened(folder)
    log, ledger = t.read("t"), (Path(folder) / "ledger").read_text("utf-8").split("\n")[:-1]
    for effect in ("pay invoice 7", "send the receipt"):
        if ledger.count(effect) != 1:
            seen.append(f"“{effect}” happened {ledger.count(effect)} times")
    for what in ("invoice 7", "the receipt"):
        if sum(e.get("what") == what for e in log) != 1:
            seen.append(f"the message about {what} is {sum(e.get('what') == what for e in log)} times in the log")
    if t.state("t") != "idle" or t.inbox("t") or not log or log[-1]["is"] != "end":
        seen.append(f"it did not finish: {t.state('t')}, {len(t.inbox('t'))} unread")
    return seen


def together(rules):
    """What no kill shows: two processes, a lost answer, a message at the last moment and a thread that breaks whoever opens it."""
    seen, now = [], [0.0]
    say = {"is": "message", "do": "pay", "what": "x"}
    with tempfile.TemporaryDirectory() as folder:
        a, b = (opened(folder, rules=rules, clock=lambda: now[0]) for _ in range(2))
        a.put("sleep", "m", say)
        old, _ = a.take("sleep")
        if b.take("sleep"):
            seen.append("two processes had the thread at once")
        now[0] += 31  # the first one falls asleep longer than its time
        new, _ = b.take("sleep")
        b.append("sleep", new, 0, say, message="m")
        try:
            a.append("sleep", old, 0, {"is": "reply", "say": "from the past"})
            seen.append("a process that had lost the thread wrote in it")
        except Lost:
            pass
        a.put("lost", "m", say)
        who, _ = a.take("lost")
        a.append("lost", who, 0, say, message="m")
        a.append("lost", who, 1, {"is": "end"}, rest="idle")
        try:
            a.append("lost", who, 1, {"is": "end"}, rest="idle")  # the network lost the answer, so it is sent again
            if len(a.read("lost")) != 2:
                seen.append("a step sent again was saved twice")
        except Lost:
            seen.append("a step that was saved was taken for lost")
        a.put("late", "m", say)
        more = [{"is": "message", "do": "pay", "what": "y"}]

        def step(where):  # a message arrives just when it is going to rest
            if where == "before" and more and a.read("late")[-1:] == [{"is": "reply", "say": "hello"}]:
                b.put("late", "n", more.pop())
        go_on(a, "late", lambda log: {"say": "hello"}, {}, step=step)
        if a.inbox("late"):
            seen.append("it rested with a message unread")
        a.put("no longer", "m", say)
        done = []
        ask = lambda log: {"say": "hello"} if log[-1]["is"] != "message" else {"tool": "act", "with": {}}
        for message, entry in (("m", None), ("n", {"is": "stop"}), ("yes", {"is": "answer", "yes": True})):  # the yes comes when the question is closed
            if entry:
                a.put("no longer", message, entry)
            go_on(a, "no longer", ask, {"act": lambda: done.append(1)}, ask=("act",))
        if done or a.state("no longer") != "idle":
            seen.append("an old yes did what nobody was asking any more")
        a.put("breaks", "m", say)
        tries = 0
        while tries < 9 and a.take("breaks"):
            tries, now[0] = tries + 1, now[0] + 31
        if tries != 5:
            seen.append(f"a thread that breaks whoever opens it was opened {tries} times")
        for db in (a, b):
            db.db.close()
    return seen


def check(rules, kill=False):
    """A run without cuts, then one for each point where it can be cut and, if all goes well, for each two. Returns the points and what went wrong."""
    seen = {}

    def tried(cuts, kill):
        with tempfile.TemporaryDirectory() as folder:
            points = play(folder, rules, cuts, kill)
            for fault in faults(folder):
                seen.setdefault(fault, cuts)
            return points
    points = tried((), False)
    for at in range(1, points + 1):
        tried((at,), kill)
    for first, second in itertools.combinations(range(1, points + 1), 2) if not seen else ():
        tried((first, second), False)
    return points, [(f"cut at {' and '.join(map(str, cuts))}: " if cuts else "") + fault for fault, cuts in seen.items()] + together(rules)


if __name__ == "__main__":
    points, wrong = check(RULES, kill=True)
    print(f"With every rule: killed at each of its {points} points, and cut at each two of them, {len(wrong)} faults" + "".join(f"\n  {w}" for w in wrong))
    unnoticed = []
    for rule in sorted(RULES):
        _, broken = check(RULES - {rule})
        print(f"Without “{rule}”: " + (broken[0] if broken else "nothing goes wrong, so this check says nothing about it"))
        unnoticed += [] if broken else [rule]
    sys.exit(bool(wrong or unnoticed))
