#!/usr/bin/env python3
"""
Test FCFS and Priority Non-Preemptive without I/O events
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import CPUSchedulingRequest, Process, SchedulingAlgorithm
from cpu_scheduling import CPUScheduler

def test_fcfs_priority_no_io():
    """Test FCFS and Priority without I/O events to check for AttributeError"""
    
    # Create test processes
    processes = [
        Process(pid=1, arrival_time=0, burst_time=3, priority=2),
        Process(pid=2, arrival_time=2, burst_time=4, priority=1),
        Process(pid=3, arrival_time=5, burst_time=2, priority=3)
    ]
    
    scheduler = CPUScheduler()
    
    # Test FCFS without I/O events
    print("=== Testing FCFS (No I/O Events) ===")
    try:
        request = CPUSchedulingRequest(
            processes=processes,
            algorithm=SchedulingAlgorithm.FCFS
        )
        result = scheduler.schedule(request)
        print(f"✅ FCFS Success: {result.algorithm}")
        print(f"   Total Time: {result.total_execution_time}")
        print(f"   CPU Utilization: {result.cpu_utilization}%")
        
        print("   Gantt Chart:")
        for entry in result.gantt_chart:
            if entry.pid == -1:
                print(f"      IDLE: {entry.start_time}-{entry.end_time}")
            else:
                print(f"      P{entry.pid}: {entry.start_time}-{entry.end_time}")
    except Exception as e:
        print(f"❌ FCFS Failed: {e}")
    
    # Test Priority Non-Preemptive without I/O events
    print("\n=== Testing Priority Non-Preemptive (No I/O Events) ===")
    try:
        request = CPUSchedulingRequest(
            processes=processes,
            algorithm=SchedulingAlgorithm.PRIORITY
        )
        result = scheduler.schedule(request)
        print(f"✅ Priority Success: {result.algorithm}")
        print(f"   Total Time: {result.total_execution_time}")
        print(f"   CPU Utilization: {result.cpu_utilization}%")
        
        print("   Gantt Chart:")
        for entry in result.gantt_chart:
            if entry.pid == -1:
                print(f"      IDLE: {entry.start_time}-{entry.end_time}")
            else:
                print(f"      P{entry.pid}: {entry.start_time}-{entry.end_time}")
    except Exception as e:
        print(f"❌ Priority Failed: {e}")

    # Test SJF without I/O events
    print("\n=== Testing SJF (No I/O Events) ===")
    try:
        request = CPUSchedulingRequest(
            processes=processes,
            algorithm=SchedulingAlgorithm.SJF
        )
        result = scheduler.schedule(request)
        print(f"✅ SJF Success: {result.algorithm}")
        print(f"   Total Time: {result.total_execution_time}")
        print(f"   CPU Utilization: {result.cpu_utilization}%")
        
        print("   Gantt Chart:")
        for entry in result.gantt_chart:
            if entry.pid == -1:
                print(f"      IDLE: {entry.start_time}-{entry.end_time}")
            else:
                print(f"      P{entry.pid}: {entry.start_time}-{entry.end_time}")
    except Exception as e:
        print(f"❌ SJF Failed: {e}")

if __name__ == "__main__":
    test_fcfs_priority_no_io()