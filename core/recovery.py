from core.monitor import reset_simulation

def execute_recovery(incident):
    """Only clears Sentinel's in-memory fault simulation; never touches host services."""
    reset_simulation()
    return {'action':'Clear isolated Sentinel simulation faults','execution':'completed','safety_scope':'In-process Sentinel simulation only; no host, database, container or cloud resource changed.'}
