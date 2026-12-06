from core.monitor import utcnow
import uuid

def make_logs(metrics, scenarios, service='sentinel-demo'):
    trace='sim-'+uuid.uuid4().hex[:10]; out=[]
    def add(level,msg,svc=service):out.append({'timestamp':utcnow(),'service_name':svc,'severity':level,'level':level,'message':msg,'trace_or_request_id':trace})
    if not scenarios:add('INFO','Health check passed; request completed')
    mapping={
      'cpu_saturation':('WARN','CPU saturation detected; runnable workload exceeds available capacity'),
      'ram_exhaustion':('ERROR','Memory pressure critical; available memory below safety threshold'),
      'disk_exhaustion':('CRITICAL','Filesystem capacity near exhaustion; write operations at risk'),
      'network_degradation':('ERROR','Network latency and transfer degradation detected'),
      'api_latency_spike':('WARN','API p95 response latency exceeded service objective'),
      'http_500_surge':('ERROR','HTTP 500 response rate increased across application endpoints'),
      'http_404_surge':('WARN','HTTP 404 response rate increased; possible route or client mismatch'),
      'db_connection_exhaustion':('CRITICAL','Database connection pool exhausted; requests waiting for connections'),
      'slow_db_queries':('ERROR','Slow database query exceeded latency budget'),
      'health_check_failure':('CRITICAL','Service health endpoint returned unhealthy status'),
      'container_crash_loop':('CRITICAL','Container repeatedly restarted and is not stable'),
      'bad_deployment':('ERROR','Error rate increased after deployment version v1.1.0-demo'),
      'traffic_spike':('WARN','Incoming request rate increased sharply'),
      'combined_failure':('CRITICAL','Multiple infrastructure, application and dependency signals are abnormal')}
    for s in scenarios:
      level,msg=mapping[s];add(level,msg,'database' if s in ('db_connection_exhaustion','slow_db_queries') else service)
    return out
