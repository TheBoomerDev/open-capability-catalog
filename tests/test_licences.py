"""A licence is read, never guessed."""
import hashlib, json, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, licences as l

APACHE = "Apache License\nVersion 2.0, January 2004\nhttp://www.apache.org/licenses/"
MIT = "MIT License\n\nCopyright (c) 2026 Somebody\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software"
# LICENSE.md of matlab/matlab-agentic-toolkit at 691c1d0e, and LICENSE of tekartik/sqflite at 53fcd924, as their manifests keep them.
MATHWORKS = """Copyright 2026 The MathWorks, Inc.
All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:
1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
3. In all cases, the software is, and all modifications and derivatives of the software shall be, licensed to you solely for use in conjunction with MathWorks products and service offerings.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""
BSD2 = """BSD 2-Clause License

Copyright (c) 2019, Alexandre Roux Tekartik
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""


class Tests(unittest.TestCase):
    def test_only_complete_expressions_count(self):
        for text, want in {"Complete terms in LICENSE.txt": None, "Proprietary. LICENSE.txt has complete terms": None, "MITT": None, "MIT AND": None, "MIT MIT": None,
                           "MPL-2.0": "MPL-2.0", "MIT OR Apache-2.0": "MIT OR Apache-2.0", "MIT license": "MIT", "CC BY 4.0": "CC-BY-4.0", "CC0-1.0": "CC0-1.0",
                           "(MIT AND CC-BY-4.0) OR Apache-2.0": "(MIT AND CC-BY-4.0) OR Apache-2.0"}.items():
            self.assertEqual(l.expression(text), want, text)

    def test_the_file_decides_when_the_header_points_at_it(self):
        self.assertEqual(l.resolve("Complete terms in LICENSE.txt", APACHE, "MIT"), ("Apache-2.0", "file"))
        self.assertEqual(l.resolve("", MIT, "Apache-2.0"), ("MIT", "file"))
        self.assertEqual(l.resolve("Apache-2.0 AND CC-BY-4.0", MIT)[0], "Apache-2.0 AND CC-BY-4.0")

    def test_reserved_rights_are_never_settled_here(self):
        for header in ("Proprietary. LICENSE.txt has complete terms", "NVIDIA Proprietary", "LicenseRef-Mine-1.0"):
            with self.assertRaises(l.Conflict):
                l.resolve(header, MIT, "MIT")
        with self.assertRaises(l.Conflict):
            l.resolve("see the website", "Ask us.", "MIT")

    def test_a_file_that_is_not_open_is_never_taken_for_open(self):
        """An open header next to a closed licence is a contradiction for a person to settle."""
        for text in ("Server Side Public License\nVERSION 1, OCTOBER 16, 2018", "Business Source License 1.1", "Elastic License 2.0", "PolyForm Noncommercial License 1.0.0",
                     '"Commons Clause" License Condition v1.0', "Creative Commons Attribution-NonCommercial 4.0 International", "Creative Commons Attribution-NoDerivatives 4.0"):
            for header in ("", "MIT", "BSD-3-Clause"):
                with self.assertRaisesRegex(l.Conflict, "not an open one", msg=text):
                    l.resolve(header, text, "MIT")
        self.assertEqual(l.resolve("", MIT + " and associated documentation. Not under the Elastic License.".rjust(1600), "MIT"), ("MIT", "file"))

    def test_a_licence_kept_to_one_product_is_not_open(self):
        """BSD-2-Clause with a third condition: only for use with MathWorks products. A person decides, as with reserved rights."""
        self.assertEqual([hashlib.sha256(x.encode()).hexdigest()[:16] for x in (MATHWORKS, BSD2)], ["97de97afab4fd62d", "c81f9454cf3107c1"])
        for header in ("https://www.mathworks.com/content/dam/mathworks/license/pmrl/license.md", "", "BSD-2-Clause"):
            with self.assertRaisesRegex(l.Conflict, "limits its use", msg=header):
                l.resolve(header, MATHWORKS, "BSD-2-Clause")
        self.assertEqual(l.resolve("", BSD2, "MIT"), ("BSD-2-Clause", "file"))
        for text, limits in {"only for use with Acme products": True, "may only be used in conjunction with Acme": True,
                             "You are solely responsible for determining the appropriateness of using": False}.items():
            self.assertEqual(bool(l.LIMITED.search(text)), limits, text)

    def test_approval_does_not_reach_what_is_not_open(self):
        closed = next(x for x in c.index().values() if l.restricted(x["license"]) and x.get("remote"))
        commit = c.manifest(closed["remote"])["commit"]
        with mock.patch.object(c, "trusted", return_value={}), mock.patch.object(c, "approved", return_value={closed["remote"]: commit}):
            self.assertFalse(c.usable(closed))
            with self.assertRaisesRegex(c.Failure, "not open source"):
                c.fetch(closed["remote"], closed["id"])
        with mock.patch.object(c, "trusted", return_value={closed["remote"]: {"commit": commit}}):
            self.assertTrue(c.usable(closed))

    def test_every_label_is_backed(self):
        """The label of each external Capability agrees with what its manifest keeps as proof."""
        for x in c.index().values():
            if x.get("remote"):
                record = c.manifest(x["remote"])["skills"][x["id"]]
                self.assertIn(record["basis"], ("header", "file", "source", "decision"), x["id"])
                if record["basis"] == "header" and record.get("declared"):
                    self.assertEqual(l.expression(record["declared"]), x["license"], x["id"])
                if l.RESERVED.search(record.get("declared", "")):
                    self.assertEqual(record["basis"], "decision", x["id"])


if __name__ == "__main__":
    unittest.main()
