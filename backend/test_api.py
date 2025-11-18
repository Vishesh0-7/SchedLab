"""
Sample test data and validation scripts for the OS Scheduler API
"""

import json
import requests
import time
from typing import Dict, Any, List

# Sample data for CPU scheduling algorithms
CPU_SCHEDULING_SAMPLES = {
    "fcfs_basic": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8},
            {"pid": 1, "arrival_time": 1, "burst_time": 4},
            {"pid": 2, "arrival_time": 2, "burst_time": 9},
            {"pid": 3, "arrival_time": 3, "burst_time": 5}
        ],
        "algorithm": "FCFS"
    },
    
    "sjf_basic": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8},
            {"pid": 1, "arrival_time": 1, "burst_time": 4},
            {"pid": 2, "arrival_time": 2, "burst_time": 9},
            {"pid": 3, "arrival_time": 3, "burst_time": 5}
        ],
        "algorithm": "SJF"
    },
    
    "srtf_basic": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8},
            {"pid": 1, "arrival_time": 1, "burst_time": 4},
            {"pid": 2, "arrival_time": 2, "burst_time": 9},
            {"pid": 3, "arrival_time": 3, "burst_time": 5}
        ],
        "algorithm": "SRTF"
    },
    
    "priority_basic": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8, "priority": 3},
            {"pid": 1, "arrival_time": 1, "burst_time": 4, "priority": 1},
            {"pid": 2, "arrival_time": 2, "burst_time": 9, "priority": 4},
            {"pid": 3, "arrival_time": 3, "burst_time": 5, "priority": 2}
        ],
        "algorithm": "Priority"
    },
    
    "priority_preemptive": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8, "priority": 3},
            {"pid": 1, "arrival_time": 1, "burst_time": 4, "priority": 1},
            {"pid": 2, "arrival_time": 2, "burst_time": 9, "priority": 4},
            {"pid": 3, "arrival_time": 3, "burst_time": 5, "priority": 2}
        ],
        "algorithm": "Priority_Preemptive"
    },
    
    "round_robin_basic": {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 8},
            {"pid": 1, "arrival_time": 1, "burst_time": 4},
            {"pid": 2, "arrival_time": 2, "burst_time": 9},
            {"pid": 3, "arrival_time": 3, "burst_time": 5}
        ],
        "algorithm": "Round_Robin",
        "time_quantum": 3
    },
    
    "with_io_bursts": {
        "processes": [
            {
                "pid": 0,
                "arrival_time": 0,
                "burst_time": 10,
                "io_bursts": [
                    {"start": 3, "duration": 2},
                    {"start": 7, "duration": 1}
                ]
            },
            {
                "pid": 1,
                "arrival_time": 2,
                "burst_time": 6,
                "io_bursts": [
                    {"start": 2, "duration": 3}
                ]
            }
        ],
        "algorithm": "FCFS"
    }
}

# Sample data for Banker's algorithm
BANKERS_SAMPLES = {
    "safe_state": {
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
    },
    
    "unsafe_state": {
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
            [9, 0, 2]   # P2
        ],
        "available_resources": [1, 0, 0]
    },
    
    "single_process": {
        "num_processes": 1,
        "num_resources": 2,
        "allocation_matrix": [
            [1, 0]  # P0
        ],
        "max_matrix": [
            [2, 1]  # P0
        ],
        "available_resources": [1, 1]
    },
    
    "complex_safe": {
        "num_processes": 4,
        "num_resources": 4,
        "allocation_matrix": [
            [0, 0, 1, 2],  # P0
            [1, 0, 0, 0],  # P1
            [1, 3, 5, 4],  # P2
            [0, 6, 3, 2]   # P3
        ],
        "max_matrix": [
            [0, 0, 1, 2],  # P0
            [1, 7, 5, 0],  # P1
            [2, 3, 5, 6],  # P2
            [0, 6, 5, 2]   # P3
        ],
        "available_resources": [1, 5, 2, 0]
    }
}

def test_cpu_scheduling_endpoint(base_url: str = "http://localhost:8000") -> None:
    """
    Test all CPU scheduling algorithms with sample data
    
    Args:
        base_url: Base URL of the API server
    """
    print("=== Testing CPU Scheduling Algorithms ===")
    
    endpoint = f"{base_url}/cpu-scheduling"
    
    for test_name, test_data in CPU_SCHEDULING_SAMPLES.items():
        print(f"\nTesting {test_name}...")
        try:
            start_time = time.time()
            response = requests.post(endpoint, json=test_data)
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS ({execution_time:.3f}s)")
                print(f"   Algorithm: {result['algorithm']}")
                print(f"   Average Waiting Time: {result['average_waiting_time']}")
                print(f"   Average Turnaround Time: {result['average_turnaround_time']}")
                print(f"   CPU Utilization: {result['cpu_utilization']}%")
                print(f"   Gantt Chart Entries: {len(result['gantt_chart'])}")
            else:
                print(f"❌ FAILED (Status: {response.status_code})")
                print(f"   Error: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ CONNECTION ERROR: {e}")

def test_bankers_endpoint(base_url: str = "http://localhost:8000") -> None:
    """
    Test Banker's algorithm with sample data
    
    Args:
        base_url: Base URL of the API server
    """
    print("\n=== Testing Banker's Algorithm ===")
    
    endpoint = f"{base_url}/bankers"
    
    for test_name, test_data in BANKERS_SAMPLES.items():
        print(f"\nTesting {test_name}...")
        try:
            start_time = time.time()
            response = requests.post(endpoint, json=test_data)
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ SUCCESS ({execution_time:.3f}s)")
                print(f"   Safe State: {result['is_safe']}")
                if result['safe_sequence']:
                    print(f"   Safe Sequence: {' -> '.join(map(str, result['safe_sequence']))}")
                print(f"   Message: {result['message']}")
                print(f"   Allocation Steps: {len(result['allocation_steps'])}")
            else:
                print(f"❌ FAILED (Status: {response.status_code})")
                print(f"   Error: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ CONNECTION ERROR: {e}")

def test_error_handling(base_url: str = "http://localhost:8000") -> None:
    """
    Test error handling with invalid data
    
    Args:
        base_url: Base URL of the API server
    """
    print("\n=== Testing Error Handling ===")
    
    # Test invalid CPU scheduling data
    print("\nTesting CPU scheduling errors...")
    
    invalid_cpu_tests = [
        {
            "name": "Empty processes",
            "data": {"processes": [], "algorithm": "FCFS"}
        },
        {
            "name": "Missing burst time",
            "data": {
                "processes": [{"pid": 0, "arrival_time": 0}],
                "algorithm": "FCFS"
            }
        },
        {
            "name": "Negative values",
            "data": {
                "processes": [{"pid": 0, "arrival_time": -1, "burst_time": 5}],
                "algorithm": "FCFS"
            }
        },
        {
            "name": "Missing time quantum for RR",
            "data": {
                "processes": [{"pid": 0, "arrival_time": 0, "burst_time": 5}],
                "algorithm": "Round_Robin"
            }
        },
        {
            "name": "Missing priority for Priority",
            "data": {
                "processes": [{"pid": 0, "arrival_time": 0, "burst_time": 5}],
                "algorithm": "Priority"
            }
        }
    ]
    
    for test in invalid_cpu_tests:
        try:
            response = requests.post(f"{base_url}/cpu-scheduling", json=test["data"])
            if response.status_code == 400:
                print(f"✅ {test['name']}: Correctly rejected")
            else:
                print(f"❌ {test['name']}: Unexpected status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {test['name']}: Connection error - {e}")
    
    # Test invalid Banker's algorithm data
    print("\nTesting Banker's algorithm errors...")
    
    invalid_bankers_tests = [
        {
            "name": "Allocation exceeds max",
            "data": {
                "num_processes": 1,
                "num_resources": 1,
                "allocation_matrix": [[5]],
                "max_matrix": [[3]],
                "available_resources": [0]
            }
        },
        {
            "name": "Negative values",
            "data": {
                "num_processes": 1,
                "num_resources": 1,
                "allocation_matrix": [[-1]],
                "max_matrix": [[3]],
                "available_resources": [0]
            }
        },
        {
            "name": "Mismatched dimensions",
            "data": {
                "num_processes": 2,
                "num_resources": 2,
                "allocation_matrix": [[1, 0]],
                "max_matrix": [[3, 2]],
                "available_resources": [1, 1]
            }
        }
    ]
    
    for test in invalid_bankers_tests:
        try:
            response = requests.post(f"{base_url}/bankers", json=test["data"])
            if response.status_code == 400:
                print(f"✅ {test['name']}: Correctly rejected")
            else:
                print(f"❌ {test['name']}: Unexpected status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ {test['name']}: Connection error - {e}")

def test_api_endpoints(base_url: str = "http://localhost:8000") -> None:
    """
    Test basic API endpoints
    
    Args:
        base_url: Base URL of the API server
    """
    print("=== Testing API Endpoints ===")
    
    endpoints = [
        "/",
        "/algorithms/info"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}")
            if response.status_code == 200:
                print(f"✅ GET {endpoint}: Success")
            else:
                print(f"❌ GET {endpoint}: Status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ GET {endpoint}: Connection error - {e}")

def generate_test_report(base_url: str = "http://localhost:8000") -> None:
    """
    Generate a comprehensive test report
    
    Args:
        base_url: Base URL of the API server
    """
    print("OS Scheduler API Test Report")
    print("=" * 50)
    print(f"Testing server at: {base_url}")
    print(f"Test time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Test basic endpoints
    test_api_endpoints(base_url)
    
    # Test CPU scheduling
    test_cpu_scheduling_endpoint(base_url)
    
    # Test Banker's algorithm
    test_bankers_endpoint(base_url)
    
    # Test error handling
    test_error_handling(base_url)
    
    print("\n" + "=" * 50)
    print("Test report completed")

def save_sample_data_to_files() -> None:
    """Save sample data to JSON files for easy testing"""
    
    # Save CPU scheduling samples
    with open("sample_cpu_data.json", "w") as f:
        json.dump(CPU_SCHEDULING_SAMPLES, f, indent=2)
    
    # Save Banker's algorithm samples
    with open("sample_bankers_data.json", "w") as f:
        json.dump(BANKERS_SAMPLES, f, indent=2)
    
    print("Sample data saved to JSON files:")
    print("- sample_cpu_data.json")
    print("- sample_bankers_data.json")

if __name__ == "__main__":
    import sys
    
    base_url = "http://localhost:8000"
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    
    # Check if server is running
    try:
        response = requests.get(base_url)
        if response.status_code == 200:
            print(f"Server is running at {base_url}")
            generate_test_report(base_url)
        else:
            print(f"Server responded with status {response.status_code}")
    except requests.exceptions.RequestException:
        print(f"Cannot connect to server at {base_url}")
        print("Make sure the server is running with: python main.py")
        print("\nGenerating sample data files instead...")
        save_sample_data_to_files()