#!/usr/bin/env python3
"""
Test CPU Idle Time with FCFS and Priority
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import CPUSchedulingRequest, Process, SchedulingAlgorithm
from cpu_scheduling import CPUScheduler

def test_cpu_idle_time():
    """Test CPU idle time tracking with gaps in process arrivals"""
    
    # Create test processes with gaps that should cause CPU idle time
    processes = [
        Process(pid=1, arrival_time=0, burst_time=2, priority=1),  # Finishes at time 2
        Process(pid=2, arrival_time=5, burst_time=3, priority=2),  # Gap 2-5 = idle
        Process(pid=3, arrival_time=10, burst_time=1, priority=3) # Gap 8-10 = idle
    ]
    
    scheduler = CPUScheduler()
    
    # Test FCFS with CPU idle gaps
    print("=== FCFS with CPU Idle Gaps ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.FCFS
    )
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("Detailed Gantt Chart:")
    for i, entry in enumerate(result.gantt_chart):
        if entry.pid == -1:
            print(f"  {i+1}. CPU IDLE: {entry.start_time}-{entry.end_time} (duration: {entry.end_time - entry.start_time})")
        else:
            print(f"  {i+1}. P{entry.pid}: {entry.start_time}-{entry.end_time} (duration: {entry.end_time - entry.start_time})")
    
    # Test Priority with CPU idle gaps
    print("\n=== Priority Non-Preemptive with CPU Idle Gaps ===")
    request = CPUSchedulingRequest(
        processes=processes,
        algorithm=SchedulingAlgorithm.PRIORITY
    )
    result = scheduler.schedule(request)
    
    print(f"Algorithm: {result.algorithm}")
    print(f"Total Time: {result.total_execution_time}")
    print(f"CPU Utilization: {result.cpu_utilization}%")
    
    print("Detailed Gantt Chart:")
    for i, entry in enumerate(result.gantt_chart):
        if entry.pid == -1:
            print(f"  {i+1}. CPU IDLE: {entry.start_time}-{entry.end_time} (duration: {entry.end_time - entry.start_time})")
        else:
            print(f"  {i+1}. P{entry.pid}: {entry.start_time}-{entry.end_time} (duration: {entry.end_time - entry.start_time})")

if __name__ == "__main__":
    test_cpu_idle_time()