# OS Scheduling and Banker's Algorithm Simulator - FastAPI Backend

A comprehensive FastAPI backend for simulating CPU scheduling algorithms and Banker's algorithm for deadlock avoidance.

## Features

### CPU Scheduling Algorithms
- **FCFS (First Come First Serve)**: Non-preemptive scheduling based on arrival time
- **SJF (Shortest Job First)**: Non-preemptive scheduling based on burst time
- **SRTF (Shortest Remaining Time First)**: Preemptive scheduling based on remaining burst time
- **Priority Scheduling**: Non-preemptive and preemptive priority-based scheduling
- **Round Robin**: Time quantum-based preemptive scheduling

### Banker's Algorithm
- Deadlock avoidance using resource allocation graphs
- Safe state detection
- Step-by-step allocation simulation
- Resource request validation

### Advanced Features
- **I/O Burst Support**: Handle processes with I/O operations
- **Comprehensive Metrics**: Calculate waiting time, turnaround time, response time, and CPU utilization
- **Gantt Chart Generation**: Detailed execution timeline data
- **Input Validation**: Robust error handling and data validation
- **API Documentation**: Interactive Swagger/OpenAPI documentation

## Installation

1. **Clone or download the project**
   ```bash
   cd OS_Schedular
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**
   ```bash
   python main.py
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Access the API**
   - API Server: http://localhost:8000
   - Interactive Documentation: http://localhost:8000/docs
   - Alternative Documentation: http://localhost:8000/redoc

## API Endpoints

### 1. CPU Scheduling: `POST /cpu-scheduling`

Execute CPU scheduling algorithms with comprehensive metrics.

**Request Body:**
```json
{
  "processes": [
    {
      "pid": 0,
      "arrival_time": 0,
      "burst_time": 8,
      "priority": 3,
      "io_bursts": [
        {"start": 3, "duration": 2}
      ]
    }
  ],
  "algorithm": "FCFS",
  "time_quantum": 3
}
```

**Supported Algorithms:**
- `FCFS`: First Come First Serve
- `SJF`: Shortest Job First
- `SRTF`: Shortest Remaining Time First
- `Priority`: Priority Scheduling (Non-preemptive)
- `Priority_Preemptive`: Priority Scheduling (Preemptive)
- `Round_Robin`: Round Robin (requires time_quantum)

**Response:**
```json
{
  "algorithm": "FCFS",
  "gantt_chart": [
    {
      "pid": 0,
      "start_time": 0,
      "end_time": 8,
      "is_io": false
    }
  ],
  "process_metrics": [
    {
      "pid": 0,
      "arrival_time": 0,
      "burst_time": 8,
      "completion_time": 8,
      "turnaround_time": 8,
      "waiting_time": 0,
      "response_time": 0
    }
  ],
  "average_waiting_time": 2.5,
  "average_turnaround_time": 7.5,
  "average_response_time": 1.5,
  "total_execution_time": 26,
  "cpu_utilization": 92.31
}
```

### 2. Banker's Algorithm: `POST /bankers`

Check system safety and find safe sequences.

**Request Body:**
```json
{
  "num_processes": 5,
  "num_resources": 3,
  "allocation_matrix": [
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2]
  ],
  "max_matrix": [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
  ],
  "available_resources": [3, 3, 2]
}
```

**Response:**
```json
{
  "is_safe": true,
  "safe_sequence": [1, 3, 4, 0, 2],
  "allocation_steps": [
    {
      "step": 0,
      "process_id": 1,
      "allocated_resources": [2, 0, 0],
      "remaining_available": [3, 3, 2],
      "explanation": "Process P1 can be allocated: Need[1] = [1, 2, 2] <= Work = [3, 3, 2]"
    }
  ],
  "need_matrix": [
    [7, 4, 3],
    [1, 2, 2],
    [6, 0, 0],
    [0, 1, 1],
    [4, 3, 1]
  ],
  "total_resources": [10, 5, 7],
  "message": "System is in SAFE state. Safe sequence: 1 -> 3 -> 4 -> 0 -> 2"
}
```

### 3. Algorithm Information: `GET /algorithms/info`

Get descriptions of all supported algorithms.

### 4. Health Check: `GET /`

Basic health check endpoint.

## Testing

### Automated Testing
Run the comprehensive test suite:

```bash
python test_api.py
```

This will test:
- All CPU scheduling algorithms
- Banker's algorithm with various scenarios
- Error handling and validation
- API endpoint accessibility

### Manual Testing with Sample Data

The project includes sample data files for easy testing:

**CPU Scheduling Examples:**
```bash
# Test FCFS
curl -X POST "http://localhost:8000/cpu-scheduling" \
     -H "Content-Type: application/json" \
     -d '{"processes":[{"pid":0,"arrival_time":0,"burst_time":8},{"pid":1,"arrival_time":1,"burst_time":4}],"algorithm":"FCFS"}'

# Test Round Robin
curl -X POST "http://localhost:8000/cpu-scheduling" \
     -H "Content-Type: application/json" \
     -d '{"processes":[{"pid":0,"arrival_time":0,"burst_time":8},{"pid":1,"arrival_time":1,"burst_time":4}],"algorithm":"Round_Robin","time_quantum":3}'
```

**Banker's Algorithm Example:**
```bash
curl -X POST "http://localhost:8000/bankers" \
     -H "Content-Type: application/json" \
     -d '{"num_processes":3,"num_resources":3,"allocation_matrix":[[0,1,0],[2,0,0],[3,0,2]],"max_matrix":[[7,5,3],[3,2,2],[9,0,2]],"available_resources":[3,3,2]}'
```

## File Structure

```
OS_Schedular/
├── main.py                 # FastAPI application entry point
├── models.py              # Pydantic data models and validation
├── cpu_scheduling.py      # CPU scheduling algorithms implementation
├── bankers.py            # Banker's algorithm implementation
├── utils.py              # Utility functions and error handling
├── test_api.py           # Comprehensive testing suite
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Algorithm Details

### CPU Scheduling Algorithms

1. **FCFS (First Come First Serve)**
   - Non-preemptive
   - Processes executed in arrival order
   - Simple but can cause convoy effect

2. **SJF (Shortest Job First)**
   - Non-preemptive
   - Selects process with shortest burst time
   - Optimal for minimizing average waiting time

3. **SRTF (Shortest Remaining Time First)**
   - Preemptive version of SJF
   - Can interrupt currently running process
   - Better average waiting time than SJF

4. **Priority Scheduling**
   - Lower number = higher priority
   - Available in both preemptive and non-preemptive modes
   - Can cause starvation of low-priority processes

5. **Round Robin**
   - Preemptive with fixed time quantum
   - Fair allocation of CPU time
   - Good for time-sharing systems

### Banker's Algorithm

- **Purpose**: Deadlock avoidance in resource allocation
- **Method**: Ensures system always remains in safe state
- **Safe State**: All processes can complete with available resources
- **Safe Sequence**: Order of process execution that avoids deadlock

## Performance Metrics

### CPU Scheduling Metrics
- **Waiting Time**: Time spent waiting in ready queue
- **Turnaround Time**: Total time from arrival to completion
- **Response Time**: Time from arrival to first CPU allocation
- **CPU Utilization**: Percentage of time CPU is busy

### Banker's Algorithm Metrics
- **Safety Status**: Whether system is in safe or unsafe state
- **Safe Sequence**: Order of process execution if safe
- **Resource Allocation Steps**: Detailed execution trace

## Error Handling

The API provides comprehensive error handling:

- **Input Validation**: Validates all input parameters
- **Range Checking**: Ensures values are within valid ranges
- **Consistency Checking**: Validates relationships between data
- **Descriptive Errors**: Clear error messages for debugging

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is for educational purposes and demonstrates OS scheduling concepts.

## Support

For questions or issues:
1. Check the interactive API documentation at `/docs`
2. Run the test suite to verify functionality
3. Review the sample data for proper input format