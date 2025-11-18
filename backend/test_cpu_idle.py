#!/usr/bin/env python3
"""
Test CPU Idle Time Implementation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import CPUSchedulingRequest, Process, IOEvent, SchedulingAlgorithm
from cpu_scheduling import CPUScheduler

def test_cpu_idle_time():
    """Test CPU idle time tracking with global I/O events"""
    
    print("=== Testing CPU Idle Time with Global I/O Events ===")
    
    # Create processes with gaps to cause idle time
    processes = [
        Process(pid=0, arrival_time=0, burst_time=3, priority=1),
        Process(pid=1, arrival_time=6, burst_time=4, priority=2),  # Gap from 3-6 causes idle
        Process(pid=2, arrival_time=12, burst_time=2, priority=3), # Gap after I/O causes idle
    ]
    
    # Create I/O events that will interrupt processes
    io_events = [
        IOEvent(time=2, duration=3),  # I/O at time 2 for 3 units (2-5)
        IOEvent(time=8, duration=2),  # I/O at time 8 for 2 units (8-10)
    ]
    
    # Test with FCFS algorithm
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.FCFS,
        io_events=io_events
    )
    
    scheduler = CPUScheduler()
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Execution Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("\nDetailed Gantt Chart:")
    cpu_time = 0
    io_time = 0
    idle_time = 0
    
    for entry in result.gantt_chart:
        duration = entry.end_time - entry.start_time
        if entry.pid == -1:
            activity = "CPU IDLE"
            idle_time += duration
        elif entry.is_io:
            activity = f"P{entry.pid} I/O"
            io_time += duration
        else:
            activity = f"P{entry.pid} CPU"
            cpu_time += duration
        
        print(f"{entry.start_time:2d}-{entry.end_time:2d}: {activity} (duration: {duration})")
    
    print(f"\nTime Breakdown:")
    print(f"CPU Time: {cpu_time} units")
    print(f"I/O Time: {io_time} units") 
    print(f"Idle Time: {idle_time} units")
    print(f"Total: {cpu_time + io_time + idle_time} units")
    
    print("\nProcess Metrics:")
    for metric in result.process_metrics:
        print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
              f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
              f"Waiting={metric.waiting_time}, Response={metric.response_time}")
    
    # Test with Round Robin to see more complex idle scenarios
    print("\n" + "="*60)
    print("=== Testing CPU Idle Time with Round Robin ===")
    
    processes_rr = [
        Process(pid=0, arrival_time=0, burst_time=5, priority=1),
        Process(pid=1, arrival_time=8, burst_time=3, priority=2),  # Late arrival
    ]
    
    io_events_rr = [
        IOEvent(time=3, duration=4),  # Long I/O that causes idle
    ]
    
    request_rr = CPUSchedulingRequest(
        processes=processes_rr,
        algorithm=SchedulingAlgorithm.ROUND_ROBIN,
        time_quantum=2,
        io_events=io_events_rr
    )
    
    result_rr = scheduler.schedule(request_rr)
    
    print(f"Algorithm: {result_rr.algorithm}")
    print(f"Total Execution Time: {result_rr.total_execution_time}")
    print(f"CPU Utilization: {result_rr.cpu_utilization}%")
    
    print("\nDetailed Gantt Chart:")
    for entry in result_rr.gantt_chart:
        duration = entry.end_time - entry.start_time
        if entry.pid == -1:
            activity = "CPU IDLE"
        elif entry.is_io:
            activity = f"P{entry.pid} I/O"
        else:
            activity = f"P{entry.pid} CPU"
        
        print(f"{entry.start_time:2d}-{entry.end_time:2d}: {activity} (duration: {duration})")

if __name__ == "__main__":
    test_cpu_idle_time()