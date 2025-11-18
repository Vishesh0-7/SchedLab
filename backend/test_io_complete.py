import sys
sys.path.insert(0, '.')
from cpu_scheduling import CPUScheduler
from models import Process, CPUSchedulingRequest, SchedulingAlgorithm

# Test Round Robin with I/O operations
print("=== Testing Round Robin with I/O Operations ===")

processes = [
    Process(
        pid=1, 
        arrival_time=0, 
        burst_time=6,
        io_bursts=[
            {"start": 3, "duration": 2}  # I/O after 3 CPU units for 2 time units
        ]
    ),
    Process(
        pid=2, 
        arrival_time=1, 
        burst_time=4,
        io_bursts=[
            {"start": 2, "duration": 1}  # I/O after 2 CPU units for 1 time unit
        ]
    ),
    Process(
        pid=3, 
        arrival_time=2, 
        burst_time=3
        # No I/O bursts
    )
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
    print(f"Average Waiting Time: {result.average_waiting_time}")
    print(f"Average Turnaround Time: {result.average_turnaround_time}")
    print(f"Average Response Time: {result.average_response_time}")
    
    print("\nDetailed Gantt Chart:")
    for entry in result.gantt_chart:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")
    
    print("\nProcess Metrics:")
    for metric in result.process_metrics:
        print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
              f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
              f"Waiting={metric.waiting_time}, Response={metric.response_time}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)

# Test FCFS with I/O operations
print("=== Testing FCFS with I/O Operations ===")

# For now, FCFS doesn't have I/O support, so let's test with simple processes
processes_simple = [
    Process(pid=1, arrival_time=0, burst_time=5),
    Process(pid=2, arrival_time=1, burst_time=3),
    Process(pid=3, arrival_time=2, burst_time=4)
]

req_fcfs = CPUSchedulingRequest(
    algorithm=SchedulingAlgorithm.FCFS,
    processes=processes_simple
)

try:
    result_fcfs = scheduler.schedule(req_fcfs)
    print(f"Algorithm: {result_fcfs.algorithm}")
    print(f"Total Execution Time: {result_fcfs.total_execution_time}")
    print(f"CPU Utilization: {result_fcfs.cpu_utilization}%")
    
    print("\nGantt Chart:")
    for entry in result_fcfs.gantt_chart:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()