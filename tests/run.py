"""The same tests as `python -m unittest discover -s tests`, shared among the processors.

Each class goes to one process, whole, because its tests share what they prepare. Those of a class marked `apart`
prepare nothing, take long, and travel one by one and first.
"""
import io, multiprocessing, os, sys, time, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def each(suite):
    for x in suite:
        if isinstance(x, unittest.TestSuite):
            yield from each(x)
        else:
            yield x


def share():
    first, whole = [], {}
    for t in each(unittest.defaultTestLoader.discover(str(HERE))):
        kind = type(t)
        if kind.__module__ == "unittest.loader":  # a module that cannot be imported
            raise SystemExit(str(getattr(t, "_exception", t)))
        if getattr(kind, "apart", False):
            first.append([t.id()])
        else:
            whole.setdefault(f"{kind.__module__}.{kind.__qualname__}", []).append(t.id())
    return [*first, *sorted(whole.values(), key=len, reverse=True)]


def work(names):
    out, start = io.StringIO(), time.time()
    done = unittest.TextTestRunner(stream=out, verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(names))
    return names, done.testsRun, len(done.skipped), done.wasSuccessful(), out.getvalue(), time.time() - start


# After a commit, Git may tidy up in the background, and its files come and go while a test looks at the folder.
QUIET = {"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false", "GIT_CONFIG_KEY_1": "gc.auto", "GIT_CONFIG_VALUE_1": "0"}


def main():
    os.environ.update(QUIET)
    sys.path.insert(0, str(HERE))
    start, units = time.time(), share()
    ran = skipped = 0
    broken = []
    with multiprocessing.get_context("spawn").Pool(os.cpu_count(), sys.path.insert, (0, str(HERE))) as pool:
        for names, n, away, good, text, took in pool.imap_unordered(work, units):
            ran, skipped = ran + n, skipped + away
            print(f"{'ok  ' if good else 'FAIL'} {took:6.1f} s  {names[0] if len(names) == 1 else names[0].rsplit('.', 1)[0]} ({n})", flush=True)
            if not good:
                broken.append(text)
    print("\n".join(["", *broken, f"{ran} tests in {time.time() - start:.0f} s, {skipped} skipped: {'FAILED' if broken else 'OK'}"]))
    # Fewer tests than were found means that some never started, which would otherwise look like a success.
    return bool(broken) or ran < sum(map(len, units))


if __name__ == "__main__":
    sys.exit(main())
