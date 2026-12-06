"""Telemetry adapter: host metrics are real; app/DB/container values are simulated."""
import time, uuid
from datetime import datetime, timezone
import psutil

SCENARIOS=['cpu_saturation','ram_exhaustion','disk_exhaustion','network_degradation','api_latency_spike','http_500_surge','http_404_surge','db_connection_exhaustion','slow_db_queries','health_check_failure','container_crash_loop','bad_deployment','traffic_spike','combined_failure']
_state={'scenarios':[], 'overrides':{}, 'service_state':'healthy','deploy_version':'v1.0.0'}

def utcnow(): return datetime.now(timezone.utc).isoformat()
def set_service_state(state): _state['service_state']=state
def get_service_state(): return _state['service_state']
def active_scenarios(): return list(_state['scenarios'])
def inject_scenarios(scenarios):
    unknown=set(scenarios)-set(SCENARIOS)
    if unknown: raise ValueError('Unsupported scenarios: '+', '.join(sorted(unknown)))
    _state['scenarios']=list(dict.fromkeys(scenarios));_state['service_state']='degraded' if scenarios else 'healthy'
    if 'bad_deployment' in scenarios:_state['deploy_version']='v1.1.0-demo'
def reset_simulation():
    _state.update(scenarios=[],overrides={},service_state='healthy',deploy_version='v1.0.0')

def get_metrics(force_failure=False):
    sc=set(_state['scenarios'])
    if force_failure and not sc: sc={'cpu_saturation','api_latency_spike','http_500_surge'}
    vm=psutil.virtual_memory(); du=psutil.disk_usage('/'); net=psutil.net_io_counters()
    cpu=psutil.cpu_percent(interval=0.05); ram=vm.percent; disk=du.percent
    # Network counters are host cumulative counters; throughput rates require two samples, so report counters.
    m={'cpu_percent':cpu,'memory_percent':ram,'disk_percent':disk,'network_bytes_received':net.bytes_recv,'network_bytes_sent':net.bytes_sent,
       'latency_ms':125.0,'request_rate':12.0,'error_rate':0.005,'http_4xx_rate':0.002,'http_5xx_rate':0.003,
       'db_query_latency_ms':18.0,'db_active_connections':4,'db_pool_size':20,'service_availability':100.0,
       'container_health':'healthy','container_restart_count':0,'service_state':'healthy' if not sc else 'degraded'}
    if 'cpu_saturation' in sc:m['cpu_percent']=97.0
    if 'ram_exhaustion' in sc:m['memory_percent']=97.0
    if 'disk_exhaustion' in sc:m['disk_percent']=98.5
    if 'network_degradation' in sc:m['latency_ms']=1400.0
    if 'api_latency_spike' in sc:m['latency_ms']=2200.0
    if 'http_500_surge' in sc:m.update(error_rate=.35,http_5xx_rate=.35)
    if 'http_404_surge' in sc:m.update(error_rate=.24,http_4xx_rate=.24)
    if 'db_connection_exhaustion' in sc:m.update(db_active_connections=20,db_query_latency_ms=850.0,error_rate=.22,http_5xx_rate=.22)
    if 'slow_db_queries' in sc:m.update(db_query_latency_ms=1250.0,latency_ms=1600.0)
    if 'health_check_failure' in sc:m['service_availability']=0.0
    if 'container_crash_loop' in sc:m.update(container_health='restarting',container_restart_count=8,memory_percent=max(m['memory_percent'],92))
    if 'bad_deployment' in sc:m.update(error_rate=.28,http_5xx_rate=.28,latency_ms=950.0)
    if 'traffic_spike' in sc:m.update(request_rate=185.0,cpu_percent=max(m['cpu_percent'],88),latency_ms=700.0)
    if 'combined_failure' in sc:m.update(cpu_percent=96.0,memory_percent=95.0,latency_ms=2400.0,error_rate=.4,http_5xx_rate=.4,db_active_connections=20,db_query_latency_ms=1100.0,service_availability=0.0,container_health='restarting',container_restart_count=6)
    if _state['service_state']=='healthy':m['service_availability']=100.0
    timestamp=utcnow()
    params={
      'cpu_percent':(m['cpu_percent'],'percent','simulated_fault_overlay' if 'cpu_saturation' in sc else 'real_host'),'memory_percent':(m['memory_percent'],'percent','simulated_fault_overlay' if 'ram_exhaustion' in sc else 'real_host'),'disk_percent':(m['disk_percent'],'percent','simulated_fault_overlay' if 'disk_exhaustion' in sc else 'real_host'),
      'network_traffic':(m['network_bytes_received']+m['network_bytes_sent'],'bytes','real_host_cumulative_counters'),
      'latency_ms':(m['latency_ms'],'ms','simulated_application'),'request_rate':(m['request_rate'],'requests_per_second','simulated_application'),'error_rate':(m['error_rate']*100,'percent','simulated_application'),
      'db_query_latency_ms':(m['db_query_latency_ms'],'ms','simulated_database'),'db_active_connections':(m['db_active_connections'],'connections','simulated_database'),
      'service_availability':(m['service_availability'],'percent','simulated_application'),'container_health':(m['container_health'],'state','simulated_container'),'container_restart_count':(m['container_restart_count'],'count','simulated_container')}
    return {'timestamp':timestamp,**m,'host_observed':{'cpu_percent':cpu,'memory_percent':vm.percent,'disk_percent':du.percent},'scenarios':sorted(sc),'deploy_version':_state['deploy_version'],'parameters':{k:{'value':v[0],'unit':v[1],'source':v[2],'service':'sentinel-demo', **({'received_bytes':m['network_bytes_received'],'transmitted_bytes':m['network_bytes_sent']} if k=='network_traffic' else {}), **({'host_observed_value':cpu} if k=='cpu_percent' and 'cpu_saturation' in sc else {}), **({'host_observed_value':vm.percent} if k=='memory_percent' and 'ram_exhaustion' in sc else {}), **({'host_observed_value':du.percent} if k=='disk_percent' and 'disk_exhaustion' in sc else {}), **({'http_4xx_rate':m['http_4xx_rate'],'http_5xx_rate':m['http_5xx_rate']} if k=='error_rate' else {}), **({'pool_size':m['db_pool_size']} if k=='db_active_connections' else {}), **({'restart_count':m['container_restart_count']} if k=='container_health' else {})} for k,v in params.items()},'telemetry_note':'CPU, RAM, disk and cumulative network counters originate from the host. When a selected failure overlays CPU/RAM/disk, the parameter source is explicitly simulated_fault_overlay and the original host_observed value remains available. API, request, HTTP, database, service and container values are simulated.'}
