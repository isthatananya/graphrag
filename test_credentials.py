"""Offline credential-handling checks; no Neo4j connection or LLM required."""
import contextlib
import io
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import MagicMock, patch


ROOT = Path(__file__).resolve().parent
FAKE = {
    "NEO4J_URI": "neo4j://example.invalid:7687",
    "NEO4J_USERNAME": "test-user",
    "NEO4J_PASSWORD": "synthetic-test-password",
}


class CredentialTests(unittest.TestCase):
    def setUp(self):
        self.driver = MagicMock()
        self.dotenv = MagicMock()
        self.modules = {
            "dotenv": self.dotenv,
            "neo4j": MagicMock(GraphDatabase=self.driver),
            "langchain.embeddings": MagicMock(),
            "langchain_community.llms": MagicMock(),
            "neo4j_graphrag.experimental.pipeline.kg_builder": MagicMock(),
        }

    def execute(self, script, environment):
        output = io.StringIO()
        with patch.dict(sys.modules, self.modules), patch.dict(
            os.environ, environment, clear=True
        ), contextlib.redirect_stdout(output):
            runpy.run_path(str(ROOT / script))
        return output.getvalue()

    def test_scripts_use_environment_without_printing_credentials(self):
        for script in ("SimpleKGPipeline.py", "testcode.py"):
            with self.subTest(script=script):
                self.driver.reset_mock()
                self.dotenv.reset_mock()
                output = self.execute(script, FAKE)
                self.dotenv.load_dotenv.assert_called_once_with()
                self.driver.driver.assert_called_once_with(
                    FAKE["NEO4J_URI"],
                    auth=(FAKE["NEO4J_USERNAME"], FAKE["NEO4J_PASSWORD"]),
                )
                self.assertNotIn(FAKE["NEO4J_PASSWORD"], output)

    def test_missing_password_never_connects(self):
        environment = {k: v for k, v in FAKE.items() if k != "NEO4J_PASSWORD"}
        for script in ("SimpleKGPipeline.py", "testcode.py"):
            with self.subTest(script=script):
                self.driver.reset_mock()
                with self.assertRaisesRegex(KeyError, "NEO4J_PASSWORD"):
                    self.execute(script, environment)
                self.driver.driver.assert_not_called()


if __name__ == "__main__":
    unittest.main()
