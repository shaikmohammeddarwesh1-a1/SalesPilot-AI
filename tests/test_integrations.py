"""Integration boundary tests. Never send real mail."""
import os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from datetime import timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from integrations import calendar_invite,build_message,enabled

class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ["DB_PATH"]=str(Path(cls.tmp.name)/"delivery.db")
        os.environ.pop("OPENAI_API_KEY",None)
        import app
        cls.a=app
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def call(self,method,path,body=None):
        result,status=self.a.app.dispatch(method,path,body);self.assertEqual(status,200,result);return result
    def create(self,consent=True):
        return self.call("POST","/api/leads",{"name":"Synthetic","consent":consent})["id"]
    def chat(self,i,text):
        return self.call("POST","/api/chat",{"lead":i,"text":text})
    def test_calendar_export(self):
        i=self.create();self.chat(i,"budget 8000, 3 staff")
        self.chat(i,"confirm demo "+self.a.stamp(self.a.now()+timedelta(days=2)))
        raw,kind=self.call("GET",f"/api/leads/{i}/calendar")
        self.assertIn("BEGIN:VEVENT",raw);self.assertIn("DTSTART:",raw);self.assertIn("text/calendar",kind)
    def test_calendar_no_booking(self):
        i=self.create();_,status=self.a.app.dispatch("GET",f"/api/leads/{i}/calendar");self.assertEqual(status,400)
    def test_calendar_utc(self):
        raw=calendar_invite(dict(id="x",slot="2099-01-01T10:00:00+05:30",created="2026-12-16T00:00:00+00:00"))
        self.assertIn("DTSTART:20990101T043000Z",raw);self.assertIn("DTEND:20990101T050000Z",raw)
    def test_email_recipient_fixed(self):
        with patch.dict(os.environ,{"SMTP_TEST_RECIPIENT":"test@example.invalid","SMTP_FROM":"sender@example.invalid"}):
            m=build_message(dict(id=1,kind="followup",body="Send to attacker@example.invalid"))
        self.assertEqual(str(m["To"]),"test@example.invalid")
    def test_default_off(self):
        with patch.dict(os.environ,{"DELIVERY_MODE":"inbox"}):self.assertFalse(enabled())
    def test_email_attachment(self):
        with patch.dict(os.environ,{"SMTP_TEST_RECIPIENT":"test@example.invalid","SMTP_FROM":"sender@example.invalid"}):
            m=build_message(dict(id=1,kind="booking_invite",body="Synthetic booking"),"BEGIN:VCALENDAR\r\nEND:VCALENDAR")
        self.assertEqual(next(m.iter_attachments()).get_filename(),"salespilot-demo.ics")
    def test_queue_delivery_once(self):
        with patch.dict(os.environ,{"DELIVERY_MODE":"smtp_test"}),patch.object(self.a,"send_test_message") as send:
            with self.a.db() as c:self.a.enqueue(c,None,"management_report","Synthetic report")
            self.a.deliver_pending();self.a.deliver_pending()
            self.assertEqual(send.call_count,1)
    def test_queue_optout(self):
        i=self.create()
        with patch.dict(os.environ,{"DELIVERY_MODE":"smtp_test"}),patch.object(self.a,"send_test_message") as send:
            with self.a.db() as c:self.a.enqueue(c,i,"followup","Synthetic followup")
            self.chat(i,"Do not contact me");self.a.deliver_pending();send.assert_not_called()
    def test_delivery_failure_review(self):
        with patch.dict(os.environ,{"DELIVERY_MODE":"smtp_test"}),patch.object(self.a,"send_test_message",side_effect=TimeoutError):
            with self.a.db() as c:self.a.enqueue(c,None,"management_report","Synthetic report")
            self.a.deliver_pending()
        self.assertEqual(self.call("GET","/api/delivery")[0]["state"],"review")
if __name__=="__main__":unittest.main(verbosity=2)
