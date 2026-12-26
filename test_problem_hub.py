import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import problem_hub as hub


class ProblemHubTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"IDEA_LAB_HUB_DB": str(Path(self.temp.name) / "hub.sqlite3")})
        self.env.start()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(self.env.stop)

    def problem(self, visibility):
        return hub.add_problem(title="Water reuse", description="Reduce water use", expected="A prototype",
            category="Environment", name="Example", email="example@example.com", affiliation="College",
            organization="Example College", visibility=visibility, attachment_name="notes.txt", attachment=b"notes")

    def test_review_and_solution_lifecycle(self):
        public_id = self.problem("Public")
        private_id = self.problem("Private")
        self.assertEqual(hub.public_problems(), [])
        hub.review("problem", public_id, "open")
        hub.review("problem", private_id, "open")
        self.assertEqual([p["id"] for p in hub.public_problems()], [public_id])
        with self.assertRaises(ValueError):
            hub.add_solution(private_id, description="Private", name="A", email="a@example.com", organization="")
        solution = hub.add_solution(public_id, description="Reuse water", name="A", email="a@example.com", organization="Lab")
        hub.review("solution", solution, "accept")
        self.assertEqual(hub.public_problems(), [])
        self.assertEqual(hub.public_problems(solved=True)[0]["id"], public_id)
        self.assertEqual(hub.accepted_solutions(public_id)[0]["description"], "Reuse water")

    def test_notification_uses_existing_sender(self):
        from problem_hub_ui import notify
        record = self.problem("Private")
        calls = []
        def sender(payload, endpoint, label):
            calls.append((payload, endpoint))
            return True, "sent"
        self.assertTrue(notify(sender, "problem", record, "Example", "example@example.com", "College", "Water reuse", "Private")[0])
        self.assertEqual(calls[0][1], "/api/contact")
        with hub.database() as db:
            self.assertEqual(db.execute("SELECT notified FROM problems WHERE id=?", (record,)).fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
