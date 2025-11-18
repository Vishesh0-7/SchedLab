#!/usr/bin/env python3
"""
Simple test to verify the API endpoint works with global I/O events
"""

import requests
import json

def test_api_with_global_io():
    """Test the API endpoint with global I/O events"""
    
    url = "http://localhost:8000/cpu-scheduling"
    
    # Test data with global I/O events
    data = {
        "processes": [
            {"pid": 0, "arrival_time": 0, "burst_time": 5},
            {"pid": 1, "arrival_time": 1, "burst_time": 3},
            {"pid": 2, "arrival_time": 3, "burst_time": 4}
        ],
        "algorithm": "FCFS",
        "io_events": [
            {"time": 2, "duration": 2},
            {"time": 8, "duration": 1}
        ]
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("API Response received successfully!")
            print(f"Algorithm: {result.get('algorithm')}")
            print(f"Total Execution Time: {result.get('total_execution_time')}")
            print(f"CPU Utilization: {result.get('cpu_utilization')}%")
            
            print("\nGantt Chart:")
            for entry in result.get('gantt_chart', []):
                pid = entry['pid']
                if pid == -1:
                    activity = "CPU IDLE"
                elif entry.get('is_io', False):
                    activity = f"P{pid} I/O"
                else:
                    activity = f"P{pid} CPU"
                print(f"{entry['start_time']:2d}-{entry['end_time']:2d}: {activity}")
            
            return True
        else:
            print(f"API Error: {response.status_code}")
            print(response.text)
            return False
    except requests.exceptions.ConnectionError:
        print("Could not connect to server. Make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = test_api_with_global_io()
    if success:
        print("\n✅ API test with global I/O events passed!")
    else:
        print("\n❌ API test failed!")