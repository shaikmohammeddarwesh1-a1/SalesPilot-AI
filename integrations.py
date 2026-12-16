"""Calendar interoperability and opt-in SMTP delivery to ONE authorized test inbox."""
import os
import re
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

def calendar_invite(booking):
    """RFC 5545 calendar event. No attendee invitations or provider writes."""
    start=datetime.fromisoformat(booking["slot"].replace("Z","+00:00"))
    if start.tzinfo is None: raise ValueError("Timezone required")
    def fmt(t): return t.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    uid=re.sub(r"[^a-zA-Z0-9_-]","",booking["id"])
    created=datetime.fromisoformat(booking["created"].replace("Z","+00:00"))
    return "\r\n".join(["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//SalesPilot//Synthetic demo//EN",
        "CALSCALE:GREGORIAN","METHOD:PUBLISH","BEGIN:VEVENT","UID:"+uid+"@salespilot.invalid",
        "DTSTAMP:"+fmt(created),"DTSTART:"+fmt(start),"DTEND:"+fmt(start+timedelta(minutes=30)),
        "SUMMARY:SalesPilot sandbox product demo","DESCRIPTION:Synthetic appointment. Not an official Shopify booking.",
        "STATUS:CONFIRMED","END:VEVENT","END:VCALENDAR",""])

def enabled():
    return os.getenv("DELIVERY_MODE","inbox")=="smtp_test"

def build_message(row, invite=None):
    # Recipients cannot come from customer input or model output.
    recipient=os.environ["SMTP_TEST_RECIPIENT"]
    sender=os.environ["SMTP_FROM"]
    if not recipient or not sender or any(c in recipient+sender for c in "\r\n,;"):
        raise ValueError("Configure exactly one authorized test recipient")
    if row["kind"] not in {"followup","management_report","booking_invite"}:
        raise ValueError("Unsupported email kind")
    msg=EmailMessage()
    msg["From"]=sender
    msg["To"]=recipient
    msg["Subject"]="[SalesPilot synthetic test] "+row["kind"].replace("_"," ")
    msg["Message-ID"]="<salespilot-"+str(row["id"])+"@salespilot.invalid>"
    msg.set_content("Synthetic sales demo. No real merchant outreach.\n\n"+row["body"])
    if invite:
        msg.add_attachment(invite.encode(),maintype="text",subtype="calendar",filename="salespilot-demo.ics")
    return msg

def send_test_message(row,invite=None):
    if not enabled(): raise RuntimeError("SMTP test delivery disabled")
    msg=build_message(row,invite)
    host=os.environ["SMTP_HOST"]
    port=int(os.getenv("SMTP_PORT","587"))
    # TLS required. Use SMTP credentials scoped to an authorized test account.
    with smtplib.SMTP(host,port,timeout=10) as smtp:
        smtp.ehlo();smtp.starttls(context=ssl.create_default_context());smtp.ehlo()
        if os.getenv("SMTP_USER"): smtp.login(os.environ["SMTP_USER"],os.environ["SMTP_PASSWORD"])
        refused=smtp.send_message(msg)
        if refused: raise RuntimeError("SMTP recipient refused")
