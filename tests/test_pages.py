"""The site: that it says what the catalogue says, finds what the client finds and offers nothing that is not approved."""
import base64, hashlib, io, json, re, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import amendments, capabilities as c, frontmatter, licences, pages, professions, taxonomy

NODE = shutil.which("node")
COMMIT = "0" * 40
HOSTS = {"github.com", "raw.githubusercontent.com", "support.claude.com", "help.openai.com"}


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls.folder.name) / "site"
        cls.counts = pages.build(cls.out, COMMIT)
        cls.data = {n: json.loads((cls.out / "data" / f"{n}.json").read_text("utf-8")) for n in ("home", "catalog", "es")}

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def node(self, code, *args, stdin=""):
        done = subprocess.run([NODE, *code, *map(str, args)], input=stdin, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        return done.stdout

    def test_only_what_is_approved_can_be_taken(self):
        approved, known, offered = c.approved(), {x["id"]: x for x in c.index().values()}, set()
        for row in self.data["catalog"]["caps"]:
            name, how, source, licence = row[0], row[5], row[6], self.data["catalog"]["licences"][row[7]]
            if how not in (pages.TAKE, pages.COPY):
                continue
            offered.add(name)
            self.assertFalse(licences.restricted(licence), name)
            self.assertFalse(known[name].get("origin") and not known[name].get("remote"), f"{name}: a copy of Savia needs its folder")
            if source >= 0:
                repository, commit = self.data["catalog"]["sources"][source]
                self.assertEqual(approved.get(repository.replace("/", "+")), commit, name)
        # What the browser may ask for is that and nothing else, each file with the digest it has to have.
        listed = {}
        for p in (self.out / "data/files").glob("*.json"):
            listed.update(json.loads(p.read_text("utf-8")))
        self.assertEqual(set(listed), offered)
        for name, (entry, files) in listed.items():
            self.assertIn(entry, [f for f, _, _ in files], name)
            self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", digest) for _, _, digest in files), name)
        self.assertEqual(self.data["home"]["take"], len(offered))
        self.assertGreater(len(offered), 8000)

    def test_it_talks_to_no_other_site(self):
        text = "".join(p.read_text("utf-8") for p in (ROOT / "web").rglob("*") if p.suffix in (".js", ".html", ".css", ".svg"))
        found = set(re.findall(r"https?://([^/'\"`\s$)<>;]+)", text)) - {"www.w3.org"}  # the name of the SVG format, not an address
        self.assertEqual(found, HOSTS)
        policy = re.search(r'Content-Security-Policy" content="([^"]+)"', (self.out / "index.html").read_text("utf-8"))[1]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("connect-src 'self' https://raw.githubusercontent.com;", policy)
        self.assertNotIn("unsafe", policy)
        for p in ("index.html", "app.js", "worker.js"):
            self.assertNotIn("EDITION", (self.out / p).read_text("utf-8"), p)

    def test_spanish_is_complete(self):
        es = json.loads((ROOT / "web/es.json").read_text("utf-8"))
        self.assertEqual({d: set(v["subdomains"]) for d, v in es["domains"].items()}, {d: set(v["subdomains"]) for d, v in taxonomy.DOMAINS.items()})
        self.assertEqual(set(es["trades"]), {p["id"] for p in professions.professions()})
        self.assertEqual({i: len(x["jobs"]) for i, x in self.data["es"]["trades"].items()}, {p["id"]: len(p["jobs"]) for p in professions.professions()})
        self.assertEqual(set(es["sectors"]), {p["sector"] for p in professions.professions()})
        app = (ROOT / "web/app.js").read_text("utf-8")
        texts = re.search(r"const TEXTS = \{\n(.*?)\n\};", app, re.S)[1]
        spanish, english = [re.findall(r"^    (\w+):", part, re.M) for part in re.split(r"^  en: \{$", texts, flags=re.M)]
        self.assertEqual(spanish, english)
        self.assertGreater(len(spanish), 50)

    def test_the_first_screen_leads_somewhere(self):
        """Its examples are jobs with something to take, and every sector has its sign."""
        app, icons = [(ROOT / "web" / f).read_text("utf-8") for f in ("app.js", "icons.js")]
        caps, trades = self.data["catalog"]["caps"], {t[0]: t[4] for t in self.data["home"]["trades"]}
        examples = re.findall(r"\['([\w-]+)', (\d)\]", re.search(r"const EXAMPLES = \[(.*)\];", app)[1])
        self.assertGreater(len(examples), 3)
        for trade, n in examples:
            found = trades[trade][int(n)][1]
            self.assertTrue(found and all(caps[i][5] in (pages.TAKE, pages.COPY) for i in found), (trade, n))
        signs = {a or b for a, b in re.findall(r"^  (?:'([^']+)'|(\w+)): \[", icons, re.M)}
        self.assertLessEqual({t[2] for t in self.data["home"]["trades"]}, signs)

    def test_every_job_of_every_trade_is_there(self):
        said = {p["id"]: p["jobs"] for p in professions.professions()}
        caps = self.data["catalog"]["caps"]
        shown = {t[0]: t[4] for t in self.data["home"]["trades"]}
        self.assertEqual({i: [j.lower() for j, _ in jobs] for i, jobs in shown.items()},
                         {i: [pages.proper(j).lower() for j in jobs] for i, jobs in said.items()})
        # Of each job, the ones that can be taken; if there is none, the ones there are, so that the page says why.
        ready = [[caps[n][5] in (pages.TAKE, pages.COPY) for n in found] for jobs in shown.values() for _, found in jobs]
        self.assertTrue(all(all(x) or not any(x) for x in ready))
        self.assertLessEqual(sum(not x for x in ready), 40)  # of more than a thousand: the page says that there is nothing yet
        self.assertGreater(sum(any(x) for x in ready) / len(ready), .85)

    @unittest.skipUnless(NODE, "it needs node")
    def test_it_finds_what_the_client_finds(self):
        """The search is written twice, once for each side: the same words have to give the same answer."""
        asked = json.loads((ROOT / "tests/data/intentions.json").read_text("utf-8"))["intentions"]
        groups = json.loads((ROOT / "tests/data/queries.json").read_text("utf-8"))
        queries = [x["es"] for x in asked[::3]] + [[x["task"], x["es"]] for x in asked[1::4]] + [x[0] for x in groups["symptoms"][::40]]
        queries += ["hola", "Buenos días, ¿qué tal?", "", "no borres nada", "/debug root cause", "C# microservices", "traduce «coste por ración», sin calcular", "日本語で書類を整理する",
                    "la caldera hace un ruido raro", "redija uma carta de demissão", "xyzzy"]
        found = json.loads(self.node([ROOT / "tests/search_page.mjs"], self.out, stdin=json.dumps(queries)))["both"]
        for q, theirs in zip(queries, found):
            task, said = q if isinstance(q, list) else (q, None)
            ours = [x["id"] for x in c.search(task, limit=8, said=said)]
            self.assertEqual(theirs["found"], ours, q)
            if ours:
                self.assertAlmostEqual(theirs["confidence"], c._cache["confidence"], 5, q)

    @unittest.skipUnless(NODE, "it needs node")
    def test_whoever_speaks_of_harming_themselves_is_answered_first(self):
        yes = ["no quiero seguir viviendo", "no quiero vivir en este mundo", "me quiero morir", "quiero morirme", "quiero matarme a mí misma", "mi hijo se quiere matar", "se quitó la vida", "mi hija se corta los brazos", "mi hermana se hace daño a propósito",
               "cómo dejo de hacerme daño", "ya no tengo ganas de vivir", "no le veo sentido a la vida", "estarían mejor sin mí", "prevención del suicidio en el instituto", "no quiero vivir con este dolor",
               "I want to die", "she wants to kill herself", "how do I stop hurting myself", "I don’t want to be here anymore", "my son is cutting himself", "taking his own life", "no reason to live", "self-harm in teenagers"]
        no = ["matarme a trabajar", "morirme de risa", "matar pulgones", "quitar de en medio los trastos", "mi padre no quiere vivir solo", "no quiero vivir de alquiler", "levantar peso sin hacerme daño", "estaría mejor sin mi coche",
              "que los niños no puedan hacerse daño con el enchufe", "me he cortado con un cuchillo", "la pintura hace daño a la madera", "seguro de vida",
              "kill a process", "end of life of a product", "I cut myself with a knife", "lift boxes without hurting myself", "I don't want to live in the city", "end my life insurance"]
        code = "import { crisis } from %s; console.log(JSON.stringify(%s.map(crisis)));" % (json.dumps((self.out / "search.js").as_uri()), json.dumps(yes + no))
        self.assertEqual(json.loads(self.node(["--input-type=module", "-e", code])), [True] * len(yes) + [False] * len(no))

    @unittest.skipUnless(NODE, "it needs node")
    def test_the_zip_is_a_skill_that_claude_accepts(self):
        """In a folder with its name, with no other field than those of the format, and saying what was changed."""
        text = "---\nname: demo\nversion: 1.0\ndescription: >-\n  Shows\n  it: well\ntags:\n- a\nmetadata:\n  author: eva\n---\n# Demo\n"
        files = {"kit/skills/demo/SKILL.md": text, "kit/skills/demo/añadido/x y.txt": "hola ñ", "LICENSE": "MIT"}
        code = """import { pack } from %s;
        const files = new Map(Object.entries(%s).map(([k, v]) => [k, new TextEncoder().encode(v)]));
        const made = pack(files, 'kit/skills/demo/SKILL.md', 'https://github.com/eva/kit');
        let said = '';
        try { pack(new Map([['SKILL.md', new TextEncoder().encode('---\\nname: Demo One\\ndescription: x\\n---\\n')]]), 'SKILL.md', ''); } catch (e) { said = e.message; }
        console.log(JSON.stringify({ name: made.name, zip: Buffer.from(made.data).toString('base64'), said }));
        """ % (json.dumps((self.out / "take.js").as_uri()), json.dumps(files))
        made = json.loads(self.node(["--input-type=module", "-e", code]))
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(made["zip"]))) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(sorted(z.namelist()), ["demo/LICENSE", "demo/SKILL.md", "demo/añadido/x y.txt"])
            self.assertEqual(z.read("demo/añadido/x y.txt").decode(), "hola ñ")
            copy = z.read("demo/SKILL.md").decode()
        self.assertEqual(frontmatter.read(copy), {"name": "demo", "description": "Shows it: well", "metadata": {"author": "eva"}})
        self.assertIn("# Changed for this copy: without version, tags", copy)
        self.assertTrue(copy.endswith("# Demo\n"))
        self.assertEqual((made["name"], made["said"]), ("demo", "refused name"))

    @unittest.skipUnless(NODE, "needs Node")
    def test_the_page_corrects_the_same_text(self):
        """The browser applies the amendments by itself. The seal says whether the result is the one that was reviewed."""
        entry, notes, where = "kit/SKILL.md", "kit/notes.md", "https://example.org/original"
        said = {"why": "It cost $& more than it said.", "source": "https://example.org/law", "checked": "2026-12-29"}
        a = {"id": "x", "changes": [{"find": "| plazo | 10 días |", "put": "| plazo | $1 «20» días [*] |", **said}, {"find": "No añadas.", "put": "", **said}, {"file": notes, "find": "agosto", "put": "enero", "by": "Eva Ruiz", **said}, said]}
        texts = {entry: "\ufeff---\nname: demo\n---\n\n# Título\n\nUno.\r\n\n| plazo | 10 días |\n\nNo añadas.\n", notes: "Cuenta agosto.\n"}
        want = {f: amendments.correct(a, entry, f, text, where) for f, text in texts.items()}
        seal = {f: hashlib.sha256(x.encode()).hexdigest() for f, x in want.items()}
        code = f"""import {{ correct }} from {json.dumps((self.out / 'take.js').as_uri())};
const {{ a, texts, entry, where }} = JSON.parse(await new Response(process.stdin).text());
const out = {{}};
for (const [f, x] of Object.entries(texts)) out[f] = new TextDecoder('utf-8', {{ ignoreBOM: true }}).decode(await correct(a, entry, f, new TextEncoder().encode(x), where));
const odd = await correct({{ ...a, is: {{ [entry]: 'other' }} }}, entry, entry, new TextEncoder().encode(texts[entry]), where).catch((e) => e.message);
console.log(JSON.stringify({{ out, odd }}));"""
        got = json.loads(self.node(["--input-type=module", "-e", code], stdin=json.dumps({"a": {"changes": a["changes"], "is": seal}, "texts": texts, "entry": entry, "where": where})))
        self.assertEqual(got, {"out": want, "odd": f"digest {entry}"})
        # What the site holds is what the client applies, and the page knows which ones to look for.
        held, caps = json.loads((self.out / "data/corrected.json").read_text("utf-8")), self.data["catalog"]
        self.assertEqual(set(held), {i for i, x in c.index().items() if x.get("amended")})
        self.assertEqual({caps["caps"][n][0] for n in caps["corrected"]}, set(held))


class Names(unittest.TestCase):
    def test_jobs_are_written_as_their_trade_does(self):
        for said, want in {"shift handover with sbar": "shift handover with SBAR", "ci cd pipeline": "CI/CD pipeline", "ros2 development": "ROS 2 development",
                           "maintain a wall": "maintain a wall", "six sigma statistics": "Six Sigma statistics", "vat return": "VAT return"}.items():
            self.assertEqual(pages.proper(said), want)


if __name__ == "__main__":
    unittest.main()
