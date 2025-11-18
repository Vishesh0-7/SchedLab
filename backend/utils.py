"""
Utility functions and error handling for the OS Scheduler API
"""

import logging
from typing import Any, Dict
import traceback

logger = logging.getLogger(__name__)

def handle_error(error: Exception) -> str:
    """
    Handle and format errors for API responses
    
    Args:
        error: Exception that occurred
        
    Returns:
        Formatted error message
    """
    error_type = type(error).__name__
    error_message = str(error)
    
    # Log the full traceback for debugging
    logger.error(f"Error occurred: {error_type}: {error_message}")
    logger.error(f"Traceback: {traceback.format_exc()}")
    
    # Return user-friendly error message
    if isinstance(error, ValueError):
        return f"Invalid input: {error_message}"
    elif isinstance(error, KeyError):
        return f"Missing required field: {error_message}"
    elif isinstance(error, IndexError):
        return f"Array index error: {error_message}"
    else:
        return f"Internal server error: {error_type}"

def validate_process_data(processes: list) -> None:
    """
    Validate process data for CPU scheduling
    
    Args:
        processes: List of process dictionaries
        
    Raises:
        ValueError: If validation fails
    """
    if not processes:
        raise ValueError("At least one process is required")
    
    seen_pids = set()
    for i, process in enumerate(processes):
        # Check required fields
        required_fields = ['pid', 'arrival_time', 'burst_time']
        for field in required_fields:
            if field not in process:
                raise ValueError(f"Process {i}: Missing required field '{field}'")
        
        # Validate data types and ranges
        pid = process['pid']
        if not isinstance(pid, int) or pid < 0:
            raise ValueError(f"Process {i}: PID must be a non-negative integer")
        
        if pid in seen_pids:
            raise ValueError(f"Duplicate PID: {pid}")
        seen_pids.add(pid)
        
        arrival_time = process['arrival_time']
        if not isinstance(arrival_time, int) or arrival_time < 0:
            raise ValueError(f"Process {pid}: Arrival time must be a non-negative integer")
        
        burst_time = process['burst_time']
        if not isinstance(burst_time, int) or burst_time <= 0:
            raise ValueError(f"Process {pid}: Burst time must be a positive integer")
        
        # Validate priority if present
        if 'priority' in process and process['priority'] is not None:
            priority = process['priority']
            if not isinstance(priority, int) or priority < 0:
                raise ValueError(f"Process {pid}: Priority must be a non-negative integer")
        
        # Validate I/O bursts if present
        if 'io_bursts' in process and process['io_bursts'] is not None:
            io_bursts = process['io_bursts']
            if not isinstance(io_bursts, list):
                raise ValueError(f"Process {pid}: I/O bursts must be a list")
            
            for j, io_burst in enumerate(io_bursts):
                if not isinstance(io_burst, dict):
                    raise ValueError(f"Process {pid}: I/O burst {j} must be a dictionary")
                
                if 'start' not in io_burst or 'duration' not in io_burst:
                    raise ValueError(f"Process {pid}: I/O burst {j} must have 'start' and 'duration'")
                
                start = io_burst['start']
                duration = io_burst['duration']
                
                if not isinstance(start, int) or start < 0:
                    raise ValueError(f"Process {pid}: I/O burst {j} start must be non-negative")
                
                if not isinstance(duration, int) or duration <= 0:
                    raise ValueError(f"Process {pid}: I/O burst {j} duration must be positive")
                
                if start >= burst_time:
                    raise ValueError(f"Process {pid}: I/O burst {j} start time exceeds burst time")

def validate_bankers_data(num_processes: int, num_resources: int, 
                         allocation: list, max_matrix: list, available: list) -> None:
    """
    Validate Banker's algorithm input data
    
    Args:
        num_processes: Number of processes
        num_resources: Number of resource types
        allocation: Allocation matrix
        max_matrix: Maximum demand matrix
        available: Available resources
        
    Raises:
        ValueError: If validation fails
    """
    # Validate dimensions
    if num_processes <= 0:
        raise ValueError("Number of processes must be positive")
    
    if num_resources <= 0:
        raise ValueError("Number of resources must be positive")
    
    # Validate allocation matrix
    if not isinstance(allocation, list) or len(allocation) != num_processes:
        raise ValueError(f"Allocation matrix must be a list with {num_processes} rows")
    
    for i, row in enumerate(allocation):
        if not isinstance(row, list) or len(row) != num_resources:
            raise ValueError(f"Allocation matrix row {i} must have {num_resources} columns")
        
        for j, val in enumerate(row):
            if not isinstance(val, int) or val < 0:
                raise ValueError(f"Allocation[{i}][{j}] must be a non-negative integer")
    
    # Validate max matrix
    if not isinstance(max_matrix, list) or len(max_matrix) != num_processes:
        raise ValueError(f"Max matrix must be a list with {num_processes} rows")
    
    for i, row in enumerate(max_matrix):
        if not isinstance(row, list) or len(row) != num_resources:
            raise ValueError(f"Max matrix row {i} must have {num_resources} columns")
        
        for j, val in enumerate(row):
            if not isinstance(val, int) or val < 0:
                raise ValueError(f"Max[{i}][{j}] must be a non-negative integer")
            
            # Check allocation <= max
            if allocation[i][j] > val:
                raise ValueError(f"Allocation[{i}][{j}] ({allocation[i][j]}) exceeds Max[{i}][{j}] ({val})")
    
    # Validate available resources
    if not isinstance(available, list) or len(available) != num_resources:
        raise ValueError(f"Available resources must be a list with {num_resources} elements")
    
    for i, val in enumerate(available):
        if not isinstance(val, int) or val < 0:
            raise ValueError(f"Available[{i}] must be a non-negative integer")

def calculate_total_allocated(allocation_matrix: list, resource_index: int) -> int:
    """
    Calculate total allocated resources for a specific resource type
    
    Args:
        allocation_matrix: Current allocation matrix
        resource_index: Index of the resource type
        
    Returns:
        Total allocated amount for the resource
    """
    total = 0
    for process_allocation in allocation_matrix:
        total += process_allocation[resource_index]
    return total

def format_matrix_for_display(matrix: list, title: str) -> str:
    """
    Format a matrix for readable display
    
    Args:
        matrix: 2D list to format
        title: Title for the matrix
        
    Returns:
        Formatted string representation
    """
    if not matrix:
        return f"{title}: Empty"
    
    result = f"{title}:\n"
    for i, row in enumerate(matrix):
        result += f"P{i}: {row}\n"
    return result

def generate_sample_cpu_data() -> Dict[str, Any]:
    """
    Generate sample data for CPU scheduling testing
    
    Returns:
        Dictionary with sample process data
    """
    return {
        "processes": [
            {
                "pid": 0,
                "arrival_time": 0,
                "burst_time": 8,
                "priority": 3
            },
            {
                "pid": 1,
                "arrival_time": 1,
                "burst_time": 4,
                "priority": 1
            },
            {
                "pid": 2,
                "arrival_time": 2,
                "burst_time": 9,
                "priority": 4
            },
            {
                "pid": 3,
                "arrival_time": 3,
                "burst_time": 5,
                "priority": 2
            }
        ],
        "algorithm": "FCFS",
        "time_quantum": None
    }

def generate_sample_bankers_data() -> Dict[str, Any]:
    """
    Generate sample data for Banker's algorithm testing
    
    Returns:
        Dictionary with sample Banker's algorithm data
    """
    return {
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

def get_algorithm_descriptions() -> Dict[str, Dict[str, str]]:
    """
    Get descriptions of all supported algorithms
    
    Returns:
        Dictionary with algorithm descriptions
    """
    return {
        "cpu_scheduling": {
            "FCFS": "First Come First Serve - Processes are executed in order of arrival. Non-preemptive.",
            "SJF": "Shortest Job First - Process with shortest burst time is executed first. Non-preemptive.",
            "SRTF": "Shortest Remaining Time First - Process with shortest remaining time is executed. Preemptive.",
            "Priority": "Priority Scheduling - Process with highest priority (lowest number) is executed first. Non-preemptive.",
            "Priority_Preemptive": "Priority Scheduling - Process with highest priority is executed. Preemptive.",
            "Round_Robin": "Round Robin - Each process gets a fixed time quantum in circular order. Preemptive."
        },
        "bankers": {
            "description": "Deadlock avoidance algorithm that checks if resource allocation leads to a safe state",
            "purpose": "Prevents deadlock by ensuring system always remains in safe state",
            "method": "Simulates resource allocation and checks if all processes can complete"
        }
    }

def log_request(endpoint: str, data: Dict[str, Any]) -> None:
    """
    Log incoming requests for debugging
    
    Args:
        endpoint: API endpoint being called
        data: Request data
    """
    logger.info(f"Request to {endpoint}")
    logger.debug(f"Request data: {data}")

def log_response(endpoint: str, success: bool, execution_time: float = None) -> None:
    """
    Log response information
    
    Args:
        endpoint: API endpoint
        success: Whether request was successful
        execution_time: Time taken to process request
    """
    status = "SUCCESS" if success else "FAILED"
    time_info = f" in {execution_time:.3f}s" if execution_time else ""
    logger.info(f"Response from {endpoint}: {status}{time_info}")