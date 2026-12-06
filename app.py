from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
load_dotenv()
from config import Config
from database.db import (init_db, save_incident, list_incidents, get_incident, update_incident,
 record_snapshot, record_logs, record_events, record_investigation, record_recommendation,
 record_event, record_approval, record_recovery, record_deployment, list_logs, list_events, analytics)
from core.monitor import (get_metrics, get_service_state, set_service_state, inject_scenarios,
 reset_simulation, active_scenarios, SCENARIOS, utcnow)
from core.anomaly import detect_anomaly
from core.ai_engine import investigate
from core.structured_logging import make_logs
from core.events import make_events
from core.recovery import execute_recovery
from core.verification import verify_recovery
from core.incident_manager import build_incident

app=Flask(__name__);app.config.from_object(Config);init_db()

@app.get('/')
def dashboard(): return render_template('index.html')
@app.get('/api/health')
def health():
    m=get_metrics();record_snapshot(m)
    return jsonify({'status':get_service_state(),'metrics':m,'telemetry_note':m['telemetry_note']})
@app.get('/api/metrics')
def metrics():
    m=get_metrics();record_snapshot(m);return jsonify(m)
@app.get('/api/scenarios')
def scenarios():return jsonify({'scenarios':SCENARIOS})
@app.get('/api/incidents')
def incidents():return jsonify(list_incidents())
@app.get('/api/logs')
def logs():return jsonify(list_logs(limit=min(int(request.args.get('limit',200)),500),severity=request.args.get('severity'),service=request.args.get('service')))
@app.get('/api/events')
def events():return jsonify(list_events())

@app.post('/api/logs/ingest')
def ingest_logs():
    body=request.get_json(silent=True) or {}; batch=body if isinstance(body,list) else body.get('logs',[])
    if not isinstance(batch,list) or not batch:return jsonify({'error':'Provide logs as an array or {logs: [...]}.'}),400
    normalized=[]
    for item in batch:
        if not isinstance(item,dict):return jsonify({'error':'Each log must be an object.'}),400
        level=str(item.get('severity',item.get('level','INFO'))).upper()
        if level not in ('INFO','WARN','ERROR','CRITICAL'):return jsonify({'error':f'Unsupported severity: {level}'}),400
        if not item.get('message') or not item.get('service_name'):return jsonify({'error':'service_name and message are required.'}),400
        timestamp=str(item.get('timestamp') or utcnow())
        from datetime import datetime
        try:datetime.fromisoformat(timestamp.replace('Z','+00:00'))
        except ValueError:return jsonify({'error':f'Invalid ISO-8601 timestamp: {timestamp}'}),400
        normalized.append({'timestamp':timestamp,'service_name':str(item['service_name'])[:120],'severity':level,'level':level,'message':str(item['message'])[:4000],'trace_or_request_id':item.get('trace_or_request_id')})
    record_logs(normalized);return jsonify({'accepted':len(normalized),'logs':normalized}),201
@app.get('/api/analytics')
def get_analytics():return jsonify(analytics())

@app.post('/api/demo/failure')
def inject_failure():
    if not Config.DEMO_MODE:return jsonify({'error':'Simulation endpoints are disabled; set DEMO_MODE=true.'}),403
    body=request.get_json(silent=True) or {}; scenarios=body.get('scenarios')
    if scenarios is None: scenarios=['cpu_saturation','api_latency_spike','http_500_surge']
    if isinstance(scenarios,str):scenarios=[scenarios]
    if not isinstance(scenarios,list) or not scenarios:return jsonify({'error':'Provide a non-empty scenarios array.'}),400
    try:inject_scenarios(scenarios)
    except ValueError as e:return jsonify({'error':str(e),'available_scenarios':SCENARIOS}),400
    m=get_metrics(); finding=detect_anomaly(m); logs_data=make_logs(m,scenarios); events_data=make_events(scenarios)
    incident=build_incident(m,finding,logs_data,events_data); diagnosis=investigate(incident);incident.update(diagnosis)
    incident['status']='awaiting_approval';incident['workflow']=['DETECTION','INVESTIGATION','ROOT_CAUSE_ANALYSIS','REMEDIATION_RECOMMENDATION','APPROVAL_REQUESTED']
    iid=save_incident(incident);incident['id']=iid
    record_snapshot(m,iid);record_logs(logs_data,iid);record_events(events_data,iid);
    if 'bad_deployment' in scenarios:record_deployment('sentinel-demo',m.get('deploy_version'),'deployment',{'timestamp':utcnow(),'version':m.get('deploy_version'),'change':'simulated bad deployment'},iid)
    record_event({'timestamp':utcnow(),'event_type':'approval_requested','service_name':'sentinel-demo','details':{'action':incident.get('recommended_action')}},iid)
    record_investigation(iid,diagnosis);record_recommendation(iid,diagnosis)
    return jsonify(incident),201

@app.post('/api/incidents/<int:incident_id>/approve')
def approve(incident_id):
    incident=get_incident(incident_id)
    if not incident:return jsonify({'error':'Incident not found'}),404
    if incident.get('status') not in ('awaiting_approval','investigating'):return jsonify({'error':'Incident is not awaiting approval'}),409
    body=request.get_json(silent=True) or {};approver=str(body.get('approver') or 'demo-operator')[:100]
    record_approval(incident_id,approver,'approved',str(body.get('comment',''))[:500])
    record_event({'timestamp':utcnow(),'event_type':'approval_decided','service_name':'sentinel-demo','details':{'decision':'approved','approver':approver}},incident_id)
    before=incident.get('metrics') or get_metrics()
    record_event({'timestamp':utcnow(),'event_type':'recovery_triggered','service_name':'sentinel-demo','details':{'action':incident.get('recommended_action')}},incident_id)
    result=execute_recovery(incident);after=get_metrics();verification=verify_recovery(before,after);result.update(verification)
    status='resolved' if verification['recovered'] else ('partially_recovered' if verification['verification_status']=='PARTIALLY_RECOVERED' else 'recovery_failed')
    result.update({'status':status,'approver':approver,'workflow':incident.get('workflow',[])+['HUMAN_APPROVED','RECOVERY_EXECUTION','HEALTH_VERIFICATION',verification['verification_status']],'recovery_completed_at':utcnow()})
    update_incident(incident_id,result);record_snapshot(after,incident_id);record_recovery(incident_id,result['action'],result['execution'],verification['verification_status'],before,after,result)
    record_event({'timestamp':utcnow(),'event_type':'recovery_completed' if verification['recovered'] else 'recovery_failed','service_name':'sentinel-demo','details':{'verification_status':verification['verification_status']}},incident_id)
    if verification['recovered']:record_event({'timestamp':utcnow(),'event_type':'health_check_recovered','service_name':'sentinel-demo','details':{'status':'healthy'}},incident_id)
    return jsonify(result)

@app.post('/api/incidents/<int:incident_id>/reject')
def reject(incident_id):
    incident=get_incident(incident_id)
    if not incident:return jsonify({'error':'Incident not found'}),404
    if incident.get('status') not in ('awaiting_approval','investigating'):return jsonify({'error':'Incident is not awaiting a decision'}),409
    body=request.get_json(silent=True) or {};approver=str(body.get('approver') or 'demo-operator')[:100]
    record_approval(incident_id,approver,'rejected',str(body.get('comment',''))[:500])
    record_event({'timestamp':utcnow(),'event_type':'approval_decided','service_name':'sentinel-demo','details':{'decision':'rejected','approver':approver}},incident_id)
    update_incident(incident_id,{'status':'rejected','approval_decision':'rejected','approver':approver,'workflow':incident.get('workflow',[])+['HUMAN_REJECTED']})
    return jsonify({'status':'rejected','message':'Recovery was not executed.'})

@app.post('/api/incidents/<int:incident_id>/recover')
def recover_legacy(incident_id):
    body=request.get_json(silent=True) or {}
    if body.get('approved') is not True:return jsonify({'error':'Explicit approval is required'}),403
    body.setdefault('approver','demo-operator')
    # Keep the original endpoint compatible while enforcing the same approval workflow.
    return approve(incident_id)

@app.post('/api/demo/reset')
def reset_demo():
    if not Config.DEMO_MODE:return jsonify({'error':'Simulation endpoints are disabled'}),403
    reset_simulation();m=get_metrics();record_event({'timestamp':utcnow(),'event_type':'health_check_recovered','service_name':'sentinel-demo','details':{'status':'healthy','reason':'simulation reset'}})
    return jsonify({'status':'healthy','metrics':m,'message':'Simulation reset. Real host telemetry remains unchanged.'})

@app.errorhandler(500)
def internal_error(_):return jsonify({'error':'Internal Sentinel error. Check server logs.'}),500

if __name__=='__main__':app.run(host='127.0.0.1',port=5000,debug=False)
