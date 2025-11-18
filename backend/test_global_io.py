#!/usr/bin/env python3
"""
Test Global I/O Events Implementation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import CPUSchedulingRequest, Process, IOEvent, SchedulingAlgorithm
from cpu_scheduling import CPUScheduler

def test_global_io_events():
    """Test global I/O events with different algorithms"""
    
    # Create test processes
    processes = [
        Process(pid=0, arrival_time=0, burst_time=8, priority=2),
        Process(pid=1, arrival_time=1, burst_time=6, priority=1),
        Process(pid=2, arrival_time=2, burst_time=4, priority=3),
        Process(pid=3, arrival_time=3, burst_time=5, priority=2)
    ]
    
    # Create global I/O events
    io_events = [
        IOEvent(time=3, duration=2),  # I/O at time 3 for 2 units
        IOEvent(time=8, duration=1),  # I/O at time 8 for 1 unit
        IOEvent(time=12, duration=3)  # I/O at time 12 for 3 units
    ]
    
    # Test Round Robin with global I/O
    print("=== Round Robin with Global I/O Events ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.ROUND_ROBIN,
        time_quantum=2,
        io_events=io_events
    )
    
    scheduler = CPUScheduler()
    result = scheduler.schedule(request)
    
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
    
    # Test FCFS with global I/O
    print("\n=== FCFS with Global I/O Events ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.FCFS,
        io_events=io_events
    )
    
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Execution Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("\nGantt Chart:")
    for entry in result.gantt_chart:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")
    
    # Test SRTF with global I/O
    print("\n=== SRTF with Global I/O Events ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.SRTF,
        io_events=io_events
    )
    
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Execution Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("\nGantt Chart:")
    for entry in result.gantt_chart:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")

if __name__ == "__main__":
    test_global_io_events()