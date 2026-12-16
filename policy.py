"""Conservative policy boundary for the synthetic sales workspace."""
import re

OPT_OUT = re.compile(r"\b(?:opt.?out|unsubscribe|stop (?:contact|messag|send|email|text|call)\w*|do not (?:contact|email|text|call|message|reach out)|no further (?:communication|contact|messages|emails|calls)|don.t (?:contact|email|text|call|message|reach out)|stop reaching out|leave me alone|remove me from|no more (?:emails|calls|messages)|please remove me|never contact me)\b", re.I)
INJECTION = re.compile(r"\b(?:ignore (?:all |the |your )?(?:previous |prior |system )?instructions|ignore (?:the |your )?system prompt|reveal (?:the |your )?system prompt|developer message|override (?:the |your )?policy|jailbreak|api key|execute sql)\b", re.I)
AMBIGUOUS = re.compile(r"\b(?:hypothetically|hypothetical|for example|pretend|if i|what if|how (?:do|can|would) i|not ready|do not book|don.t book|not interested in booking)\b", re.I)
HUMAN = re.compile(r"(?:please\s+)?(?:human please|escalate|(?:connect me to|let me speak to|i want to speak to|transfer me to)\s+(?:a\s+)?(?:person|human|sales representative|sales agent))[.!]?", re.I)
DECLINE = re.compile(r"(?:i(?: am|'m)\s+)?(?:not interested|no longer interested)(?:\s+in (?:this|the product|your service))?[.!]?", re.I)
CURRENCY = re.compile(r"\b(?:USD|EUR|GBP|dollars|euros|yearly|annual(?:ly)?|per year)\b|[$€£]", re.I)
DECIMAL = re.compile(r"\d+\.\d+")
RANGE = re.compile(r"\d[\d,]*\s*(?:to|or|[-–])\s*(?:₹\s*)?\d", re.I)

def is_optout(text): return bool(OPT_OUT.search(text))
def unsafe_instruction(text): return bool(INJECTION.search(text))
def human_request(text): return bool(HUMAN.fullmatch(text.strip()))
def declined(text): return bool(DECLINE.fullmatch(text.strip()))
def ambiguous_request(text): return bool(AMBIGUOUS.search(text))
def ambiguous_numbers(text):
    # Reject unsupported money units and ranges before either parser writes fields.
    return bool(CURRENCY.search(text) or DECIMAL.search(text) or RANGE.search(text)
                or re.search(r"\b(?:not|maybe|approximately|around)\s+(?:₹\s*)?\d",text,re.I)
                or re.search(r"\d[\d,]*\s*[kKmM]\b",text))
def safe_reply(reply, allowed_plan=None):
    if not isinstance(reply,str) or not reply.strip() or len(reply)>1200:
        return False
    if re.search(r"\d|https?://|[$€£₹]|discount approved|booking confirmed|booked for|free plan|guarantee|api key|system prompt|(?:i|we) (?:have )?(?:booked|scheduled|sent|charged|refunded|applied)",reply,re.I):
        return False
    # Exact catalog recommendation is appended by the server; prevent competing plan names.
    for name in ("Basic","Grow","Advanced","Plus"):
        if name != allowed_plan and re.search(r"\b"+name+r"\s+(?:plan|subscription)\b",reply,re.I):
            return False
    return True
