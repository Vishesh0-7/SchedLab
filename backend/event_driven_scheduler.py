"""
Event-Driven CPU Scheduling with I/O Operations
Implements FCFS, SJF, SRTF, Priority, and Round Robin with global I/O events
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import heapq
from models import GanttChartEntry, ProcessMetrics

class SchedulingAlgorithm(Enum):
    FCFS = "FCFS"
    SJF = "SJF"
    SRTF = "SRTF"
    PRIORITY = "Priority"
    ROUND_ROBIN = "Round_Robin"

class EventType(Enum):
    ARRIVAL = "arrival"
    IO_REQUEST = "io_request"
    IO_COMPLETION = "io_completion"
    TIME_QUANTUM_EXPIRE = "time_quantum_expire"

@dataclass
class Process:
    """Process definition"""
    process_id: int
    arrival_time: int
    burst_time: int
    priority: Optional[int] = None
    
    # Runtime state
    remaining_time: int = None
    response_time: Optional[int] = None
    waiting_time: int = 0
    turnaround_time: int = 0
    completion_time: Optional[int] = None
    first_response: bool = True
    last_ready_time: Optional[int] = None
    
    def __post_init__(self):
        if self.remaining_time is None:
            self.remaining_time = self.burst_time

@dataclass
class IOEvent:
    """I/O event definition"""
    time: int  # Global CPU time when I/O is requested
    duration: int  # Duration of I/O operation
    
@dataclass
class Event:
    """System event for event-driven simulation"""
    time: int
    event_type: EventType
    process: Optional[Process] = None
    io_duration: Optional[int] = None
    
    def __lt__(self, other):
        # For heapq priority queue - earlier times have higher priority
        if self.time != other.time:
            return self.time < other.time
        # If same time, prioritize by event type order
        priority_order = {
            EventType.ARRIVAL: 0,
            EventType.IO_COMPLETION: 1,
            EventType.IO_REQUEST: 2,
            EventType.TIME_QUANTUM_EXPIRE: 3
        }
        return priority_order[self.event_type] < priority_order[other.event_type]

class EventDrivenScheduler:
    """Event-driven CPU scheduler with I/O support"""
    
    def __init__(self, algorithm: SchedulingAlgorithm, time_quantum: int = None):
        self.algorithm = algorithm
        self.time_quantum = time_quantum
        
        # System state
        self.current_time = 0
        self.running_process: Optional[Process] = None
        self.ready_queue: List[Process] = []
        self.io_queue: List[Tuple[Process, int]] = []  # (process, completion_time)
        self.completed_processes: List[Process] = []
        
        # Event system
        self.event_queue = []  # Priority queue of events
        self.io_events: List[IOEvent] = []
        
        # Metrics
        self.gantt_chart: List[GanttChartEntry] = []
        self.context_switches = 0
        self.cpu_idle_time = 0
        
        # Round Robin specific
        self.current_quantum_start = 0
    
    def add_io_events(self, io_events: List[IOEvent]):
        """Add I/O events to the system"""
        self.io_events = sorted(io_events, key=lambda x: x.time)
        
        # Schedule I/O request events
        for io_event in self.io_events:
            heapq.heappush(self.event_queue, Event(
                time=io_event.time,
                event_type=EventType.IO_REQUEST,
                io_duration=io_event.duration
            ))
    
    def add_process(self, process: Process):
        """Add process arrival event"""
        heapq.heappush(self.event_queue, Event(
            time=process.arrival_time,
            event_type=EventType.ARRIVAL,
            process=process
        ))
    
    def schedule_processes(self, processes: List[Process], io_events: List[IOEvent] = None) -> Dict:
        """Main scheduling function"""
        # Reset state
        self.__init__(self.algorithm, self.time_quantum)
        
        # Add processes to event queue
        for process in processes:
            self.add_process(process)
        
        # Add I/O events if provided
        if io_events:
            self.add_io_events(io_events)
        
        # Process events until all processes complete
        while self.event_queue or self.running_process or self.io_queue or self.ready_queue:
            self._process_next_event()
        
        return self._calculate_results()
    
    def _process_next_event(self):
        """Process the next event in the queue"""
        # Check for I/O completions
        self._check_io_completions()
        
        # Get next event
        if self.event_queue:
            event = heapq.heappop(self.event_queue)
            self.current_time = event.time
            
            if event.event_type == EventType.ARRIVAL:
                self._handle_arrival(event.process)
            elif event.event_type == EventType.IO_REQUEST:
                self._handle_io_request(event.io_duration)
            elif event.event_type == EventType.TIME_QUANTUM_EXPIRE:
                self._handle_time_quantum_expire()
        else:
            # No events, advance time if CPU is idle
            if not self.running_process:
                if self.io_queue:
                    # Advance to next I/O completion
                    next_io_time = min(completion_time for _, completion_time in self.io_queue)
                    self._advance_time_to(next_io_time)
                else:
                    # No processes left
                    return
    
    def _handle_arrival(self, process: Process):
        """Handle process arrival"""
        self._add_to_ready_queue(process)
        process.last_ready_time = self.current_time
        
        # Check if we need to preempt current process
        if self._should_preempt(process):
            self._preempt_current_process()
        
        # Try to schedule if CPU is idle
        if not self.running_process:
            self._schedule_next_process()
    
    def _handle_io_request(self, duration: int):
        """Handle I/O request for currently running process"""
        if self.running_process:
            # End current execution
            self._end_current_execution()
            
            # Move to I/O queue
            io_completion_time = self.current_time + duration
            self.io_queue.append((self.running_process, io_completion_time))
            
            # Add I/O to Gantt chart
            self.gantt_chart.append(GanttChartEntry(
                pid=self.running_process.process_id,
                start_time=self.current_time,
                end_time=io_completion_time,
                is_io=True
            ))
            
            self.running_process = None
            self.context_switches += 1
            
            # Schedule next process
            self._schedule_next_process()
    
    def _handle_time_quantum_expire(self):
        """Handle time quantum expiration (Round Robin only)"""
        if self.running_process and self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            # End current execution
            self._end_current_execution()
            
            # Move to ready queue if not completed
            if self.running_process.remaining_time > 0:
                self._add_to_ready_queue(self.running_process)
                self.running_process.last_ready_time = self.current_time
            else:
                self._complete_process(self.running_process)
            
            self.running_process = None
            self.context_switches += 1
            
            # Schedule next process
            self._schedule_next_process()
    
    def _check_io_completions(self):
        """Check and handle I/O completions"""
        completed_io = []
        for process, completion_time in self.io_queue:
            if completion_time <= self.current_time:
                completed_io.append((process, completion_time))
        
        for process, completion_time in completed_io:
            self.io_queue.remove((process, completion_time))
            self._add_to_ready_queue(process)
            process.last_ready_time = self.current_time
            
            # Check if we need to preempt current process
            if self._should_preempt(process):
                self._preempt_current_process()
            
            # Try to schedule if CPU is idle
            if not self.running_process:
                self._schedule_next_process()
    
    def _should_preempt(self, new_process: Process) -> bool:
        """Check if current process should be preempted"""
        if not self.running_process:
            return False
        
        if self.algorithm == SchedulingAlgorithm.SRTF:
            return new_process.remaining_time < self.running_process.remaining_time
        elif self.algorithm == SchedulingAlgorithm.PRIORITY:
            # Lower number = higher priority
            new_priority = new_process.priority if new_process.priority is not None else 999
            current_priority = self.running_process.priority if self.running_process.priority is not None else 999
            return new_priority < current_priority
        
        return False
    
    def _preempt_current_process(self):
        """Preempt currently running process"""
        if self.running_process:
            self._end_current_execution()
            
            if self.running_process.remaining_time > 0:
                self._add_to_ready_queue(self.running_process)
                self.running_process.last_ready_time = self.current_time
            else:
                self._complete_process(self.running_process)
            
            self.running_process = None
            self.context_switches += 1
    
    def _schedule_next_process(self):
        """Schedule next process from ready queue"""
        if not self.ready_queue:
            return
        
        # Select next process based on algorithm
        if self.algorithm == SchedulingAlgorithm.FCFS:
            next_process = self.ready_queue.pop(0)
        elif self.algorithm == SchedulingAlgorithm.SJF:
            # Shortest job first
            next_process = min(self.ready_queue, key=lambda p: p.remaining_time)
            self.ready_queue.remove(next_process)
        elif self.algorithm == SchedulingAlgorithm.SRTF:
            # Shortest remaining time first
            next_process = min(self.ready_queue, key=lambda p: p.remaining_time)
            self.ready_queue.remove(next_process)
        elif self.algorithm == SchedulingAlgorithm.PRIORITY:
            # Highest priority first (lowest number)
            next_process = min(self.ready_queue, key=lambda p: p.priority if p.priority is not None else 999)
            self.ready_queue.remove(next_process)
        elif self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            next_process = self.ready_queue.pop(0)
        else:
            next_process = self.ready_queue.pop(0)
        
        # Update waiting time
        if next_process.last_ready_time is not None:
            next_process.waiting_time += self.current_time - next_process.last_ready_time
        
        # Set response time if first execution
        if next_process.first_response:
            next_process.response_time = self.current_time - next_process.arrival_time
            next_process.first_response = False
        
        self.running_process = next_process
        self.current_quantum_start = self.current_time
        
        # Schedule time quantum expiration for Round Robin
        if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN and self.time_quantum:
            quantum_end_time = self.current_time + min(self.time_quantum, next_process.remaining_time)
            heapq.heappush(self.event_queue, Event(
                time=quantum_end_time,
                event_type=EventType.TIME_QUANTUM_EXPIRE
            ))
    
    def _add_to_ready_queue(self, process: Process):
        """Add process to ready queue"""
        if process not in self.ready_queue:
            self.ready_queue.append(process)
            
            # Sort ready queue based on algorithm
            if self.algorithm == SchedulingAlgorithm.SJF or self.algorithm == SchedulingAlgorithm.SRTF:
                self.ready_queue.sort(key=lambda p: p.remaining_time)
            elif self.algorithm == SchedulingAlgorithm.PRIORITY:
                self.ready_queue.sort(key=lambda p: p.priority if p.priority is not None else 999)
    
    def _end_current_execution(self):
        """End current process execution and update Gantt chart"""
        if self.running_process:
            execution_time = self.current_time - self.current_quantum_start
            
            if execution_time > 0:
                # Add to Gantt chart
                self.gantt_chart.append(GanttChartEntry(
                    pid=self.running_process.process_id,
                    start_time=self.current_quantum_start,
                    end_time=self.current_time,
                    is_io=False
                ))
                
                # Update remaining time
                self.running_process.remaining_time -= execution_time
                
                # Check if process completed
                if self.running_process.remaining_time <= 0:
                    self._complete_process(self.running_process)
                    return True
        
        return False
    
    def _complete_process(self, process: Process):
        """Mark process as completed"""
        process.completion_time = self.current_time
        process.turnaround_time = process.completion_time - process.arrival_time
        self.completed_processes.append(process)
    
    def _advance_time_to(self, target_time: int):
        """Advance current time to target time"""
        if target_time > self.current_time:
            if not self.running_process:
                # CPU is idle
                self.cpu_idle_time += target_time - self.current_time
            self.current_time = target_time
    
    def _calculate_results(self) -> Dict:
        """Calculate final metrics and results"""
        if not self.completed_processes:
            return {"error": "No processes completed"}
        
        # Calculate averages
        total_waiting = sum(p.waiting_time for p in self.completed_processes)
        total_turnaround = sum(p.turnaround_time for p in self.completed_processes)
        total_response = sum(p.response_time for p in self.completed_processes if p.response_time is not None)
        num_processes = len(self.completed_processes)
        
        avg_waiting = total_waiting / num_processes
        avg_turnaround = total_turnaround / num_processes
        avg_response = total_response / num_processes
        
        # Calculate CPU utilization
        total_time = max(p.completion_time for p in self.completed_processes)
        cpu_time = total_time - self.cpu_idle_time
        cpu_utilization = (cpu_time / total_time * 100) if total_time > 0 else 0
        
        # Create process metrics
        process_metrics = []
        for process in self.completed_processes:
            process_metrics.append(ProcessMetrics(
                pid=process.process_id,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=process.completion_time,
                turnaround_time=process.turnaround_time,
                waiting_time=process.waiting_time,
                response_time=process.response_time or 0
            ))
        
        return {
            "algorithm": self.algorithm.value,
            "gantt_chart": self.gantt_chart,
            "process_metrics": process_metrics,
            "average_waiting_time": round(avg_waiting, 2),
            "average_turnaround_time": round(avg_turnaround, 2),
            "average_response_time": round(avg_response, 2),
            "total_execution_time": total_time,
            "cpu_utilization": round(cpu_utilization, 2),
            "context_switches": self.context_switches,
            "cpu_idle_time": self.cpu_idle_time
        }


def test_event_driven_scheduler():
    """Test the event-driven scheduler"""
    
    # Create test processes
    processes = [
        Process(process_id=1, arrival_time=0, burst_time=8, priority=2),
        Process(process_id=2, arrival_time=1, burst_time=6, priority=1),
        Process(process_id=3, arrival_time=2, burst_time=4, priority=3),
        Process(process_id=4, arrival_time=3, burst_time=5, priority=2)
    ]
    
    # Create I/O events
    io_events = [
        IOEvent(time=3, duration=2),  # I/O request at time 3 for 2 units
        IOEvent(time=8, duration=1),  # I/O request at time 8 for 1 unit
        IOEvent(time=12, duration=3)  # I/O request at time 12 for 3 units
    ]
    
    # Test Round Robin with I/O
    print("=== Round Robin with Event-Driven I/O ===")
    scheduler = EventDrivenScheduler(SchedulingAlgorithm.ROUND_ROBIN, time_quantum=2)
    results = scheduler.schedule_processes(processes, io_events)
    
    print(f"Algorithm: {results['algorithm']}")
    print(f"Total Execution Time: {results['total_execution_time']}")
    print(f"CPU Utilization: {results['cpu_utilization']}%")
    print(f"Context Switches: {results['context_switches']}")
    print(f"Average Waiting Time: {results['average_waiting_time']}")
    
    print("\nGantt Chart:")
    for entry in results['gantt_chart']:
        activity = "I/O" if entry.is_io else "CPU"
        print(f"P{entry.pid} [{activity}]: {entry.start_time}-{entry.end_time}")
    
    print("\nProcess Metrics:")
    for metric in results['process_metrics']:
        print(f"P{metric.pid}: Arrival={metric.arrival_time}, Burst={metric.burst_time}, "
              f"Completion={metric.completion_time}, Turnaround={metric.turnaround_time}, "
              f"Waiting={metric.waiting_time}, Response={metric.response_time}")

if __name__ == "__main__":
    test_event_driven_scheduler()