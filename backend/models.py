"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum

class SchedulingAlgorithm(str, Enum):
    """Supported CPU scheduling algorithms"""
    FCFS = "FCFS"
    SJF = "SJF"
    SRTF = "SRTF"
    PRIORITY = "Priority"
    PRIORITY_PREEMPTIVE = "Priority_Preemptive"
    ROUND_ROBIN = "Round_Robin"

class Process(BaseModel):
    """Individual process data"""
    pid: int = Field(..., description="Process ID", ge=0)
    arrival_time: int = Field(..., description="Arrival time", ge=0)
    burst_time: int = Field(..., description="CPU burst time", gt=0)
    priority: Optional[int] = Field(None, description="Process priority (lower number = higher priority)", ge=0)

class IOEvent(BaseModel):
    """Global I/O event that interrupts the currently running process"""
    time: int = Field(..., description="Global CPU time when I/O occurs", ge=0)
    duration: int = Field(..., description="Duration of I/O operation", gt=0)

class CPUSchedulingRequest(BaseModel):
    """Request model for CPU scheduling endpoint"""
    processes: List[Process] = Field(..., description="List of processes", min_items=1)
    algorithm: SchedulingAlgorithm = Field(..., description="Scheduling algorithm to use")
    time_quantum: Optional[int] = Field(
        None, 
        description="Time quantum for Round Robin (required only for RR)",
        gt=0
    )
    io_events: Optional[List[IOEvent]] = Field(
        [], 
        description="Global I/O events that interrupt currently running process"
    )

    @validator('time_quantum')
    def validate_time_quantum(cls, v, values):
        algorithm = values.get('algorithm')
        if algorithm == SchedulingAlgorithm.ROUND_ROBIN and v is None:
            raise ValueError("Time quantum is required for Round Robin algorithm")
        if algorithm != SchedulingAlgorithm.ROUND_ROBIN and v is not None:
            raise ValueError("Time quantum should only be provided for Round Robin algorithm")
        return v

    @validator('processes')
    def validate_processes(cls, v):
        if len(v) == 0:
            raise ValueError("At least one process is required")
        
        # Check for duplicate PIDs
        pids = [p.pid for p in v]
        if len(set(pids)) != len(pids):
            raise ValueError("Process IDs must be unique")
        
        return v

class GanttChartEntry(BaseModel):
    """Single entry in Gantt chart"""
    pid: int = Field(..., description="Process ID")
    start_time: int = Field(..., description="Start time")
    end_time: int = Field(..., description="End time")
    is_io: bool = Field(False, description="Whether this is an I/O operation")

class ProcessMetrics(BaseModel):
    """Metrics for individual process"""
    pid: int = Field(..., description="Process ID")
    arrival_time: int = Field(..., description="Arrival time")
    burst_time: int = Field(..., description="Original burst time")
    completion_time: int = Field(..., description="Completion time")
    turnaround_time: int = Field(..., description="Turnaround time")
    waiting_time: int = Field(..., description="Waiting time")
    response_time: int = Field(..., description="Response time")

class CPUSchedulingResponse(BaseModel):
    """Response model for CPU scheduling endpoint"""
    algorithm: str = Field(..., description="Algorithm used")
    gantt_chart: List[GanttChartEntry] = Field(..., description="Gantt chart data")
    process_metrics: List[ProcessMetrics] = Field(..., description="Individual process metrics")
    average_waiting_time: float = Field(..., description="Average waiting time")
    average_turnaround_time: float = Field(..., description="Average turnaround time")
    average_response_time: float = Field(..., description="Average response time")
    total_execution_time: int = Field(..., description="Total execution time")
    cpu_utilization: float = Field(..., description="CPU utilization percentage")

class BankersRequest(BaseModel):
    """Request model for Banker's algorithm endpoint"""
    num_processes: int = Field(..., description="Number of processes", gt=0)
    num_resources: int = Field(..., description="Number of resource types", gt=0)
    allocation_matrix: List[List[int]] = Field(
        ..., 
        description="Current allocation matrix [processes x resources]"
    )
    max_matrix: List[List[int]] = Field(
        ..., 
        description="Maximum demand matrix [processes x resources]"
    )
    available_resources: List[int] = Field(
        ..., 
        description="Available resources for each type"
    )

    @validator('allocation_matrix')
    def validate_allocation_matrix(cls, v, values):
        num_processes = values.get('num_processes', 0)
        num_resources = values.get('num_resources', 0)
        
        if len(v) != num_processes:
            raise ValueError(f"Allocation matrix must have {num_processes} rows")
        
        for i, row in enumerate(v):
            if len(row) != num_resources:
                raise ValueError(f"Allocation matrix row {i} must have {num_resources} columns")
            if any(val < 0 for val in row):
                raise ValueError(f"Allocation matrix row {i} contains negative values")
        
        return v

    @validator('max_matrix')
    def validate_max_matrix(cls, v, values):
        num_processes = values.get('num_processes', 0)
        num_resources = values.get('num_resources', 0)
        allocation_matrix = values.get('allocation_matrix', [])
        
        if len(v) != num_processes:
            raise ValueError(f"Max matrix must have {num_processes} rows")
        
        for i, row in enumerate(v):
            if len(row) != num_resources:
                raise ValueError(f"Max matrix row {i} must have {num_resources} columns")
            if any(val < 0 for val in row):
                raise ValueError(f"Max matrix row {i} contains negative values")
            
            # Check if allocation <= max for each process
            if i < len(allocation_matrix):
                alloc_row = allocation_matrix[i]
                for j, (max_val, alloc_val) in enumerate(zip(row, alloc_row)):
                    if alloc_val > max_val:
                        raise ValueError(
                            f"Allocation[{i}][{j}] ({alloc_val}) exceeds Max[{i}][{j}] ({max_val})"
                        )
        
        return v

    @validator('available_resources')
    def validate_available_resources(cls, v, values):
        num_resources = values.get('num_resources', 0)
        
        if len(v) != num_resources:
            raise ValueError(f"Available resources must have {num_resources} elements")
        
        if any(val < 0 for val in v):
            raise ValueError("Available resources cannot be negative")
        
        return v

class AllocationStep(BaseModel):
    """Single step in Banker's algorithm execution"""
    step: int = Field(..., description="Step number")
    process_id: int = Field(..., description="Process being allocated")
    allocated_resources: List[int] = Field(..., description="Resources allocated to this process")
    remaining_available: List[int] = Field(..., description="Remaining available resources")
    explanation: str = Field(..., description="Explanation of this step")

class BankersResponse(BaseModel):
    """Response model for Banker's algorithm endpoint"""
    is_safe: bool = Field(..., description="Whether the system is in a safe state")
    safe_sequence: Optional[List[int]] = Field(
        None, 
        description="Safe sequence of process execution (if safe)"
    )
    allocation_steps: List[AllocationStep] = Field(
        ..., 
        description="Step-by-step allocation process"
    )
    need_matrix: List[List[int]] = Field(..., description="Calculated need matrix")
    total_resources: List[int] = Field(..., description="Total system resources")
    message: str = Field(..., description="Result message")

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")