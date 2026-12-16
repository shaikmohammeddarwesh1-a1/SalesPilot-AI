"""Explicit provider routing; never automatically switch to paid API."""
import os
def provider():
    return os.getenv("AI_PROVIDER","openai").strip().lower()
def credentials():
    selected=provider()
    if selected=="groq":
        return os.getenv("GROQ_API_KEY"),"https://api.groq.com/openai/v1/chat/completions"
    if selected=="openai":
        return os.getenv("OPENAI_API_KEY"),"https://api.openai.com/v1/chat/completions"
    raise ValueError("AI_PROVIDER must be groq or openai")
def configured():
    return bool(credentials()[0])
def model_id():
    if provider()=="groq":
        return os.getenv("AI_MODEL","openai/gpt-oss-20b")
    return os.getenv("AI_MODEL",os.getenv("OPENAI_MODEL","gpt-5.4-mini"))
def token_rates():
    default_in,default_out=("0","0") if provider()=="groq" else ("1.5","9")
    return float(os.getenv("INPUT_PER_M",default_in)),float(os.getenv("OUTPUT_PER_M",default_out))
