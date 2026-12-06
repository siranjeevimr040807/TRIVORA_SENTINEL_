"""Evidence-first deterministic SRE analysis with optional LLM augmentation."""
import json
from collections import Counter
from datetime import datetime, timezone
import requests
from config import Config

def _hypothesis(name, confidence, evidence, remediation, risk='medium'):
    return {'cause':name,'confidence':confidence,'supporting_evidence':evidence,'remediation':remediation,'risk':risk}

def local_investigate(incident):
    m=incident.get('metrics',{}); logs=incident.get('logs',[]); events=incident.get('events',[]); sc=set(incident.get('scenarios') or m.get('scenarios',[])); h=[]
    triggers={
      'cpu_saturation':m.get('cpu_percent',0)>=85,'ram_exhaustion':m.get('memory_percent',0)>=90,
      'disk_exhaustion':m.get('disk_percent',0)>=90,'network_degradation':'network_degradation' in sc,
      'api_latency_spike':m.get('latency_ms',0)>=1000,'http_500_surge':m.get('http_5xx_rate',0)>=.1,
      'http_404_surge':m.get('http_4xx_rate',0)>=.1,'db_connection_exhaustion':m.get('db_active_connections',0)>=m.get('db_pool_size',1),
      'slow_db_queries':m.get('db_query_latency_ms',0)>=500,'health_check_failure':m.get('service_availability',100)<100,
      'container_crash_loop':m.get('container_health')!='healthy' or m.get('container_restart_count',0)>=3,
      'bad_deployment':'bad_deployment' in sc,'traffic_spike':m.get('request_rate',0)>=100}
    def add(key,name,conf,ev,action,risk='medium'):
        if key in sc or triggers.get(key,False): h.append(_hypothesis(name,conf,ev,action,risk))
    add('cpu_saturation','CPU saturation or excessive application workload','high' if m.get('cpu_percent',0)>=95 else 'medium',[f"Host CPU utilization is {m.get('cpu_percent')}%"], 'Inspect CPU-intensive processes and request workload; in this isolated demo, reduce simulated load or evaluate controlled horizontal scaling.')
    add('ram_exhaustion','Memory pressure or possible memory leak','high',[f"Host RAM utilization is {m.get('memory_percent')}%"], 'Inspect memory-heavy processes and growth over time; review application memory limits and suspected leaks before changing limits.')
    add('disk_exhaustion','Filesystem capacity exhaustion','high',[f"Host disk utilization is {m.get('disk_percent')}%"], 'Identify large files and log retention candidates; approve cleanup only after confirming ownership and retention requirements.','high')
    add('network_degradation','Network path degradation or upstream connectivity issue','medium',[f"Network counters: RX {m.get('network_bytes_received')} bytes; TX {m.get('network_bytes_sent')} bytes",f"Observed simulated API latency is {m.get('latency_ms')} ms"], 'Inspect interface errors, packet loss and upstream dependencies; validate timeout and retry behaviour.')
    add('api_latency_spike','Application request-path latency regression','high',[f"API latency is {m.get('latency_ms')} ms"], 'Trace slow endpoints and dependency spans; compare latency by route and inspect worker saturation.')
    add('http_500_surge','Application exception or server-side regression','high',[f"HTTP 5xx rate is {m.get('http_5xx_rate',0)*100:.1f}%"], 'Inspect exception traces and affected endpoints; compare error onset with release/configuration changes.')
    add('http_404_surge','Route mismatch, client request issue, or missing resource','medium',[f"HTTP 4xx rate is {m.get('http_4xx_rate',0)*100:.1f}%"], 'Group 404s by route and caller; verify route registration and client URL changes rather than restarting the service.')
    add('db_connection_exhaustion','Database connection pool exhaustion','high',[f"Active DB connections {m.get('db_active_connections')} / {m.get('db_pool_size')}",f"DB query latency is {m.get('db_query_latency_ms')} ms"], 'Inspect connection checkout duration and leaked sessions; identify long transactions before cautiously adjusting pool limits.')
    add('slow_db_queries','Slow database queries or database contention','high',[f"Database query latency is {m.get('db_query_latency_ms')} ms"], 'Identify slow query fingerprints, inspect query plans and lock waits; optimize the query before increasing connection limits.')
    add('health_check_failure','Service health-check failure or unavailable dependency','high',[f"Service availability is {m.get('service_availability')}%"], 'Inspect health endpoint response and dependency checks; restore the failing dependency or roll back the isolated simulated service state.')
    add('container_crash_loop','Container instability, possibly resource-limit or startup failure','high',[f"Container state is {m.get('container_health')}",f"Restart count is {m.get('container_restart_count')}"], 'Review termination reason, startup logs and memory/CPU limits; do not repeatedly restart without addressing the exit cause.')
    add('bad_deployment','Recent deployment or configuration regression','high',[f"Deployment version is {m.get('deploy_version')}", 'A deployment_or_config_changed event is present' if any(e.get('event_type')=='deployment_or_config_changed' for e in events) else 'Simulated deployment scenario active'], 'Compare release/configuration diff and error onset; recommend a reviewed rollback simulation if the change is implicated.')
    add('traffic_spike','Unexpected traffic surge causing capacity pressure','medium',[f"Request rate is {m.get('request_rate')} requests/second",f"CPU is {m.get('cpu_percent')}%"], 'Validate traffic source and endpoint distribution; apply rate limiting or controlled scaling only after capacity review.')
    if 'combined_failure' in sc and not h:
        h.append(_hypothesis('Multiple interacting component failures','medium',['Several metrics are abnormal simultaneously'],'Separate primary and downstream symptoms using timestamps and dependency traces.'))
    # Add cross-signal hypotheses even when not directly selected.
    if m.get('db_active_connections',0)>=m.get('db_pool_size',1) and not any('connection pool' in x['cause'].lower() for x in h):
        h.append(_hypothesis('Database connection pool saturation','medium',[f"Connections {m.get('db_active_connections')}/{m.get('db_pool_size')}"],'Inspect connection lifecycle and long-running transactions.'))
    if m.get('cpu_percent',0)>=90 and m.get('latency_ms',0)>=1000 and not any('CPU' in x['cause'] for x in h):
        h.append(_hypothesis('CPU saturation contributing to request latency','medium',[f"CPU {m.get('cpu_percent')}%; latency {m.get('latency_ms')} ms"],'Profile hot processes and correlate request load with CPU scheduling.'))
    h.sort(key=lambda x:({'high':3,'medium':2,'low':1}.get(x['confidence'],0),len(x['supporting_evidence'])),reverse=True)
    primary=h[0] if h else _hypothesis('No specific failure signature identified','low',['No configured threshold was breached; current evidence is insufficient'],'Collect additional traces and compare against a baseline.','low')
    contradictions=[]
    if any('database' in x['cause'].lower() for x in h) and m.get('db_query_latency_ms',0)<100: contradictions.append('Database query latency is currently normal; connection contention is not established by latency alone.')
    if any('deployment' in x['cause'].lower() for x in h) and not any(e.get('event_type')=='deployment_or_config_changed' for e in events):contradictions.append('No deployment/configuration event was captured in the incident evidence.')
    all_evidence=[e for x in h for e in x['supporting_evidence']]
    repeated=Counter((x.get('service_name'),x.get('message')) for x in logs if x.get('severity') in ('ERROR','CRITICAL'))
    log_patterns=[{'service_name':k[0],'message':k[1],'count':v} for k,v in repeated.items() if v>1]
    trace_groups={}
    for item in logs:
        trace=item.get('trace_or_request_id')
        if trace:trace_groups.setdefault(trace,[]).append(item.get('message'))
    remediation={'recommended_action':primary['remediation'],'expected_outcome':'Relevant abnormal signals should return within their configured thresholds.','recovery_risk':primary['risk'],'requires_approval':True,'verification_criteria':['CPU and RAM are below critical thresholds where implicated','API latency and HTTP error rate return below thresholds','Database latency and connection usage normalize where implicated','Service health check reports healthy','Container is healthy and restart count stops increasing']}
    return {'created_at':datetime.now(timezone.utc).isoformat(),'ai_provider':'local_evidence_engine','incident_summary':incident.get('title','Operational incident'),'severity':incident.get('severity','unknown'),'root_cause':primary['cause'],'primary_hypothesis':primary,'alternative_hypotheses':h[1:],'supporting_evidence':all_evidence,'contradictory_evidence':contradictions,'correlated_metrics':m,'relevant_logs':logs,'log_patterns':log_patterns,'trace_correlations':trace_groups,'relevant_events':events,'confidence':primary['confidence'],'impact_assessment':f"Observed service availability {m.get('service_availability')}%, API latency {m.get('latency_ms')} ms, HTTP error rate {m.get('error_rate',0)*100:.1f}%. Impact is inferred from simulated application telemetry and host measurements are labelled separately.",'recommended_action':remediation['recommended_action'],'remediation':remediation,'recovery_risk':remediation['recovery_risk'],'requires_approval':True,'verification_criteria':remediation['verification_criteria'],'observations':['Metric values are observations from the stated telemetry source.'],'hypotheses':[x['cause'] for x in h],'unknowns':['Causal direction cannot be confirmed from a single snapshot.','No distributed trace spans or production dependency telemetry are connected.']}

def investigate(incident):
    local=local_investigate(incident)
    if Config.AI_PROVIDER.lower()!='adaption' or not Config.ADAPTION_API_KEY or not Config.ADAPTION_API_URL or not Config.ADAPTION_MODEL:
        local['ai_provider']='local_evidence_engine (external provider not configured)';return local
    prompt={'task':'Review this SRE incident analysis. Return JSON with concise fields: review, additional_hypotheses, cautions. Do not replace observations, invent evidence, claim causality, or recommend executing actions.','local_analysis':local,'incident':incident}
    try:
        r=requests.post(Config.ADAPTION_API_URL,headers={'Authorization':f'Bearer {Config.ADAPTION_API_KEY}','Content-Type':'application/json'},json={'model':Config.ADAPTION_MODEL,'input':json.dumps(prompt),'max_output_tokens':700,'store':False},timeout=Config.REQUEST_TIMEOUT)
        r.raise_for_status(); data=r.json(); txt=data.get('output_text','')
        if not txt:
            txt='\n'.join(c.get('text','') for item in data.get('output',[]) if item.get('type')=='message' for c in item.get('content',[]) if c.get('type')=='output_text')
        if not txt.strip():raise ValueError('No text in provider response')
        local['external_ai_review']=txt[:6000];local['ai_provider']='local_evidence_engine + Adaption Labs review'
    except Exception as exc:
        local['ai_provider']=f"local_evidence_engine (external provider failed: {type(exc).__name__})"
        local['external_ai_error']=type(exc).__name__
    return local
