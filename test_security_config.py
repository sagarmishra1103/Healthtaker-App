import ast
import unittest
from pathlib import Path


class SecurityConfigTests(unittest.TestCase):
    def test_environment_configuration(self):
        expected = {
            "db.py": "MONGO_URI",
            "med.py": "GEMINI_API_KEY",
            "aisuggestion.py": "GEMINI_API_KEY",
            "health_report.py": "GEMINI_API_KEY",
            "app.py": "FLASK_SECRET_KEY",
        }
        for filename, variable in expected.items():
            with self.subTest(filename=filename):
                tree = ast.parse(Path(filename).read_text(encoding="utf-8"))
                references = [
                    node for node in ast.walk(tree)
                    if isinstance(node, ast.Subscript)
                    and isinstance(node.value, ast.Attribute)
                    and isinstance(node.value.value, ast.Name)
                    and node.value.value.id == "os"
                    and node.value.attr == "environ"
                    and isinstance(node.slice, ast.Constant)
                    and node.slice.value == variable
                ]
                self.assertTrue(references, variable)

    def test_local_secrets_ignored(self):
        rules = Path(".gitignore").read_text(encoding="utf-8").splitlines()
        for rule in (".env", ".env.*", "!.env.example"):
            self.assertIn(rule, rules)


if __name__ == "__main__":
    unittest.main()
