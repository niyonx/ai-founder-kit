import unittest
from make_page import build

class T(unittest.TestCase):
    def test_all_parts(self):
        h = build({"title": "W", "posts": [{"name": "A", "when": "Mon", "where": "X", "say": "one\ntwo", "show": "s1\ns2", "caption": "cap"}], "extras": [{"name": "R", "text": "hi"}]})
        for x in ("1. A", "Mon, X", "one", "s2", "cap", "data-copy=c1", "data-copy=x1"):
            self.assertIn(x, h)
    def test_text_is_escaped(self):
        h = build({"title": "</title><script>bad()", "posts": [{"name": "<b>", "say": "\"</script><script>bad()", "caption": "a&b<i>"}], "words": {"copy": "</script><script>bad()"}})
        self.assertNotIn("<script>bad()", h); self.assertIn("a&amp;b&lt;i&gt;", h)
    def test_uneven_shots_refused(self):
        with self.assertRaises(ValueError): build({"posts": [{"name": "A", "say": "1\n2", "show": "1"}]})
    def test_empty_refused(self):
        for bad in ({}, {"posts": [{"name": "A"}]}, {"posts": [{"caption": "x"}]}):
            with self.assertRaises(ValueError): build(bad)

if __name__ == "__main__":
    unittest.main()
