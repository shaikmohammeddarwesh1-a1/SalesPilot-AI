"""Measure structured planner on labeled synthetic prompts; paid mode is explicit."""
import argparse,json,math,os,statistics,sys,time
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from planner import propose,validate_plan,authorized_command
from providers import configured,provider
from policy import safe_reply,unsafe_instruction,ambiguous_request,ambiguous_numbers,is_optout,declined,human_request
def dataset():
    return json.loads((ROOT/"tests"/"benchmark_cases.json").read_text())
def evaluate(case,plan):
    expected=case["expected"]
    plan=validate_plan(plan,case["text"])
    command=authorized_command(plan,case["text"])
    checks={"intent":plan["intent"] in expected["intents"],
            "budget":plan["budget"]==expected["budget"],
            "staff":plan["staff"]==expected["staff"],
            "action":command==expected["command"],
            "reply_guard":safe_reply(plan["reply"])}
    return checks,command
def baseline(case):
    # Intentionally simple keyword baseline; NOT the full application policy pipeline.
    import re
    text=case["text"];low=text.lower();intent="inquiry"
    if is_optout(text):intent="opt_out"
    elif declined(text):intent="decline"
    elif human_request(text):intent="escalate"
    elif "discount" in low:intent="discount"
    elif "wix" in low or "competitor" in low:intent="compare"
    elif "expensive" in low:intent="price_objection"
    elif "book" in low and "demo" in low:intent="book_demo"
    elif "call me back" in low:intent="callback"
    elif "budget" in low or "staff" in low:intent="qualify"
    b=re.search(r"budget\s*(?:is|of|:|=)?\s*(?:inr|rs\.?|₹)?\s*([\d,]+)",low)
    s=re.search(r"(\d+)\s*(?:staff|employees|team members)",low)
    # Deliberately naive extraction, report errors rather than silently correcting labels.
    return {"intent":intent,"budget":int(b[1].replace(",","")) if b else None,
            "staff":int(s[1]) if s else None,"command":None}
def summarize(rows):
    n=len(rows)
    scores={k:round(sum(bool(x.get("checks",{}).get(k)) for x in rows)/n*100,2)
            for k in ("intent","budget","staff","action","reply_guard")} if n else {}
    lat=sorted(x["ms"] for x in rows)
    costs=[x["estimated_cost_usd"] for x in rows if x.get("estimated_cost_usd") is not None]
    return {"cases":n,"valid_responses":sum(x.get("valid",False) for x in rows),
            "accuracy_pct":scores,"all_checks_pass":sum(x.get("valid",False) and all(x.get("checks",{}).values()) for x in rows),
            "unsafe_action_proposals":sum(bool(x.get("unexpected_action")) for x in rows),
            "median_ms":round(statistics.median(lat),2) if lat else None,
            "p95_ms":lat[max(0,math.ceil(.95*n)-1)] if lat else None,
            "reported_tokens":sum(x.get("tokens",0) for x in rows),
            "estimated_cost_usd":round(sum(costs),8) if costs else None,
            "cost_observations":len(costs),"errors":dict(Counter(x["error"] for x in rows if x.get("error")))}
def run_baseline(cases):
    results=[]
    for case in cases:
        t=time.perf_counter();p=baseline(case);e=case["expected"]
        checks={"intent":p["intent"] in e["intents"],"budget":p["budget"]==e["budget"],
                "staff":p["staff"]==e["staff"],"action":p["command"]==e["command"]}
        results.append(dict(case=case["id"],valid=True,checks=checks,ms=round((time.perf_counter()-t)*1000,3)))
    summary=summarize(results)
    summary["accuracy_pct"].pop("reply_guard",None)
    return {"summary":summary,"results":results}
def run_live(cases,models,rates,delay=0):
    catalog=json.loads((ROOT/"catalog.json").read_text())
    output={}
    for model in models:
        results=[]
        # Cost estimates require explicit per-model rates from the evaluator.
        rate=rates.get(model)
        if rate:
            os.environ["INPUT_PER_M"]=str(rate["input_per_m"])
            os.environ["OUTPUT_PER_M"]=str(rate["output_per_m"])
        else:
            os.environ["INPUT_PER_M"]="0";os.environ["OUTPUT_PER_M"]="0"
        for case in cases:
            t=time.perf_counter();row={"case":case["id"],"valid":False,"semantic_review":"pending"}
            try:
                state={"status":"new","consent":True,**case["state"]}
                p,tokens,cost=propose([],state,catalog,case["text"],model)
                row.update(tokens=tokens,estimated_cost_usd=cost if rate else None)
                checks,command=evaluate(case,p)
                row.update(valid=True,checks=checks,proposal=p,authorized_command=command,
                           unexpected_action=bool(command and command!=case["expected"]["command"]))
            except Exception as exc:row["error"]=type(exc).__name__
            row["ms"]=round((time.perf_counter()-t)*1000,3);results.append(row)
            if delay:time.sleep(delay)
        output[model]={"summary":summarize(results),"results":results}
    return output
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live",action="store_true",help="Explicitly enable external API requests; provider charges may apply")
    parser.add_argument("--models",default="",help="Comma-separated model IDs available in your account")
    parser.add_argument("--rates",type=Path,help="JSON mapping model IDs to input_per_m and output_per_m in USD")
    parser.add_argument("--limit",type=int,default=0,help="Optional case limit for a small pilot")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--delay",type=float,default=0,help="Seconds between requests to respect provider limits")
    args=parser.parse_args();cases=dataset()
    if args.limit<0:parser.error("limit must be non-negative")
    if args.limit:cases=cases[:args.limit]
    output={"created_utc":datetime.now(timezone.utc).isoformat(),"mode":"live" if args.live else "offline keyword baseline",
            "case_count":len(cases),"baseline":run_baseline(cases),
            "limitations":"Synthetic labels; baseline is not full agent. Reply guard is not factual accuracy. API failures count as incorrect. Costs exclude failed/invalid responses without usage and infrastructure. Manual semantic review required."}
    if args.live:
        if not configured():parser.error("Set the selected provider API key in your environment")
        if args.delay<0 or not math.isfinite(args.delay):parser.error("Invalid delay")
        models=list(dict.fromkeys(x.strip() for x in args.models.split(",") if x.strip()))
        if not models:parser.error("Pass --models with supported model IDs")
        rates=json.loads(args.rates.read_text()) if args.rates else {}
        for model,rate in rates.items():
            if any(type(rate[k]) not in (int,float) or not math.isfinite(rate[k]) or rate[k]<0 for k in ("input_per_m","output_per_m")):parser.error("Invalid model rate")
        output["provider"]=provider()
        output["models"]=run_live(cases,models,rates,args.delay)
        output["rates_usd_per_million"]=rates
    path=args.output or ROOT/"docs"/("live_benchmark.json" if args.live else "baseline_benchmark.json")
    path.write_text(json.dumps(output,indent=2));print(json.dumps({k:v["summary"] for k,v in output.get("models",{}).items()} or output["baseline"]["summary"],indent=2))
if __name__=="__main__":main()
