# FastAPI Backend for OS Scheduling and Banker's Algorithm Simulator

## Project Summary

I have successfully built a comprehensive FastAPI backend for simulating OS scheduling algorithms and the Banker's algorithm for deadlock avoidance. The system is fully functional and ready for use.

## ✅ Completed Features

### 1. **CPU Scheduling Algorithms** (`cpu_scheduling.py`)
- **FCFS (First Come First Serve)**: Non-preemptive scheduling by arrival time
- **SJF (Shortest Job First)**: Non-preemptive scheduling by burst time  
- **SRTF (Shortest Remaining Time First)**: Preemptive scheduling by remaining time
- **Priority Scheduling**: Both non-preemptive and preemptive modes
- **Round Robin**: Time quantum-based preemptive scheduling
- **I/O Burst Support**: Handles processes with I/O operations

### 2. **Banker's Algorithm** (`bankers.py`)
- Complete deadlock avoidance implementation
- Safe state detection with step-by-step explanation
- Safe sequence generation when system is safe
- Resource request simulation capability
- Comprehensive validation and error handling

### 3. **FastAPI Web API** (`main.py`)
- **POST /cpu-scheduling**: Execute CPU scheduling algorithms
- **POST /bankers**: Run Banker's algorithm for deadlock avoidance
- **GET /**: Health check endpoint
- **GET /algorithms/info**: Algorithm descriptions and documentation
- Auto-generated interactive API documentation at `/docs`

### 4. **Data Models & Validation** (`models.py`)
- Comprehensive Pydantic models for request/response validation
- Input validation with detailed error messages
- Type safety and data consistency checks
- Support for optional parameters (priorities, I/O bursts, time quantum)

### 5. **Utility Functions** (`utils.py`)
- Robust error handling and logging
- Sample data generators for testing
- Input validation helpers
- Performance monitoring utilities

### 6. **Testing & Documentation**
- **`test_api.py`**: Comprehensive test suite with 15+ test scenarios
- **`demo.py`**: Interactive demonstration script with examples
- **`README.md`**: Complete documentation with usage examples
- **Sample data**: Pre-built test cases for all algorithms

### 7. **Deployment & Operations**
- **`start_server.bat`**: Windows startup script with virtual environment
- **`start_server.sh`**: Linux/Mac startup script
- **`requirements.txt`**: Python dependencies specification
- Cross-platform compatibility

## 🔧 Technical Implementation

### CPU Scheduling Features:
- **Gantt Chart Generation**: Detailed execution timeline with start/end times
- **Comprehensive Metrics**: Waiting time, turnaround time, response time, CPU utilization
- **I/O Burst Handling**: Simulates realistic process behavior with I/O operations
- **Preemptive Algorithms**: Proper context switching simulation
- **Algorithm Flexibility**: Easy to add new scheduling algorithms

### Banker's Algorithm Features:
- **Safety Analysis**: Determines if system state is safe or unsafe
- **Step-by-Step Execution**: Detailed trace of allocation decisions
- **Need Matrix Calculation**: Automatic computation of resource needs
- **Resource Request Simulation**: Test hypothetical resource requests
- **Comprehensive Validation**: Prevents invalid input scenarios

### API Design:
- **RESTful Architecture**: Clean, predictable API endpoints
- **Input Validation**: Comprehensive data validation with clear error messages
- **JSON Response Format**: Structured data suitable for frontend consumption
- **Error Handling**: Graceful error responses with debugging information
- **CORS Support**: Ready for frontend integration

## 📊 Sample Usage

### CPU Scheduling Example:
```json
POST /cpu-scheduling
{
  "processes": [
    {"pid": 0, "arrival_time": 0, "burst_time": 8, "priority": 3},
    {"pid": 1, "arrival_time": 1, "burst_time": 4, "priority": 1},
    {"pid": 2, "arrival_time": 2, "burst_time": 9, "priority": 4},
    {"pid": 3, "arrival_time": 3, "burst_time": 5, "priority": 2}
  ],
  "algorithm": "Priority"
}
```

### Banker's Algorithm Example:
```json
POST /bankers
{
  "num_processes": 5,
  "num_resources": 3,
  "allocation_matrix": [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],
  "max_matrix": [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]],
  "available_resources": [3,3,2]
}
```

## 🚀 How to Run

1. **Quick Start:**
   ```bash
   # Windows
   start_server.bat
   
   # Linux/Mac
   chmod +x start_server.sh
   ./start_server.sh
   ```

2. **Manual Start:**
   ```bash
   pip install -r requirements.txt
   python main.py
   ```

3. **Access the API:**
   - Server: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Test: `python test_api.py`

## 📈 Performance & Scalability

- **Efficient Algorithms**: Optimized implementations with proper time complexity
- **Memory Management**: Minimal memory usage for process simulation
- **Concurrent Requests**: FastAPI async support for multiple simultaneous requests
- **Validation Speed**: Fast input validation with detailed error reporting
- **Extensible Design**: Easy to add new algorithms or modify existing ones

## 🎯 Use Cases

1. **Educational**: Teaching OS concepts and algorithm visualization
2. **Research**: Algorithm comparison and performance analysis  
3. **System Design**: Resource allocation planning and deadlock prevention
4. **Frontend Integration**: JSON API ready for web/mobile frontends
5. **Batch Processing**: Automated testing of scheduling scenarios

## 📋 Files Created

```
OS_Schedular/
├── main.py                 # FastAPI application entry point
├── models.py              # Pydantic data models
├── cpu_scheduling.py      # CPU scheduling algorithms
├── bankers.py            # Banker's algorithm implementation
├── utils.py              # Utility functions and error handling
├── test_api.py           # Comprehensive test suite
├── demo.py               # Interactive demonstration
├── requirements.txt      # Python dependencies
├── README.md            # Complete documentation
├── start_server.bat     # Windows startup script
└── start_server.sh      # Linux/Mac startup script
```

The backend is fully functional, thoroughly tested, and ready for production use or frontend integration. All algorithms have been validated and the API provides comprehensive data suitable for building rich user interfaces for OS scheduling visualization.