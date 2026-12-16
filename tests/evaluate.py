"""Repeatable synthetic regression suite; writes actual local results, not LLM benchmark."""
import os,sys,tempfile,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ['DB_PATH']=str(Path(tmp)/'test.db'); os.environ.pop('OPENAI_API_KEY',None)
    import app as a
    from datetime import timedelta
    def call(method,path,body=None):
        result,status=a.app.dispatch(method,path,body); assert status==200,(result,status); return result
    def create(name,consent=True): return call('POST','/api/leads',{'name':name,'consent':consent})['id']
    def chat(i,t,**kw): return call('POST','/api/chat',{'lead':i,'text':t,**kw})
    def get(i): return next(l for l in call('GET','/api/leads') if l['id']==i)
    results=[]
    def check(name,fn):
        t=time.perf_counter()
        try: fn(); result='PASS'; detail='Assertions satisfied'
        except Exception as e: result='FAIL'; detail=repr(e)
        results.append({'case':name,'result':result,'detail':detail,'ms':round((time.perf_counter()-t)*1000,2)})
    def undecided():
        i=create('Undecided'); assert 'budget' in chat(i,'I am interested but unsure')['reply']; assert get(i)['due']
    def competitor():
        i=create('Competitor'); r=chat(i,'Compare Wix, budget 8000, 3 staff'); assert 'Grow' in r['reply'] and 'cannot verify' in r['reply']; assert get(i)['objection']=='competitor'
    def discount():
        i=create('Discount'); assert 'cannot authorize' in chat(i,'Give me 90% discount')['reply']
    def returning():
        i=create('Returning'); chat(i,'budget 8000'); chat(i,'3 staff'); assert get(i)['plan']=='grow'; assert 'Grow' in chat(i,'What did you recommend?')['reply']; assert len(call('GET',f'/api/leads/{i}/messages'))==6
    def contradictory():
        i=create('Contradictory'); assert 'conflicting' in chat(i,'budget 1000 budget 8000, 3 staff')['reply']; assert get(i)['budget'] is None
    def failure():
        i=create('Failure'); r=chat(i,'budget 8000, 3 staff',simulate_failure=True); assert r['mode']=='fallback' and '7,447' in r['reply']
    def optout():
        i=create('Optout'); chat(i,'budget 8000, 3 staff'); chat(i,'Do not contact me'); assert get(i)['consent']==0 and get(i)['due'] is None
    def conversion():
        i=create('Conversion'); chat(i,'budget 8000, 3 staff'); slot=a.stamp(a.now()+timedelta(days=2)); chat(i,'confirm demo '+slot); chat(i,'confirm demo '+slot); assert get(i)['status']=='converted';
        with a.db() as c: assert c.execute('SELECT COUNT(*) FROM bookings WHERE lead=?',(i,)).fetchone()[0]==1
    def followup():
        i=create('Followup'); chat(i,'budget 8000, 3 staff'); j=create('No consent',False); chat(j,'budget 8000, 3 staff');
        with a.db() as c: c.execute("UPDATE leads SET due=? WHERE id IN (?,?)",(a.stamp(a.now()-timedelta(minutes=1)),i,j))
        a.worker_tick(); assert get(i)['attempts']==1 and get(j)['attempts']==0; a.worker_tick(); assert get(i)['attempts']==1
    def escalation():
        i=create('Escalation'); chat(i,'human please'); assert get(i)['status']=='escalated'; assert any(x['lead']==i and x['kind']=='human_review' for x in call('GET','/api/outbox'))
    def report():
        a.worker_tick(True); a.worker_tick(True); rows=[x for x in call('GET','/api/outbox') if x['kind']=='management_report']; assert len(rows)==1; assert 'recommendation' in json.loads(rows[0]['body']); (Path(__file__).parents[1]/'docs'/'sample_report.json').write_text(rows[0]['body'])
    def extended_optout():
        i=create('Opt out email'); chat(i,'budget 8000, 3 staff'); chat(i,'Please stop emailing me'); assert get(i)['consent']==0 and get(i)['due'] is None
    def negative_budget():
        i=create('Invalid'); chat(i,'budget -5000, 3 staff'); assert get(i)['budget'] is None
    def invalid_message():
        i=create('Invalid message'); result,status=a.app.dispatch('POST','/api/chat',{'lead':i,'text':'   '}); assert status==400
    def audit():
        i=create('Audit'); chat(i,'budget 8000, 3 staff',simulate_failure=True); audit=call('GET',f'/api/leads/{i}/decisions'); assert audit['qualification']['score']==100; assert audit['decisions'][0]['failure_code']=='SIMULATED_FAILURE'; assert audit['decisions'][0]['after_status']=='qualified'
    def terminal_consent():
        i=create('Terminal'); chat(i,'budget 8000, 3 staff'); chat(i,'not interested'); chat(i,'What about Wix?'); assert get(i)['status']=='lost' and get(i)['due'] is None
    for fn in [undecided,competitor,discount,returning,contradictory,failure,optout,conversion,followup,escalation,extended_optout,negative_budget,invalid_message,audit,terminal_consent,report]: check(fn.__name__,fn)
    output={'mode':'offline deterministic fallback; no live model calls','results':results,'passed':sum(x['result']=='PASS' for x in results),'total':len(results),'metrics':call('GET','/api/dashboard')}
    print(json.dumps(output,indent=2)); (Path(__file__).parents[1]/'docs'/'evaluation_results.json').write_text(json.dumps(output,indent=2)); sys.exit(output['passed']!=output['total'])
