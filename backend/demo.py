"""
Demonstration script for OS Scheduler API
Shows example usage of all algorithms with explanations
"""

import json
import time
from utils import generate_sample_cpu_data, generate_sample_bankers_data

def demonstrate_cpu_algorithms():
    """Demonstrate CPU scheduling algorithms with explanations"""
    
    print("=" * 60)
    print("CPU SCHEDULING ALGORITHMS DEMONSTRATION")
    print("=" * 60)
    
    # Sample process data
    processes = [
        {"pid": 0, "arrival_time": 0, "burst_time": 8, "priority": 3},
        {"pid": 1, "arrival_time": 1, "burst_time": 4, "priority": 1},
        {"pid": 2, "arrival_time": 2, "burst_time": 9, "priority": 4},
        {"pid": 3, "arrival_time": 3, "burst_time": 5, "priority": 2}
    ]
    
    print("\nSample Process Data:")
    print("PID | Arrival | Burst | Priority")
    print("----|---------|-------|----------")
    for p in processes:
        print(f" {p['pid']}  |    {p['arrival_time']}    |   {p['burst_time']}   |    {p['priority']}")
    
    algorithms = [
        {
            "name": "FCFS (First Come First Serve)",
            "algorithm": "FCFS",
            "description": "Processes are executed in order of arrival. Non-preemptive.",
            "data": {"processes": [{"pid": p["pid"], "arrival_time": p["arrival_time"], "burst_time": p["burst_time"]} for p in processes], "algorithm": "FCFS"}
        },
        {
            "name": "SJF (Shortest Job First)",
            "algorithm": "SJF", 
            "description": "Process with shortest burst time is selected first. Non-preemptive.",
            "data": {"processes": [{"pid": p["pid"], "arrival_time": p["arrival_time"], "burst_time": p["burst_time"]} for p in processes], "algorithm": "SJF"}
        },
        {
            "name": "SRTF (Shortest Remaining Time First)",
            "algorithm": "SRTF",
            "description": "Preemptive version of SJF. Current process can be interrupted.",
            "data": {"processes": [{"pid": p["pid"], "arrival_time": p["arrival_time"], "burst_time": p["burst_time"]} for p in processes], "algorithm": "SRTF"}
        },
        {
            "name": "Priority Scheduling (Non-preemptive)",
            "algorithm": "Priority",
            "description": "Process with highest priority (lowest number) is selected first.",
            "data": {"processes": processes.copy(), "algorithm": "Priority"}
        },
        {
            "name": "Priority Scheduling (Preemptive)",
            "algorithm": "Priority_Preemptive",
            "description": "Preemptive priority scheduling. Higher priority process can interrupt.",
            "data": {"processes": processes.copy(), "algorithm": "Priority_Preemptive"}
        },
        {
            "name": "Round Robin",
            "algorithm": "Round_Robin",
            "description": "Each process gets a fixed time quantum. Preemptive and fair.",
            "data": {"processes": [{"pid": p["pid"], "arrival_time": p["arrival_time"], "burst_time": p["burst_time"]} for p in processes], "algorithm": "Round_Robin", "time_quantum": 3}
        }
    ]
    
    print("\n" + "=" * 60)
    print("ALGORITHM DEMONSTRATIONS")
    print("=" * 60)
    
    for alg in algorithms:
        print(f"\n{alg['name']}")
        print("-" * len(alg['name']))
        print(f"Description: {alg['description']}")
        print(f"Request Data:")
        print(json.dumps(alg['data'], indent=2))
        
        print(f"\nTo test this algorithm, send a POST request to:")
        print(f"URL: http://localhost:8000/cpu-scheduling")
        print(f"Method: POST")
        print(f"Headers: Content-Type: application/json")
        print(f"Body: {json.dumps(alg['data'])}")
        print("\n" + "-" * 40)

def demonstrate_bankers_algorithm():
    """Demonstrate Banker's algorithm with explanations"""
    
    print("\n" + "=" * 60)
    print("BANKER'S ALGORITHM DEMONSTRATION")
    print("=" * 60)
    
    print("\nThe Banker's Algorithm is used for deadlock avoidance.")
    print("It ensures that the system always remains in a 'safe state'.")
    print("A safe state means all processes can complete their execution.")
    
    # Safe state example
    safe_example = {
        "num_processes": 5,
        "num_resources": 3,
        "allocation_matrix": [
            [0, 1, 0],  # P0
            [2, 0, 0],  # P1
            [3, 0, 2],  # P2
            [2, 1, 1],  # P3
            [0, 0, 2]   # P4
        ],
        "max_matrix": [
            [7, 5, 3],  # P0
            [3, 2, 2],  # P1
            [9, 0, 2],  # P2
            [2, 2, 2],  # P3
            [4, 3, 3]   # P4
        ],
        "available_resources": [3, 3, 2]
    }
    
    print("\n--- SAFE STATE EXAMPLE ---")
    print("Processes: 5 (P0, P1, P2, P3, P4)")
    print("Resources: 3 types (R0, R1, R2)")
    
    print("\nAllocation Matrix (Current allocation):")
    print("     R0 R1 R2")
    for i, row in enumerate(safe_example["allocation_matrix"]):
        print(f"P{i}:  {row[0]}  {row[1]}  {row[2]}")
    
    print("\nMax Matrix (Maximum demand):")
    print("     R0 R1 R2")
    for i, row in enumerate(safe_example["max_matrix"]):
        print(f"P{i}:  {row[0]}  {row[1]}  {row[2]}")
    
    print(f"\nAvailable Resources: {safe_example['available_resources']}")
    
    # Calculate Need matrix manually for demonstration
    print("\nNeed Matrix (Max - Allocation):")
    print("     R0 R1 R2")
    for i in range(5):
        need = [safe_example["max_matrix"][i][j] - safe_example["allocation_matrix"][i][j] for j in range(3)]
        print(f"P{i}:  {need[0]}  {need[1]}  {need[2]}")
    
    print(f"\nRequest Data:")
    print(json.dumps(safe_example, indent=2))
    
    print(f"\nTo test this example, send a POST request to:")
    print(f"URL: http://localhost:8000/bankers")
    print(f"Method: POST")
    print(f"Headers: Content-Type: application/json")
    print(f"Body: {json.dumps(safe_example)}")
    
    # Unsafe state example
    unsafe_example = {
        "num_processes": 3,
        "num_resources": 3,
        "allocation_matrix": [
            [0, 1, 0],  # P0
            [2, 0, 0],  # P1
            [3, 0, 3]   # P2
        ],
        "max_matrix": [
            [7, 5, 3],  # P0
            [3, 2, 2],  # P1
            [9, 0, 2]   # P2 - Note: allocation exceeds max for R2!
        ],
        "available_resources": [1, 0, 0]
    }
    
    print("\n--- UNSAFE STATE EXAMPLE ---")
    print("This example shows a system in an unsafe state where deadlock may occur.")
    print(f"Request Data:")
    print(json.dumps(unsafe_example, indent=2))

def demonstrate_io_bursts():
    """Demonstrate I/O burst handling"""
    
    print("\n" + "=" * 60)
    print("I/O BURST DEMONSTRATION")
    print("=" * 60)
    
    print("\nI/O bursts represent periods when a process is waiting for I/O operations.")
    print("During I/O, the CPU can be allocated to other processes.")
    
    io_example = {
        "processes": [
            {
                "pid": 0,
                "arrival_time": 0,
                "burst_time": 10,
                "io_bursts": [
                    {"start": 3, "duration": 2},  # I/O from time 3 to 5
                    {"start": 7, "duration": 1}   # I/O from time 7 to 8
                ]
            },
            {
                "pid": 1,
                "arrival_time": 2,
                "burst_time": 6,
                "io_bursts": [
                    {"start": 2, "duration": 3}   # I/O from time 2 to 5
                ]
            }
        ],
        "algorithm": "FCFS"
    }
    
    print("\nExample with I/O Bursts:")
    print("Process 0: 10 time units with I/O at times 3-5 and 7-8")
    print("Process 1: 6 time units with I/O at times 2-5")
    
    print(f"\nRequest Data:")
    print(json.dumps(io_example, indent=2))
    
    print("\nThe Gantt chart will show both CPU execution and I/O periods.")
    print("I/O periods are marked with 'is_io': true in the response.")

def main():
    """Main demonstration function"""
    
    print("OS SCHEDULER API DEMONSTRATION")
    print("This script shows how to use the OS Scheduler API")
    print("Make sure the server is running at http://localhost:8000")
    
    # Demonstrate CPU algorithms
    demonstrate_cpu_algorithms()
    
    # Demonstrate Banker's algorithm
    demonstrate_bankers_algorithm()
    
    # Demonstrate I/O bursts
    demonstrate_io_bursts()
    
    print("\n" + "=" * 60)
    print("HOW TO USE THE API")
    print("=" * 60)
    
    print("\n1. Start the server:")
    print("   python main.py")
    print("   or")
    print("   uvicorn main:app --host 0.0.0.0 --port 8000")
    
    print("\n2. Access interactive documentation:")
    print("   http://localhost:8000/docs")
    
    print("\n3. Run automated tests:")
    print("   python test_api.py")
    
    print("\n4. Use curl or any HTTP client to send requests:")
    print("   curl -X POST http://localhost:8000/cpu-scheduling \\")
    print("        -H \"Content-Type: application/json\" \\")
    print("        -d '{\"processes\":[{\"pid\":0,\"arrival_time\":0,\"burst_time\":5}],\"algorithm\":\"FCFS\"}'")
    
    print("\n" + "=" * 60)
    print("EXPECTED RESULTS")
    print("=" * 60)
    
    print("\nCPU Scheduling Response includes:")
    print("- Gantt chart with execution timeline")
    print("- Process metrics (waiting time, turnaround time, etc.)")
    print("- Average metrics across all processes")
    print("- CPU utilization percentage")
    
    print("\nBanker's Algorithm Response includes:")
    print("- Safety status (safe/unsafe)")
    print("- Safe sequence if system is safe")
    print("- Step-by-step allocation process")
    print("- Need matrix calculation")
    print("- Detailed explanation messages")
    
    print("\nFor more details, see README.md")

if __name__ == "__main__":
    main()