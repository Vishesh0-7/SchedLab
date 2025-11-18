import sys
sys.path.insert(0, '.')
from cpu_scheduling import CPUScheduler
from models import Process, CPUSchedulingRequest, SchedulingAlgorithm

# Simple test without I/O first to make sure basic functionality works
print("=== Testing Round Robin without I/O (Basic Test) ===")

processes = [
    Process(pid=1, arrival_time=0, burst_time=5),
    Process(pid=2, arrival_time=1, burst_time=3),
    Process(pid=3, arrival_time=2, burst_time=4)
]

req = CPUSchedulingRequest(
    algorithm=SchedulingAlgorithm.ROUND_ROBIN,
    processes=processes,
    time_quantum=2
)

scheduler = CPUScheduler()
try:
    result = scheduler.schedule(req)
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Execution Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("\nGantt Chart:")
    for entry in result.gantt_chart:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()