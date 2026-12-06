def verify_recovery(before, after):
    checks={
      'cpu':after.get('cpu_percent',100)<85 if 'cpu_saturation' in before.get('scenarios',[]) else True,
      'ram':after.get('memory_percent',100)<90 if 'ram_exhaustion' in before.get('scenarios',[]) else True,
      'disk':after.get('disk_percent',100)<90 if 'disk_exhaustion' in before.get('scenarios',[]) else True,
      'api_latency':after.get('latency_ms',999999)<1000,
      'http_errors':after.get('error_rate',1)<.10,
      'database_latency':after.get('db_query_latency_ms',999999)<500,
      'database_connections':after.get('db_active_connections',999999)<after.get('db_pool_size',0),
      'service_availability':after.get('service_availability',0)==100,
      'container_health':after.get('container_health')=='healthy'}
    passed=sum(checks.values()); total=len(checks)
    status='RECOVERED' if passed==total else ('PARTIALLY_RECOVERED' if passed else 'RECOVERY_FAILED')
    return {'recovered':status=='RECOVERED','verification_status':status,'verification':f'{passed}/{total} independent post-recovery checks passed.','verification_checks':checks,'before_metrics':before,'post_recovery_metrics':after}
