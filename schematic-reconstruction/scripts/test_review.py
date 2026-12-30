"""Run with python scripts/test_review.py."""

import io
import unittest
from review import compare, read

XML = """<export><components>
<comp ref="R1"><value>10k</value><footprint>0603</footprint></comp>
<comp ref="J1"><value>Jack</value></comp></components><nets>
<net name="A"><node ref="R1" pin="1"/><node ref="J1" pin="1"/></net>
<net name="B"><node ref="R1" pin="2"/></net></nets></export>"""


def parse(data):
    return read(io.StringIO(data))


class Checks(unittest.TestCase):
    def test_rename_visible(self):
        report = compare(parse(XML), parse(XML.replace('"A"', '"X"')))
        self.assertTrue(report["structural_match"])
        self.assertEqual(len(report["renamed"]), 1)

    def test_faults(self):
        for bad in (
            XML.replace("10k", "100k"),
            XML.replace("0603", "0805"),
            XML.replace('</net>\n<net name="B">', ""),
            XML.replace('<node ref="J1"', '</net><net name="X"><node ref="J1"'),
            XML.replace('<node ref="R1" pin="2"/>', '<node ref="J1" pin="2"/>'),
        ):
            self.assertFalse(compare(parse(XML), parse(bad))["structural_match"])

    def test_invalid(self):
        for bad in (
            "<export/>",
            XML.replace('pin="2"', 'pin="1"'),
            XML.replace('comp ref="J1"', 'comp ref="R1"'),
        ):
            with self.assertRaises(ValueError):
                parse(bad)


if __name__ == "__main__":
    unittest.main()
