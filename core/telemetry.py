"""Provider contracts for adding real observability sources without changing routes.

HostTelemetryProvider provides a normalized psutil implementation. The current
monitor module performs equivalent psutil collection directly. Prometheus, Docker,
application health endpoint and database providers can implement collect() and be
registered in a future integration layer. No external source is assumed to exist.
"""
from abc import ABC, abstractmethod

class TelemetryProvider(ABC):
    source_name='unknown'
    @abstractmethod
    def collect(self): """Return normalized metric-name -> {value, unit, source} mappings."""

class HostTelemetryProvider(TelemetryProvider):
    source_name='real_host'
    def collect(self):
        import psutil
        vm=psutil.virtual_memory(); disk=psutil.disk_usage('/')
        net=psutil.net_io_counters()
        return {'cpu_percent':{'value':psutil.cpu_percent(interval=0.05),'unit':'percent','source':self.source_name},
                'memory_percent':{'value':vm.percent,'unit':'percent','source':self.source_name},
                'disk_percent':{'value':disk.percent,'unit':'percent','source':self.source_name},
                'network_bytes_received':{'value':net.bytes_recv,'unit':'bytes','source':self.source_name},
                'network_bytes_sent':{'value':net.bytes_sent,'unit':'bytes','source':self.source_name}}
