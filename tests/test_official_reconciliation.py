import json
from datetime import datetime,timezone
from pipeline.reconcile_official_results import reconcile

NOW=datetime(2026,12,15,tzinfo=timezone.utc)
ROW={'game_id':'1','start_time_utc':'2026-12-14T01:00:00Z','home_id':'a','away_id':'b','home_score':80,'away_score':70}

def payload(home=81,away=70,other='b'):
    return {'header':{'id':'1','competitions':[{'status':{'type':{'name':'STATUS_FINAL','completed':True}},'competitors':[{'team':{'id':'a'},'score':str(home)},{'team':{'id':other},'score':str(away)}]}]}}

def test_official_chain_once_and_preserved_original(tmp_path):
    path=tmp_path/'events.jsonl';rows={'NBA':[ROW]}
    health,n=reconcile(rows,path,lambda url:payload(),NOW)
    assert n==1 and health['status']=='success'
    before=path.read_bytes()
    assert reconcile(rows,path,lambda url:payload(),NOW)[1]==0
    assert path.read_bytes()==before
    assert reconcile(rows,path,lambda url:payload(82),NOW)[1]==1
    events=[json.loads(x) for x in path.read_text().splitlines()]
    assert events[1]['original_value']['a']==81
    assert ROW['home_score']==80


def test_winner_change_requires_manual_review(tmp_path):
    path=tmp_path/'events.jsonl'
    assert reconcile({'NBA':[ROW]},path,lambda url:payload(60),NOW)[1]==1
    event=json.loads(path.read_text())
    assert event['review_status']=='manual_review_required'
    assert reconcile({'NBA':[ROW]},path,lambda url:payload(60),NOW)[1]==0


def test_opponent_conflict_not_corrected(tmp_path):
    path=tmp_path/'events.jsonl'
    health,n=reconcile({'NBA':[ROW]},path,lambda url:payload(other='c'),NOW)
    assert n==0 and health['issues'][0]['state']=='identity_review'
    assert not path.exists()
