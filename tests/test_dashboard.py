"""Verify the dashboard derives insights from persisted synthetic events."""
import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ["DB_PATH"]=str(Path(cls.tmp.name)/"dashboard.db")
        os.environ.pop("OPENAI_API_KEY",None)
        os.environ["DELIVERY_MODE"]="inbox"
        import app
        cls.a=app
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def call(self,m,p,b=None):
        data,status=self.a.app.dispatch(m,p,b);self.assertEqual(status,200,data);return data
    def test_empty_dashboard(self):
        with self.a.db() as c:
            for table in ("leads","messages","bookings","decisions","outbox","delivery_jobs","reports","request_receipts"):
                c.execute("DELETE FROM "+table)
        i=self.call("GET","/api/insights")
        self.assertEqual(i["bookings"],0);self.assertIsNone(i["cost_per_booking"]);self.assertEqual(len(i["trend"]),7)
    def test_priority_and_consent(self):
        i=self.call("POST","/api/leads",{"name":"Qualified","consent":True})["id"]
        self.call("POST","/api/chat",{"lead":i,"text":"budget 8000, 3 staff"})
        d=self.call("GET","/api/insights")
        self.assertEqual(next(x for x in d["priority"] if x["id"]==i)["score"],100)
        self.assertGreaterEqual(d["followups_pending"],1)
        self.call("POST","/api/chat",{"lead":i,"text":"Do not contact me"})
        d=self.call("GET","/api/insights")
        self.assertNotIn(i,[x["id"] for x in d["priority"]])
    def test_frontend_contract(self):
        html,mime=self.call("GET","/")
        self.assertIn("Customer acquisition overview",html);self.assertIn("api('insights')",html)
        self.assertIn("Export CSV",html);self.assertIn("aria-live",html);self.assertIn("text/html",mime)
if __name__=="__main__":unittest.main(verbosity=2)
