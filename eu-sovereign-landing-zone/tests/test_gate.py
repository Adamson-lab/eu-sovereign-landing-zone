import datetime as dt, json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools", "sovereignty_gate"))
import gate
FX = os.path.join(os.path.dirname(__file__), "fixtures")
load = lambda n: json.load(open(os.path.join(FX, n)))
TODAY = dt.date(2026, 11, 27)

class GateTests(unittest.TestCase):
    def test_compliant_passes(self):
        self.assertEqual(gate.evaluate(load("compliant.json"), today=TODAY), [])

    def test_violations_detected(self):
        rules = {r for r, _, _ in gate.evaluate(load("violating.json"), today=TODAY)}
        self.assertTrue({"SOV-001", "SOV-002", "SOV-003", "SOV-005", "SOV-006", "SOV-007"} <= rules)

    def test_expired_exception_does_not_exempt(self):
        res = gate.evaluate(load("violating.json"), today=TODAY)
        self.assertTrue(any(r == "SOV-005" for r, _, _ in res))
        self.assertTrue(any(r == "SOV-007" for r, _, _ in res))

    def test_valid_exception_exempts_but_is_time_boxed(self):
        plan = {"resource_changes": [{"address": "azurerm_public_ip.x", "type": "azurerm_public_ip",
            "change": {"actions": ["create"], "after": {"location": "westeurope",
            "tags": {"sov_exception": "CHG-9", "sov_exception_expiry": "2026-12-15"}}}}]}
        self.assertEqual(gate.evaluate(plan, today=TODAY), [])
        plan["resource_changes"][0]["change"]["after"]["tags"]["sov_exception_expiry"] = "2027-06-01"
        self.assertTrue(any(r == "SOV-007" for r, _, _ in gate.evaluate(plan, today=TODAY)))

    def test_strict_mode_rejects_non_eu_eea(self):
        plan = {"resource_changes": [{"address": "azurerm_resource_group.ch", "type": "azurerm_resource_group",
            "change": {"actions": ["create"], "after": {"location": "switzerlandnorth",
            "tags": {"data_classification": "a", "sovereignty_zone": "b", "owner": "c"}}}}]}
        self.assertEqual(gate.evaluate(plan, strict=False, today=TODAY), [])
        self.assertEqual(len(gate.evaluate(plan, strict=True, today=TODAY)), 1)

    def test_cli_exit_codes(self):
        self.assertEqual(gate.main([os.path.join(FX, "compliant.json"), "--today", "2026-11-27"]), 0)
        self.assertEqual(gate.main([os.path.join(FX, "violating.json"), "--today", "2026-11-27"]), 1)
        self.assertEqual(gate.main(["/nonexistent.json"]), 2)

if __name__ == "__main__":
    unittest.main()
