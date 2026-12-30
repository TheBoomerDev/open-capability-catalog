#!/usr/bin/env python3
"""A thread of an agent that goes on after a cut. Reference to read and adapt: SQLite and the standard library.

The thread is a log that only grows. One owner at a time writes in it. Everybody else leaves messages in its inbox.
With another database the rules are the same: each operation is one transaction that locks the row of the thread first."""
import json
import sqlite3
import time
import uuid

RULES = frozenset(("same", "place", "replay", "inbox", "cut", "tries"))  # cut_everywhere.py takes them out one by one


class Lost(Exception):
    """Somebody else has the thread now: stop, and throw away what is in memory."""


class Unread(Exception):
    """Something came in while it was about to rest."""


class Threads:
    def __init__(self, path, lease=30, most=5, clock=time.time, rules=RULES):
        self.lease, self.most, self.clock, self.rules = lease, most, clock, rules
        self.db = sqlite3.connect(path, timeout=30, isolation_level=None)
        self.db.executescript("""
            create table if not exists runs(thread text primary key, owner text, until real not null default 0,
                                            state text not null default 'idle', tries int not null default 0);
            create table if not exists log(thread text, seq int, owner text, message text, entry text not null, primary key(thread, seq));
            create table if not exists inbox(pos integer primary key autoincrement, thread text, message text, entry text not null);""")

    def __enter__(self):
        self.db.execute("begin immediate")
        return self.db

    def __exit__(self, kind, *_):
        self.db.execute("rollback" if kind else "commit")

    def put(self, thread, message, entry):
        """A message, an answer or a stop, from anybody. The same one twice counts once."""
        with self as db:
            db.execute("insert or ignore into runs(thread) values(?)", (thread,))
            if "same" in self.rules and db.execute("select 1 from inbox where thread=? and message=? union select 1 from log where thread=? and message=?", (thread, message) * 2).fetchone():
                return False
            db.execute("insert into inbox(thread, message, entry) values(?,?,?)", (thread, message, json.dumps(entry)))
            db.execute("update runs set tries=0 where thread=?", (thread,))
            return True

    def take(self, thread):
        """A new owner that nobody had before, and the log. Nothing if somebody has it, if there is no work or after too many tries."""
        with self as db:
            row = db.execute("select owner, until, state, tries from runs where thread=?", (thread,)).fetchone()
            if not row or row[0] and row[1] > self.clock() or not (row[2] == "running" or self.inbox(thread)):
                return None
            if row[3] >= self.most and "tries" in self.rules:
                return None
            owner = uuid.uuid4().hex
            # The try is counted before the log is read: a thread that breaks the process on opening has to stop some day.
            db.execute("update runs set owner=?, until=?, state='running', tries=tries+1 where thread=?", (owner, self.clock() + self.lease, thread))
            return owner, self.read(thread)

    def renew(self, thread, owner):
        """Every ten seconds, from a timer, while the model or a tool works; and right before an effect outside."""
        with self as db:
            if not db.execute("update runs set until=? where thread=? and owner=?", (self.clock() + self.lease, thread, owner)).rowcount:
                raise Lost(thread)

    def append(self, thread, owner, seq, entry, rest=None, message=None):
        """Saves a step in its place. With `rest` (idle or waiting) it also lets go of the thread, in the same transaction."""
        with self as db:
            written = db.execute("select owner from log where thread=? and seq=?", (thread, seq)).fetchone()
            if written and written[0] == owner and "replay" in self.rules:
                return  # it was saved, and what got lost was the answer
            holder, = db.execute("select owner from runs where thread=?", (thread,)).fetchone()
            place, = db.execute("select count(*) from log where thread=?", (thread,)).fetchone()
            if (holder != owner or seq != place) and "place" in self.rules:
                raise Lost(thread)
            if rest and self.inbox(thread) and "inbox" in self.rules:
                raise Unread(thread)
            db.execute("insert into log values(?,?,?,?,?)", (thread, place, owner, message, json.dumps(entry)))
            if message:
                db.execute("delete from inbox where pos=(select min(pos) from inbox where thread=? and message=?)", (thread, message))
            if rest:
                db.execute("update runs set owner=null, until=0, tries=0, state=? where thread=?", (rest, thread))
            else:
                db.execute("update runs set until=? where thread=?", (self.clock() + self.lease, thread))

    def leave(self, thread, owner, goes_on=True):
        """An orderly stop. For a restart it gives its try back; if it was the person who left, the thread waits for them."""
        with self as db:
            db.execute("update runs set owner=null, until=0, tries=case when ? then max(tries-1, 0) else ? end where thread=? and owner=?", (goes_on, self.most, thread, owner))

    def inbox(self, thread):
        return [(m, json.loads(e)) for m, e in self.db.execute("select message, entry from inbox where thread=? order by pos", (thread,))]

    def read(self, thread):
        return [json.loads(e) for e, in self.db.execute("select entry from log where thread=? order by seq", (thread,))]

    def state(self, thread):
        return self.db.execute("select state from runs where thread=?", (thread,)).fetchone()[0]

    def to_pick_up(self):
        """The threads with something to do and nobody alive on them. Look on starting and every half minute."""
        return [t for t, in self.db.execute("""select thread from runs r where (owner is null or until <= ?) and tries < ?
                                               and (state = 'running' or exists(select 1 from inbox i where i.thread = r.thread))""", (self.clock(), self.most))]


def go_on(threads, thread, model, tools, ask=(), step=lambda where: None):
    """One loop, for a new message and for a run that was cut: what comes next is decided only by the end of the log.
    `model(log)` returns {"say": text} or {"tool": name, "with": arguments}. The tools in `ask` need the yes of a person."""
    taken = threads.take(thread)
    if not taken:
        return False
    owner, log = taken
    found = len(log)  # what comes before this was saved by another process

    def save(entry, rest=None, message=None):
        step("before")
        threads.append(thread, owner, len(log), entry, rest, message)  # nothing goes on until this is saved
        step("after")
        log.append(entry)

    while True:
        last = next((e for e in reversed(log) if e["is"] != "late answer"), {"is": "nothing"})
        if last["is"] == "call" or last["is"] == "answer" and last["yes"]:
            call = last if last["is"] == "call" else next(e for e in reversed(log) if e["is"] == "question")
            if len(log) == found and "cut" in threads.rules:
                save({"is": "cut", "tool": call["tool"], "say": "It was cut off and may have taken effect. Check before doing it again."})
                continue
            threads.renew(thread, owner)  # narrows the time in which two can act at once; a key that the other side checks closes it
            try:
                result = tools[call["tool"]](**call["with"])
            except Exception as e:
                result = f"It failed: {e}"
            step("done")
            save({"is": "result", "tool": call["tool"], "say": result})
            continue
        came = threads.inbox(thread)
        if came:
            message, entry = came[0]
            if last["is"] == "question" and entry["is"] != "answer":
                save({"is": "closed", "tool": last["tool"], "say": "Not done: something else came in instead of the answer."})
            else:
                save({"is": "late answer"} if entry["is"] == "answer" and last["is"] != "question" else entry, message=message)
            continue
        try:
            if last["is"] in ("reply", "stop"):
                save({"is": "end"}, rest="idle")
                return True
            said = model(log)
            if "say" in said:
                save({"is": "reply", "say": said["say"]})
            elif said["tool"] in ask:
                save({"is": "question", "tool": said["tool"], "with": said["with"]}, rest="waiting")
                return True
            else:
                save({"is": "call", "tool": said["tool"], "with": said["with"]})
        except Unread:
            continue
