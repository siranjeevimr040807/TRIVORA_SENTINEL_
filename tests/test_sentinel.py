import pytest
from app import app
from database import db

SCENARIOS=['cpu_saturation','ram_exhaustion','disk_exhaustion','network_degradation','api_latency_spike','http_500_surge','http_404_surge','db_connection_exhaustion','slow_db_queries','health_check_failure','container_crash_loop','bad_deployment','traffic_spike','combined_failure']

@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr('config.Config.DATABASE_PATH',str(tmp_path/'test.db'))
    db.init_db();app.config['TESTING']=True
    with app.test_client() as c:yield c

def test_dashboard_and_health(client):
    assert client.get('/').status_code==200
    data=client.get('/api/health').get_json()
    assert data['status']=='healthy' and len(data['metrics']['parameters'])==12

def test_all_scenarios_create_incidents(client):
    for scenario in SCENARIOS:
        r=client.post('/api/demo/failure',json={'scenarios':[scenario]})
        assert r.status_code==201,(scenario,r.get_json())
        d=r.get_json();assert d['scenarios']==[scenario]
        assert d['root_cause'] and d['recommended_action'] and d['requires_approval'] is True

def test_combined_failure_has_multiple_hypotheses(client):
    d=client.post('/api/demo/failure',json={'scenarios':['combined_failure']}).get_json()
    assert len(d['alternative_hypotheses'])>=2

def test_unknown_scenario_rejected(client):
    assert client.post('/api/demo/failure',json={'scenarios':['not-real']}).status_code==400

def test_approval_required_and_rejection_does_not_recover(client):
    d=client.post('/api/demo/failure',json={'scenarios':['cpu_saturation']}).get_json()
    assert client.post(f"/api/incidents/{d['id']}/recover",json={'approved':False}).status_code==403
    r=client.post(f"/api/incidents/{d['id']}/reject",json={'approver':'operator'})
    assert r.status_code==200 and r.get_json()['status']=='rejected'

def test_approved_demo_recovery_and_audit(client):
    d=client.post('/api/demo/failure',json={'scenarios':['api_latency_spike']}).get_json()
    r=client.post(f"/api/incidents/{d['id']}/approve",json={'approver':'tester'})
    assert r.status_code==200 and r.get_json()['verification_status'] in ('RECOVERED','PARTIALLY_RECOVERED','RECOVERY_FAILED')
    assert client.get('/api/events').status_code==200
    assert any(x['event_type']=='recovery_triggered' for x in client.get('/api/events').get_json())

def test_structured_log_ingestion(client):
    r=client.post('/api/logs/ingest',json={'logs':[{'service_name':'checkout','severity':'ERROR','message':'test exception','trace_or_request_id':'abc-1'}]})
    assert r.status_code==201 and r.get_json()['accepted']==1
    assert client.get('/api/logs?severity=ERROR&service=checkout').get_json()[0]['trace_or_request_id']=='abc-1'

def test_external_provider_failure_falls_back(monkeypatch):
    from core import ai_engine
    monkeypatch.setattr('config.Config.ADAPTION_API_KEY','demo-key')
    monkeypatch.setattr('config.Config.ADAPTION_API_URL','https://invalid.local')
    monkeypatch.setattr('config.Config.ADAPTION_MODEL','demo')
    monkeypatch.setattr(ai_engine.requests,'post',lambda *a,**k:(_ for _ in ()).throw(TimeoutError()))
    result=ai_engine.investigate({'metrics':{},'logs':[],'events':[],'scenarios':[],'severity':'info'})
    assert 'failed' in result['ai_provider'] and result['root_cause']
