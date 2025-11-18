"""
OS Scheduling and Banker's Algorithm Simulator - FastAPI Backend
Main application entry point
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import CPUSchedulingRequest, CPUSchedulingResponse, BankersRequest, BankersResponse
from cpu_scheduling import CPUScheduler
from bankers import BankersAlgorithm
from utils import handle_error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="OS Scheduling and Banker's Algorithm Simulator",
    description="A comprehensive backend for simulating CPU scheduling algorithms and Banker's algorithm for deadlock avoidance",
    version="1.0.0"
)

# Add CORS middleware for frontend compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "OS Scheduling and Banker's Algorithm Simulator API",
        "version": "1.0.0",
        "endpoints": ["/cpu-scheduling", "/bankers"],
        "status": "running"
    }

@app.post("/cpu-scheduling", response_model=CPUSchedulingResponse)
async def cpu_scheduling(request: CPUSchedulingRequest):
    """
    CPU Scheduling Algorithms Endpoint
    
    Supports: FCFS, SJF, SRTF, Priority (preemptive/non-preemptive), Round Robin
    
    Args:
        request: CPUSchedulingRequest containing processes data and algorithm type
        
    Returns:
        CPUSchedulingResponse with Gantt chart, metrics, and timing data
    """
    try:
        logger.info(f"Processing CPU scheduling request for algorithm: {request.algorithm}")
        
        scheduler = CPUScheduler()
        result = scheduler.schedule(request)
        
        logger.info(f"Successfully processed {len(request.processes)} processes")
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in CPU scheduling: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in CPU scheduling: {str(e)}")
        raise HTTPException(status_code=500, detail=handle_error(e))

@app.post("/bankers", response_model=BankersResponse)
async def bankers_algorithm(request: BankersRequest):
    """
    Banker's Algorithm for Deadlock Avoidance
    
    Determines if the system is in a safe state and provides safe sequence
    
    Args:
        request: BankersRequest with allocation matrix, max matrix, and available resources
        
    Returns:
        BankersResponse with safe sequence and step-by-step allocation details
    """
    try:
        logger.info("Processing Banker's algorithm request")
        
        banker = BankersAlgorithm()
        result = banker.check_safety(request)
        
        logger.info(f"Banker's algorithm completed. Safe state: {result.is_safe}")
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in Banker's algorithm: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in Banker's algorithm: {str(e)}")
        raise HTTPException(status_code=500, detail=handle_error(e))

@app.get("/algorithms/info")
async def get_algorithms_info():
    """Get information about supported algorithms"""
    return {
        "cpu_scheduling": {
            "algorithms": ["FCFS", "SJF", "SRTF", "Priority", "Priority_Preemptive", "Round_Robin"],
            "description": {
                "FCFS": "First Come First Serve - Non-preemptive",
                "SJF": "Shortest Job First - Non-preemptive", 
                "SRTF": "Shortest Remaining Time First - Preemptive",
                "Priority": "Priority Scheduling - Non-preemptive",
                "Priority_Preemptive": "Priority Scheduling - Preemptive",
                "Round_Robin": "Round Robin with time quantum"
            }
        },
        "bankers": {
            "description": "Deadlock avoidance algorithm using resource allocation graph"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)