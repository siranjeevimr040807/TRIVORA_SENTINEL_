from core.monitor import utcnow

def build_incident(metrics, finding, logs=None, events=None):
    scenarios=metrics.get('scenarios',[])
    return {'created_at':utcnow(),'title':('Combined multi-component failure' if len(scenarios)>1 else (scenarios[0].replace('_',' ').title() if scenarios else 'Operational anomaly')),'severity':finding['severity'],'signals':finding['signals'],'metrics':metrics,'logs':logs or [],'events':events or [],'scenarios':scenarios,'status':'investigating','telemetry_note':metrics.get('telemetry_note')}
