import unittest
from benchmark import summarize
class PlanTests(unittest.TestCase):
    def test_nested_plan(self):
        plan=[{"Execution Time":2.3,"Planning Time":0.1,"Plan":{"Node Type":"Limit","Actual Rows":20,"Shared Hit Blocks":4,"Plans":[{"Node Type":"Index Scan","Index Name":"sample","Actual Rows":20}]}}]
        result=summarize(plan)
        self.assertEqual(result["executionMs"],2.3)
        self.assertEqual(result["sharedHitBlocks"],4)
        self.assertEqual(result["nodes"][1]["index"],"sample")
