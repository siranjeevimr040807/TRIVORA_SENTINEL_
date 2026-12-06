import json, sqlite3
from datetime import datetime
from contextlib import contextmanager
from config import Config

@contextmanager
def _connect():
    path = str(Config.DATABASE_PATH)
    import os
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    try:
        yield conn
        conn.commit()
    finally: conn.close()

def init_db():
    schema = {
      'incidents': '''id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, title TEXT, severity TEXT, status TEXT, payload TEXT''',
      'metrics': '''id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, service_name TEXT, metric_name TEXT, value REAL, unit TEXT, source TEXT, incident_id INTEGER''',
      'metric_snapshots': '''id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, source TEXT, payload TEXT, incident_id INTEGER''',
      'structured_logs': '''id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, service_name TEXT, severity TEXT, message TEXT, trace_or_request_id TEXT, incident_id INTEGER, payload TEXT''',
      'operational_events': '''id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, event_type TEXT, service_name TEXT, incident_id INTEGER, details TEXT''',
      'investigation_results': '''id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id INTEGER, created_at TEXT, provider TEXT, payload TEXT''',
      'remediation_recommendations': '''id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id INTEGER, created_at TEXT, action TEXT, risk TEXT, payload TEXT''',
      'approval_records': '''id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id INTEGER, timestamp TEXT, approver TEXT, decision TEXT, comment TEXT''',
      'recovery_records': '''id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id INTEGER, timestamp TEXT, action TEXT, execution TEXT, verification_status TEXT, before_metrics TEXT, after_metrics TEXT, payload TEXT''',
      'service_registry': '''id INTEGER PRIMARY KEY AUTOINCREMENT, service_name TEXT UNIQUE, service_type TEXT, description TEXT, telemetry_source TEXT, enabled INTEGER DEFAULT 1''',
      'deployment_history': '''id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, service_name TEXT, version TEXT, change_type TEXT, details TEXT, incident_id INTEGER'''
    }
    with _connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS incidents (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, title TEXT, severity TEXT, status TEXT, payload TEXT)''')
        for table, columns in schema.items():
            if table == 'incidents': continue
            c.execute(f'CREATE TABLE IF NOT EXISTS {table} ({columns})')
        for table, cols in {
          'metrics':['timestamp','metric_name','incident_id'], 'structured_logs':['timestamp','severity','incident_id'],
          'operational_events':['timestamp','event_type','incident_id'], 'approval_records':['incident_id','timestamp'],
          'recovery_records':['incident_id','timestamp']}.items():
            for col in cols: c.execute(f'CREATE INDEX IF NOT EXISTS idx_{table}_{col} ON {table}({col})')
        c.execute("INSERT OR IGNORE INTO service_registry(service_name,service_type,description,telemetry_source) VALUES('sentinel-demo','application','Isolated Sentinel demonstration service','simulated')")

def save_incident(item):
    with _connect() as c:
        cur=c.execute('INSERT INTO incidents(created_at,title,severity,status,payload) VALUES(?,?,?,?,?)',(item.get('created_at'),item.get('title'),item.get('severity'),item.get('status'),json.dumps(item)))
        return cur.lastrowid

def list_incidents():
    with _connect() as c: rows=c.execute('SELECT id,payload FROM incidents ORDER BY id DESC').fetchall()
    out=[]
    for r in rows:
        x=json.loads(r['payload']); x['id']=r['id']; out.append(x)
    return out

def get_incident(i):
    with _connect() as c: r=c.execute('SELECT id,payload FROM incidents WHERE id=?',(i,)).fetchone()
    if not r:return None
    x=json.loads(r['payload']);x['id']=r['id'];return x

def update_incident(i, changes):
    with _connect() as c:
        r=c.execute('SELECT payload FROM incidents WHERE id=?',(i,)).fetchone()
        if not r:return False
        p=json.loads(r['payload']);p.update(changes)
        c.execute('UPDATE incidents SET status=?,payload=? WHERE id=?',(p.get('status','unknown'),json.dumps(p),i));return True

def record_snapshot(metrics, incident_id=None):
    with _connect() as c:
        c.execute('INSERT INTO metric_snapshots(timestamp,source,payload,incident_id) VALUES(?,?,?,?)',(metrics['timestamp'],'mixed_real_and_simulated',json.dumps(metrics),incident_id))
        for name, meta in metrics.get('parameters',{}).items():
            c.execute('INSERT INTO metrics(timestamp,service_name,metric_name,value,unit,source,incident_id) VALUES(?,?,?,?,?,?,?)',(metrics['timestamp'],meta.get('service','sentinel-demo'),name,meta.get('value'),meta.get('unit'),meta.get('source'),incident_id))

def record_logs(logs, incident_id=None):
    with _connect() as c:
        for x in logs:
            payload=dict(x); payload['incident_id']=incident_id
            c.execute('INSERT INTO structured_logs(timestamp,service_name,severity,message,trace_or_request_id,incident_id,payload) VALUES(?,?,?,?,?,?,?)',(x['timestamp'],x['service_name'],x['severity'],x['message'],x.get('trace_or_request_id'),incident_id,json.dumps(payload)))

def record_events(events, incident_id=None):
    with _connect() as c:
        for x in events:
            c.execute('INSERT INTO operational_events(timestamp,event_type,service_name,incident_id,details) VALUES(?,?,?,?,?)',(x['timestamp'],x['event_type'],x.get('service_name','sentinel-demo'),incident_id,json.dumps(x.get('details',{}))))

def record_investigation(i, result):
    with _connect() as c:c.execute('INSERT INTO investigation_results(incident_id,created_at,provider,payload) VALUES(?,?,?,?)',(i,result.get('created_at'),result.get('ai_provider'),json.dumps(result)))

def record_recommendation(i, result):
    with _connect() as c:c.execute('INSERT INTO remediation_recommendations(incident_id,created_at,action,risk,payload) VALUES(?,?,?,?,?)',(i,result.get('created_at'),result.get('recommended_action'),result.get('recovery_risk'),json.dumps(result)))

def record_event(event, incident_id=None): record_events([event],incident_id)
def record_deployment(service_name, version, change_type, details, incident_id=None):
    with _connect() as c:c.execute('INSERT INTO deployment_history(timestamp,service_name,version,change_type,details,incident_id) VALUES(?,?,?,?,?,?)',(details.get('timestamp'),service_name,version,change_type,json.dumps(details),incident_id))
def record_approval(i, approver, decision, comment=''):
    from datetime import datetime,timezone
    with _connect() as c:c.execute('INSERT INTO approval_records(incident_id,timestamp,approver,decision,comment) VALUES(?,?,?,?,?)',(i,datetime.now(timezone.utc).isoformat(),approver,decision,comment))
def record_recovery(i, action, execution, verification, before, after, payload):
    from datetime import datetime,timezone
    with _connect() as c:c.execute('INSERT INTO recovery_records(incident_id,timestamp,action,execution,verification_status,before_metrics,after_metrics,payload) VALUES(?,?,?,?,?,?,?,?)',(i,datetime.now(timezone.utc).isoformat(),action,execution,verification,before and json.dumps(before),after and json.dumps(after),json.dumps(payload)))
def list_logs(limit=200, severity=None, service=None):
    q='SELECT payload FROM structured_logs WHERE 1=1'; a=[]
    if severity:q+=' AND severity=?';a.append(severity.upper())
    if service:q+=' AND service_name=?';a.append(service)
    q+=' ORDER BY id DESC LIMIT ?';a.append(limit)
    with _connect() as c: rows=c.execute(q,a).fetchall()
    return [json.loads(r[0]) for r in rows]
def list_events(limit=200):
    with _connect() as c: rows=c.execute('SELECT timestamp,event_type,service_name,incident_id,details FROM operational_events ORDER BY id DESC LIMIT ?',(limit,)).fetchall()
    return [dict(r)|{'details':json.loads(r['details'] or '{}')} for r in rows]
def analytics():
    items=list_incidents(); resolved=[x for x in items if x.get('status') in ('resolved','recovered')]
    return {'incident_count':len(items),'mean_time_to_detect_seconds':0 if items else None,'mean_time_to_recover_seconds':round(sum(max(0,(datetime.fromisoformat(x['recovery_completed_at'])-datetime.fromisoformat(x['created_at'])).total_seconds()) for x in items if x.get('recovery_completed_at'))/len([x for x in items if x.get('recovery_completed_at')]),1) if any(x.get('recovery_completed_at') for x in items) else None,'repeated_incidents':sum(1 for n in {s for x in items for s in x.get('scenarios',[])} if sum(n in x.get('scenarios',[]) for x in items)>1),'active_incidents':sum(x.get('status') not in ('resolved','recovered','rejected') for x in items),'recovery_success_rate':round(100*sum(x.get('verification_status')=='RECOVERED' for x in items)/len([x for x in items if x.get('verification_status')]),1) if any(x.get('verification_status') for x in items) else None,'by_severity':{s:sum(x.get('severity')==s for x in items) for s in ('critical','warning','info')},'by_scenario':{s:sum(s in x.get('scenarios',[]) for x in items) for s in sorted({s for x in items for s in x.get('scenarios',[])})}}
