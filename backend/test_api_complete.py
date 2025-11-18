import requests
import json

# Test both Round Robin fix and Sequential Banker's algorithm

# 1. Test Round Robin (this was previously failing)
print("=== Testing Round Robin (previously failing) ===")
rr_payload = {
    "algorithm": "ROUND_ROBIN",
    "time_quantum": 2,
    "processes": [
        {"pid": 1, "arrival_time": 0, "burst_time": 5},
        {"pid": 2, "arrival_time": 10, "burst_time": 3}
    ]
}

try:
    response = requests.post('http://127.0.0.1:8000/cpu-scheduling', json=rr_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Algorithm: {result['algorithm']}")
        print(f"Average waiting time: {result['average_waiting_time']}")
        print(f"Average turnaround time: {result['average_turnaround_time']}")
        print("✅ Round Robin working!")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Connection error: {e}")

print("\n" + "="*50)

# 2. Test Sequential Banker's Algorithm
print("=== Testing Sequential Banker's Algorithm ===")
bankers_payload = {
    "num_processes": 3,
    "num_resources": 3,
    "allocation_matrix": [
        [0, 1, 0],  # P0
        [2, 0, 0],  # P1
        [3, 0, 2]   # P2
    ],
    "max_matrix": [
        [2, 2, 1],  # P0
        [3, 2, 2],  # P1
        [5, 1, 3]   # P2
    ],
    "available_resources": [2, 1, 1]
}

try:
    response = requests.post('http://127.0.0.1:8000/bankers', json=bankers_payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Is Safe: {result['is_safe']}")
        print(f"Safe Sequence: {result['safe_sequence']}")
        print(f"Message: {result['message']}")
        print("✅ Sequential Banker's algorithm working!")
        
        # Show step-by-step execution
        print("\nStep-by-step execution:")
        for step in result['allocation_steps']:
            print(f"Step {step['step']}: {step['explanation']}")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Connection error: {e}")