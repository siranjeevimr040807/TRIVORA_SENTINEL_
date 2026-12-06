from core.monitor import utcnow

def make_events(scenarios, incident_id=None):
    events=[]
    if scenarios:
      events.append({'timestamp':utcnow(),'event_type':'health_check_failed','service_name':'sentinel-demo','incident_id':incident_id,'details':{'scenarios':scenarios,'state':'unhealthy'}})
      events.append({'timestamp':utcnow(),'event_type':'anomaly_detected','service_name':'sentinel-demo','incident_id':incident_id,'details':{'scenarios':scenarios}})
    if 'bad_deployment' in scenarios:
      events.append({'timestamp':utcnow(),'event_type':'deployment_or_config_changed','service_name':'sentinel-demo','incident_id':incident_id,'details':{'version':'v1.1.0-demo','change':'simulated deployment'}})
    return events
