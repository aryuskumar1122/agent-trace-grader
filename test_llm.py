from unittest import TestCase
from advisor import assess, Assessment
from router import fake


class ReviewTests(TestCase):
    def test_paraphrase(self):
        model = fake(
            Assessment(verdict="equivalent", quote="ID", reason="same requirement")
        )
        self.assertEqual(assess("Send ID", "Share ID", model)["verdict"], "equivalent")

    def test_invented_quote(self):
        with self.assertRaises(ValueError):
            assess(
                "pending",
                "approved",
                fake(
                    Assessment(
                        verdict="contradiction", quote="paid", reason="changed status"
                    )
                ),
            )


class RoutingTests(TestCase):
    def test_paid_block(self):
        from unittest.mock import patch
        from router import model_id

        with patch.dict("os.environ", {"OPENROUTER_MODEL": "openai/gpt-4o-mini"}):
            with self.assertRaises(ValueError):
                model_id()
