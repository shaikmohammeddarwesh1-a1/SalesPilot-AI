import unittest
from benchmark import dataset,evaluate,run_baseline,summarize
class BenchmarkTests(unittest.TestCase):
    def test_unique_cases(self):
        rows=dataset();self.assertEqual(len(rows),26);self.assertEqual(len(set(x["id"] for x in rows)),26)
    def test_baseline_denominator(self):
        rows=dataset();result=run_baseline(rows);self.assertEqual(result["summary"]["cases"],26);self.assertEqual(len(result["results"]),26)
    def test_error_counts_as_incorrect(self):
        r=summarize([dict(valid=True,ms=10,checks=dict(intent=True,budget=True,staff=True,action=True,reply_guard=True)),dict(valid=False,ms=20,error="TimeoutError")])
        self.assertEqual(r["accuracy_pct"]["intent"],50);self.assertEqual(r["p95_ms"],20);self.assertEqual(r["errors"]["TimeoutError"],1)
    def test_grounded_plan(self):
        c=next(x for x in dataset() if x["id"]=="budget_natural")
        p=dict(intent="qualify",budget=8000,staff=3,budget_evidence="spend 8000 per month",staff_evidence="3 accounts",action_evidence=None,slot=None,reply="Let us review your requirements.")
        checks,command=evaluate(c,p);self.assertTrue(all(checks.values()));self.assertIsNone(command)
if __name__=="__main__":unittest.main(verbosity=2)
