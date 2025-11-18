#!/usr/bin/env python3
"""
Test CPU Idle Time and Global I/O Events
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import CPUSchedulingRequest, Process, IOEvent, SchedulingAlgorithm
from cpu_scheduling import CPUScheduler

def test_cpu_idle_and_io():
    """Test CPU idle time tracking with global I/O events"""
    
    # Create test processes with gaps in arrival time to force CPU idle
    processes = [
        Process(pid=1, arrival_time=0, burst_time=3, priority=1),
        Process(pid=2, arrival_time=5, burst_time=4, priority=2),  # Gap from 3-5 = idle time
        Process(pid=3, arrival_time=12, burst_time=2, priority=3)  # Gap from 9-12 = idle time
    ]
    
    # Create global I/O events
    io_events = [
        IOEvent(time=2, duration=1),  # I/O at time 2 for 1 unit
        IOEvent(time=7, duration=2)   # I/O at time 7 for 2 units
    ]
    
    # Test FCFS with CPU idle time and global I/O
    print("=== FCFS with CPU Idle Time and Global I/O ===")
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
    for i, entry in enumerate(result.gantt_chart):
        if entry.pid == -1:
            activity = "CPU IDLE"
            process_name = "IDLE"
        elif entry.is_io:
            activity = "I/O"
            process_name = f"P{entry.pid}"
        else:
            activity = "CPU"
            process_name = f"P{entry.pid}"
        
        duration = entry.end_time - entry.start_time
        print(f"{i+1:2}. {process_name} [{activity}]: {entry.start_time}-{entry.end_time} (duration: {duration})")
    
    print(f"\nProcess Metrics:")
    for metric in result.process_metrics:
        print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
              f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
              f"Waiting={metric.waiting_time}, Response={metric.response_time}")
    
    # Test Round Robin with CPU idle time
    print("\n=== Round Robin with CPU Idle Time and Global I/O ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.ROUND_ROBIN,
        time_quantum=2,
        io_events=io_events
    )
    
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Execution Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("\nDetailed Gantt Chart:")
    for i, entry in enumerate(result.gantt_chart):
        if entry.pid == -1:
            activity = "CPU IDLE"
            process_name = "IDLE"
        elif entry.is_io:
            activity = "I/O"
            process_name = f"P{entry.pid}"
        else:
            activity = "CPU"
            process_name = f"P{entry.pid}"
        
        duration = entry.end_time - entry.start_time
        print(f"{i+1:2}. {process_name} [{activity}]: {entry.start_time}-{entry.end_time} (duration: {duration})")

if __name__ == "__main__":
    test_cpu_idle_and_io()