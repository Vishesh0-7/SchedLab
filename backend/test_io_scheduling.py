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
        burst_time=8,
        io_bursts=[
            {"start": 3, "duration": 2},  # I/O after 3 CPU units for 2 time units
            {"start": 6, "duration": 1}   # I/O after 6 CPU units for 1 time unit
        ]
    ),
    Process(
        pid=2, 
        arrival_time=1, 
        burst_time=5,
        io_bursts=[
            {"start": 2, "duration": 3}   # I/O after 2 CPU units for 3 time units
        ]
    ),
    Process(
        pid=3, 
        arrival_time=2, 
        burst_time=4,
        # No I/O bursts
    )
]

req = CPUSchedulingRequest(
    algorithm=SchedulingAlgorithm.ROUND_ROBIN,
    processes=processes,
    time_quantum=2
)

scheduler = CPUScheduler()
result = scheduler.schedule(req)

print(f"Algorithm: {result.algorithm}")
print(f"Total Execution Time: {result.total_execution_time}")
print(f"CPU Utilization: {result.cpu_utilization}%")
print(f"Average Waiting Time: {result.average_waiting_time}")
print(f"Average Turnaround Time: {result.average_turnaround_time}")
print(f"Average Response Time: {result.average_response_time}")

print("\nGantt Chart:")
for entry in result.gantt_chart:
    activity = "I/O" if entry.is_io else "CPU"
    print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")

print("\nProcess Metrics:")
for metric in result.process_metrics:
    print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
          f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
          f"Waiting={metric.waiting_time}, Response={metric.response_time}")

print("\n" + "="*60)

# Test FCFS with I/O operations
print("=== Testing FCFS with I/O Operations ===")

req_fcfs = CPUSchedulingRequest(
    algorithm=SchedulingAlgorithm.FCFS,
    processes=processes
)

result_fcfs = scheduler.schedule(req_fcfs)

print(f"Algorithm: {result_fcfs.algorithm}")
print(f"Total Execution Time: {result_fcfs.total_execution_time}")
print(f"CPU Utilization: {result_fcfs.cpu_utilization}%")

print("\nGantt Chart:")
for entry in result_fcfs.gantt_chart:
    activity = "I/O" if entry.is_io else "CPU"
    print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")

print("\n" + "="*60)

# Test Priority with I/O operations
print("=== Testing Priority (Non-Preemptive) with I/O Operations ===")

processes_priority = [
    Process(
        pid=1, 
        arrival_time=0, 
        burst_time=6,
        priority=2,  # Medium priority
        io_bursts=[
            {"start": 3, "duration": 2}
        ]
    ),
    Process(
        pid=2, 
        arrival_time=1, 
        burst_time=4,
        priority=1,  # High priority (lower number = higher priority)
        io_bursts=[
            {"start": 2, "duration": 1}
        ]
    ),
    Process(
        pid=3, 
        arrival_time=2, 
        burst_time=3,
        priority=3   # Low priority
    )
]

req_priority = CPUSchedulingRequest(
    algorithm=SchedulingAlgorithm.PRIORITY,
    processes=processes_priority
)

result_priority = scheduler.schedule(req_priority)

print(f"Algorithm: {result_priority.algorithm}")
print(f"Total Execution Time: {result_priority.total_execution_time}")
print(f"CPU Utilization: {result_priority.cpu_utilization}%")

print("\nGantt Chart:")
for entry in result_priority.gantt_chart:
    activity = "I/O" if entry.is_io else "CPU"
    print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")

print("\nProcess Metrics:")
for metric in result_priority.process_metrics:
    print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
          f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
          f"Waiting={metric.waiting_time}, Response={metric.response_time}")