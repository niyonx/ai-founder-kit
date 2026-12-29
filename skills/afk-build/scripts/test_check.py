import os
import tempfile
import unittest
from check import look, show


class Checks(unittest.TestCase):
    def run_on(self, files):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        for name, text in files.items():
            p = os.path.join(self.dir.name, name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)
        return look(self.dir.name)

    def test_clean(self):
        must, ask, seen, _ = self.run_on({"index.html": "<p id=a></p><script>a.textContent = name;</script>"})
        self.assertEqual((must, ask, seen), ([], [], 1))

    def test_secret_is_found_and_hidden(self):
        key = "sk_" + "live_" + "a1B2" * 6
        must, _, _, _ = self.run_on({"app.js": f"const k = '{key}'"})
        self.assertEqual(len(must), 1)
        self.assertNotIn(key, show(self.dir.name)[0])

    def test_env_file(self):
        self.assertEqual(len(self.run_on({".env": "A=1"})[0]), 1)
        self.assertEqual(self.run_on({".env": "A=1", ".gitignore": ".env\n"})[0], [])
        self.assertEqual(self.run_on({".env.example": "A="})[0], [])

    def test_public_name(self):
        self.assertEqual(len(self.run_on({"a.ts": "process.env.NEXT_PUBLIC_SERVICE_ROLE_KEY"})[0]), 1)
        self.assertEqual(self.run_on({"a.ts": "process.env.NEXT_PUBLIC_SITE_URL"})[0], [])

    def test_risks(self):
        for name, text in {"a.js": "el.innerHTML = `<b>${name}</b>`", "b.js": "eval(x)", "c.jsx": "<p dangerouslySetInnerHTML={x}/>",
                           "d.py": "db.execute(f\"select {x}\")", "e.py": "app.run(debug=True)",
                           "f.js": "'Access-Control-Allow-Origin': '*'", "g.html": "<input name='card_number'>"}.items():
            self.assertEqual(len(self.run_on({name: text})[1]), 1, text)

    def test_safe_lines(self):
        for name, text in {"a.js": "el.innerHTML = '';", "b.py": "db.execute('select * from t where id = ?', (x,))",
                           "c.js": "const m = re.exec(text)", "d.js": "const password = form.password.value"}.items():
            must, ask, _, _ = self.run_on({name: text})
            self.assertEqual((must, ask), ([], []), text)

    def test_table_rules(self):
        t = "create table orders (id int);\n"
        self.assertEqual(len(self.run_on({"a.sql": t})[1]), 1)
        self.assertEqual(self.run_on({"a.sql": t + "alter table orders enable row level security;"})[1], [])

    def test_other_peoples_code_is_skipped(self):
        self.assertEqual(self.run_on({"node_modules/x/a.js": "eval(x)"})[2], 0)


if __name__ == "__main__":
    unittest.main()
