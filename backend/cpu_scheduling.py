"""
CPU Scheduling Algorithms Implementation with I/O Support
Supports: FCFS, SJF, SRTF, Priority (preemptive/non-preemptive), Round Robin
"""

from typing import List, Dict, Tuple
from models import (
    CPUSchedulingRequest, CPUSchedulingResponse, Process, 
    GanttChartEntry, ProcessMetrics, SchedulingAlgorithm
)
import copy

class ProcessState:
    """Track runtime state of a process"""
    def __init__(self, process: Process):
        self.process = process
        self.remaining_burst = process.burst_time
        self.next_io_index = 0
        self.response_time = None
        self.last_ready_time = None
        self.total_waiting_time = 0

class CPUScheduler:
    """Main CPU scheduling class implementing various algorithms"""
    
    def __init__(self):
        self.gantt_chart = []
        self.process_metrics = []
        self.current_time = 0
        self.ready_queue = []
        self.blocked_queue = []
        self.completed_processes = set()
    
    def schedule(self, request: CPUSchedulingRequest) -> CPUSchedulingResponse:
        """
        Main scheduling method that delegates to specific algorithms
        
        Args:
            request: CPUSchedulingRequest with processes and algorithm type
            
        Returns:
            CPUSchedulingResponse with results
        """
        # Reset state
        self.gantt_chart = []
        self.process_metrics = []
        self.current_time = 0
        self.ready_queue = []
        self.blocked_queue = []
        self.completed_processes = set()
        
        # Create working copy of processes
        processes = [copy.deepcopy(p) for p in request.processes]
        
        # Route to appropriate algorithm
        if request.io_events and len(request.io_events) > 0:
            # Use event-driven scheduling for global I/O events
            self._event_driven_schedule(processes, request.algorithm, request.time_quantum, request.io_events)
        elif request.algorithm == SchedulingAlgorithm.FCFS:
            self._fcfs(processes)
        elif request.algorithm == SchedulingAlgorithm.SJF:
            self._sjf(processes)
        elif request.algorithm == SchedulingAlgorithm.SRTF:
            self._srtf(processes)
        elif request.algorithm == SchedulingAlgorithm.PRIORITY:
            self._priority_non_preemptive(processes)
        elif request.algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE:
            self._priority_preemptive(processes)
        elif request.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            self._round_robin(processes, request.time_quantum)
        else:
            raise ValueError(f"Unknown algorithm: {request.algorithm}")
        
        # Merge consecutive Gantt chart entries for the same process
        self._merge_gantt_entries()
        
        return self._calculate_response(request.algorithm.value)
    
    def _event_driven_schedule(self, processes: List[Process], algorithm: SchedulingAlgorithm, 
                             time_quantum: int, io_events: List) -> None:
        """Event-driven scheduling with global I/O events and CPU idle time tracking"""
        import heapq
        
        # Event types
        class EventType:
            ARRIVAL = "arrival"
            IO_START = "io_start"
            IO_END = "io_end"
            TIME_QUANTUM_END = "time_quantum_end"
        
        class Event:
            def __init__(self, time: int, event_type: str, data: dict = None):
                self.time = time
                self.event_type = event_type
                self.data = data or {}
            
            def __lt__(self, other):
                # Priority: earlier time, then by event type priority
                if self.time != other.time:
                    return self.time < other.time
                priority = {
                    EventType.ARRIVAL: 0,
                    EventType.IO_END: 1,
                    EventType.IO_START: 2,
                    EventType.TIME_QUANTUM_END: 3
                }
                return priority.get(self.event_type, 4) < priority.get(other.event_type, 4)
        
        # Initialize state
        event_queue = []
        ready_queue = []
        blocked_queue = []  # [(process_state, io_end_time)]
        completed_processes = set()
        current_process = None
        process_states = {}
        last_execution_start = 0
        cpu_idle_start = None
        
        # Create process states
        for p in processes:
            process_states[p.pid] = {
                'process': p,
                'remaining_time': p.burst_time,
                'response_time': None,
                'first_run': True,
                'last_ready_time': None,
                'total_waiting_time': 0,
                'completion_time': None
            }
        
        # Schedule process arrivals
        for p in processes:
            heapq.heappush(event_queue, Event(p.arrival_time, EventType.ARRIVAL, {"pid": p.pid}))
        
        # Schedule I/O events
        for io_event in io_events:
            heapq.heappush(event_queue, Event(io_event.time, EventType.IO_START, {"duration": io_event.duration}))
        
        # Main event processing loop
        while True:
            # Check if we're done
            if (not event_queue and not current_process and 
                not ready_queue and not blocked_queue):
                break
            
            # Get next event time or advance for I/O completion
            next_event_time = None
            if event_queue:
                next_event_time = event_queue[0].time
            
            # Check for I/O completions
            io_completions = []
            if blocked_queue:
                earliest_io = min(end_time for _, end_time in blocked_queue)
                if next_event_time is None or earliest_io <= next_event_time:
                    next_event_time = earliest_io
                    io_completions = [(state, end_time) for state, end_time in blocked_queue 
                                    if end_time == earliest_io]
            
            # If no events and no I/O completions, but have current process, finish it
            if next_event_time is None and current_process:
                finish_time = self.current_time + current_process['remaining_time']
                self._add_gantt_entry(current_process['process'].pid, last_execution_start, finish_time, False)
                current_process['remaining_time'] = 0
                current_process['completion_time'] = finish_time
                completed_processes.add(current_process['process'].pid)
                self.current_time = finish_time
                current_process = None
                continue
            
            # If no events at all, we're done
            if next_event_time is None:
                break
            
            # Handle CPU idle time if advancing time while no process is running
            if not current_process and self.current_time < next_event_time:
                if cpu_idle_start is None:
                    cpu_idle_start = self.current_time
            
            # Advance time to next event
            if current_process and self.current_time < next_event_time:
                # Process is running, execute until next event or completion
                execution_time = next_event_time - self.current_time
                if execution_time >= current_process['remaining_time']:
                    # Process completes before next event
                    finish_time = self.current_time + current_process['remaining_time']
                    self._add_gantt_entry(current_process['process'].pid, last_execution_start, finish_time, False)
                    current_process['remaining_time'] = 0
                    current_process['completion_time'] = finish_time
                    completed_processes.add(current_process['process'].pid)
                    self.current_time = finish_time
                    current_process = None
                    continue
                else:
                    # Process runs until next event
                    self._add_gantt_entry(current_process['process'].pid, last_execution_start, next_event_time, False)
                    current_process['remaining_time'] -= execution_time
            
            # Add idle time if CPU was idle
            if cpu_idle_start is not None and self.current_time < next_event_time:
                self._add_gantt_entry(-1, cpu_idle_start, next_event_time, False)
                cpu_idle_start = None
            
            self.current_time = next_event_time
            
            # Handle I/O completions first
            for state, _ in io_completions:
                blocked_queue.remove((state, _))
                state['last_ready_time'] = self.current_time
                self._add_to_ready_queue_by_algorithm(ready_queue, state, algorithm)
            
            # Handle other events
            if event_queue and event_queue[0].time == self.current_time:
                event = heapq.heappop(event_queue)
                
                if event.event_type == EventType.ARRIVAL:
                    pid = event.data["pid"]
                    state = process_states[pid]
                    state['last_ready_time'] = self.current_time
                    self._add_to_ready_queue_by_algorithm(ready_queue, state, algorithm)
                
                elif event.event_type == EventType.IO_START:
                    if current_process:
                        duration = event.data["duration"]
                        # Move current process to blocked queue
                        io_end_time = self.current_time + duration
                        blocked_queue.append((current_process, io_end_time))
                        
                        # Add I/O to Gantt chart
                        self._add_gantt_entry(current_process['process'].pid, self.current_time, io_end_time, True)
                        
                        current_process = None
                
                elif event.event_type == EventType.TIME_QUANTUM_END:
                    if current_process and algorithm == SchedulingAlgorithm.ROUND_ROBIN:
                        if current_process['remaining_time'] > 0:
                            current_process['last_ready_time'] = self.current_time
                            self._add_to_ready_queue_by_algorithm(ready_queue, current_process, algorithm)
                        else:
                            current_process['completion_time'] = self.current_time
                            completed_processes.add(current_process['process'].pid)
                        current_process = None
            
            # Schedule next process if CPU is idle
            if not current_process and ready_queue:
                # End idle period
                if cpu_idle_start is not None:
                    if cpu_idle_start < self.current_time:
                        self._add_gantt_entry(-1, cpu_idle_start, self.current_time, False)
                    cpu_idle_start = None
                
                # Get next process
                current_process = self._get_next_process(ready_queue, algorithm)
                
                # Update waiting time
                if current_process['last_ready_time'] is not None:
                    current_process['total_waiting_time'] += self.current_time - current_process['last_ready_time']
                
                # Set response time if first run
                if current_process['first_run']:
                    current_process['response_time'] = self.current_time - current_process['process'].arrival_time
                    current_process['first_run'] = False
                
                last_execution_start = self.current_time
                
                # Schedule time quantum end for Round Robin
                if algorithm == SchedulingAlgorithm.ROUND_ROBIN and time_quantum:
                    quantum_end_time = self.current_time + min(time_quantum, current_process['remaining_time'])
                    heapq.heappush(event_queue, Event(quantum_end_time, EventType.TIME_QUANTUM_END, {}))
            
            # Start idle period if no process and no ready queue
            elif not current_process and not ready_queue and cpu_idle_start is None:
                cpu_idle_start = self.current_time
        
        # Calculate final metrics
        self._calculate_event_driven_metrics(process_states, completed_processes)
    
    def _add_gantt_entry(self, pid: int, start_time: int, end_time: int, is_io: bool):
        """Add entry to Gantt chart"""
        if start_time < end_time:  # Only add valid entries
            self.gantt_chart.append(GanttChartEntry(
                pid=pid,
                start_time=start_time,
                end_time=end_time,
                is_io=is_io
            ))
    
    def _add_to_ready_queue_by_algorithm(self, ready_queue: List, state: dict, algorithm: SchedulingAlgorithm):
        """Add process to ready queue based on algorithm"""
        ready_queue.append(state)
        
        if algorithm == SchedulingAlgorithm.SJF or algorithm == SchedulingAlgorithm.SRTF:
            ready_queue.sort(key=lambda s: s['remaining_time'])
        elif algorithm in [SchedulingAlgorithm.PRIORITY, SchedulingAlgorithm.PRIORITY_PREEMPTIVE]:
            ready_queue.sort(key=lambda s: s['process'].priority or 999)
    
    def _get_next_process(self, ready_queue: List, algorithm: SchedulingAlgorithm) -> dict:
        """Get next process from ready queue"""
        if algorithm == SchedulingAlgorithm.FCFS or algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            return ready_queue.pop(0)
        elif algorithm == SchedulingAlgorithm.SJF or algorithm == SchedulingAlgorithm.SRTF:
            return ready_queue.pop(0)  # Already sorted
        elif algorithm in [SchedulingAlgorithm.PRIORITY, SchedulingAlgorithm.PRIORITY_PREEMPTIVE]:
            return ready_queue.pop(0)  # Already sorted
        else:
            return ready_queue.pop(0)
    
    def _should_preempt_current(self, current: dict, new: dict, algorithm: SchedulingAlgorithm) -> bool:
        """Check if current process should be preempted"""
        if not current:
            return True
        
        if algorithm == SchedulingAlgorithm.SRTF:
            return new['remaining_time'] < current['remaining_time']
        elif algorithm == SchedulingAlgorithm.PRIORITY_PREEMPTIVE:
            current_priority = current['process'].priority or 999
            new_priority = new['process'].priority or 999
            return new_priority < current_priority
        
        return False
    
    def _start_process_execution(self, state: dict, algorithm: SchedulingAlgorithm, time_quantum: int, event_queue: List):
        """Start executing a process"""
        import heapq
        
        # Event class (redefined locally for scope)
        class Event:
            def __init__(self, time: int, event_type: str, data: dict = None):
                self.time = time
                self.event_type = event_type
                self.data = data or {}
            
            def __lt__(self, other):
                if self.time != other.time:
                    return self.time < other.time
                priority = {"arrival": 0, "io_end": 1, "io_start": 2, "time_quantum_end": 3}
                return priority.get(self.event_type, 4) < priority.get(other.event_type, 4)
        
        # Update waiting time
        if state['last_ready_time'] is not None:
            state['total_waiting_time'] += self.current_time - state['last_ready_time']
        
        # Set response time if first run
        if state['first_run']:
            state['response_time'] = self.current_time - state['process'].arrival_time
            state['first_run'] = False
        
        # For Round Robin, schedule time quantum end
        if algorithm == SchedulingAlgorithm.ROUND_ROBIN and time_quantum:
            quantum_end_time = self.current_time + min(time_quantum, state['remaining_time'])
            heapq.heappush(event_queue, Event(quantum_end_time, "time_quantum_end", {}))
    
    def _end_current_execution(self, state: dict, start_time: int):
        """End current process execution"""
        execution_time = self.current_time - start_time
        
        if execution_time > 0:
            self.gantt_chart.append(GanttChartEntry(
                pid=state['process'].pid,
                start_time=start_time,
                end_time=self.current_time,
                is_io=False
            ))
            
            state['remaining_time'] -= execution_time
    
    def _complete_process(self, state: dict, completed_processes: set):
        """Complete a process"""
        completion_time = self.current_time
        state['completion_time'] = completion_time
        completed_processes.add(state['process'].pid)
    
    def _calculate_event_driven_metrics(self, process_states: dict, completed_processes: set):
        """Calculate metrics for event-driven scheduling"""
        self.process_metrics = []
        
        for pid in completed_processes:
            state = process_states[pid]
            process = state['process']
            completion_time = state['completion_time']
            turnaround_time = completion_time - process.arrival_time
            
            self.process_metrics.append(ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=completion_time,
                turnaround_time=turnaround_time,
                waiting_time=state['total_waiting_time'],
                response_time=state['response_time'] or 0
            ))
    
    def _fcfs(self, processes: List[Process]):
        """First Come First Serve - Non-preemptive"""
        # Sort by arrival time
        processes.sort(key=lambda p: p.arrival_time)
        
        for process in processes:
            # Add CPU idle time if needed
            if self.current_time < process.arrival_time:
                # CPU is idle from current_time to process.arrival_time
                self.gantt_chart.append(GanttChartEntry(
                    pid=-1,  # CPU idle
                    start_time=self.current_time,
                    end_time=process.arrival_time,
                    is_io=False
                ))
                self.current_time = process.arrival_time
            
            start_time = self.current_time
            
            # Simple execution without I/O (no I/O events in this path)
            self.gantt_chart.append(GanttChartEntry(
                pid=process.pid,
                start_time=start_time,
                end_time=start_time + process.burst_time,
                is_io=False
            ))
            self.current_time = start_time + process.burst_time
            
            # Calculate metrics for this process
            completion_time = self.current_time
            turnaround_time = completion_time - process.arrival_time
            waiting_time = turnaround_time - process.burst_time
            response_time = start_time - process.arrival_time
            
            self.process_metrics.append(ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=completion_time,
                turnaround_time=turnaround_time,
                waiting_time=waiting_time,
                response_time=response_time
            ))
    
    def _sjf(self, processes: List[Process]):
        """Shortest Job First - Non-preemptive"""
        completed = set()
        ready_queue = []
        
        while len(completed) < len(processes):
            # Add arrived processes to ready queue
            for process in processes:
                if (process.pid not in completed and 
                    process not in ready_queue and 
                    process.arrival_time <= self.current_time):
                    ready_queue.append(process)
            
            if not ready_queue:
                # No process ready, jump to next arrival and add CPU idle time
                next_arrival = min(
                    p.arrival_time for p in processes 
                    if p.pid not in completed and p.arrival_time > self.current_time
                )
                if next_arrival > self.current_time:
                    # Add CPU idle time
                    self.gantt_chart.append(GanttChartEntry(
                        pid=-1,  # CPU idle
                        start_time=self.current_time,
                        end_time=next_arrival,
                        is_io=False
                    ))
                self.current_time = next_arrival
                continue
            
            # Select process with shortest burst time
            process = min(ready_queue, key=lambda p: p.burst_time)
            ready_queue.remove(process)
            
            start_time = self.current_time
            
            # Execute process (no I/O events in this path)
            self.gantt_chart.append(GanttChartEntry(
                pid=process.pid,
                start_time=start_time,
                end_time=start_time + process.burst_time,
                is_io=False
            ))
            self.current_time = start_time + process.burst_time
            
            completed.add(process.pid)
            
            # Calculate metrics
            completion_time = self.current_time
            turnaround_time = completion_time - process.arrival_time
            waiting_time = turnaround_time - process.burst_time
            response_time = start_time - process.arrival_time
            
            self.process_metrics.append(ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=completion_time,
                turnaround_time=turnaround_time,
                waiting_time=waiting_time,
                response_time=response_time
            ))
    
    def _srtf(self, processes: List[Process]):
        """Shortest Remaining Time First - Preemptive"""
        # Create process state tracking
        process_state = {}
        for p in processes:
            process_state[p.pid] = {
                'process': p,
                'remaining_time': p.burst_time,
                'first_run': True,
                'response_time': None
            }
        
        completed = set()
        
        while len(completed) < len(processes):
            # Get available processes
            available = []
            for pid, state in process_state.items():
                if (pid not in completed and 
                    state['process'].arrival_time <= self.current_time and
                    state['remaining_time'] > 0):
                    available.append((pid, state))
            
            if not available:
                # Jump to next arrival time
                next_arrival = min(
                    state['process'].arrival_time 
                    for state in process_state.values()
                    if state['process'].pid not in completed and 
                    state['process'].arrival_time > self.current_time
                )
                self.current_time = next_arrival
                continue
            
            # Select process with shortest remaining time
            current_pid, current_state = min(available, key=lambda x: x[1]['remaining_time'])
            
            # Record response time on first run
            if current_state['first_run']:
                current_state['response_time'] = self.current_time - current_state['process'].arrival_time
                current_state['first_run'] = False
            
            # Execute for 1 time unit (or until completion)
            start_time = self.current_time
            execution_time = min(1, current_state['remaining_time'])
            
            self.gantt_chart.append(GanttChartEntry(
                pid=current_pid,
                start_time=start_time,
                end_time=start_time + execution_time
            ))
            
            self.current_time += execution_time
            current_state['remaining_time'] -= execution_time
            
            # Check if process completed
            if current_state['remaining_time'] == 0:
                completed.add(current_pid)
                process = current_state['process']
                
                completion_time = self.current_time
                turnaround_time = completion_time - process.arrival_time
                waiting_time = turnaround_time - process.burst_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=process.pid,
                    arrival_time=process.arrival_time,
                    burst_time=process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=waiting_time,
                    response_time=current_state['response_time']
                ))
        
        # Merge consecutive entries for same process
        self._merge_gantt_entries()
    
    def _priority_non_preemptive(self, processes: List[Process]):
        """Priority Scheduling - Non-preemptive"""
        # Validate all processes have priority
        for p in processes:
            if p.priority is None:
                raise ValueError(f"Process {p.pid} missing priority for Priority scheduling")
        
        completed = set()
        ready_queue = []
        
        while len(completed) < len(processes):
            # Add arrived processes to ready queue
            for process in processes:
                if (process.pid not in completed and 
                    process not in ready_queue and 
                    process.arrival_time <= self.current_time):
                    ready_queue.append(process)
            
            if not ready_queue:
                # Jump to next arrival and add CPU idle time
                next_arrival = min(
                    p.arrival_time for p in processes 
                    if p.pid not in completed and p.arrival_time > self.current_time
                )
                if next_arrival > self.current_time:
                    # Add CPU idle time
                    self.gantt_chart.append(GanttChartEntry(
                        pid=-1,  # CPU idle
                        start_time=self.current_time,
                        end_time=next_arrival,
                        is_io=False
                    ))
                self.current_time = next_arrival
                continue
            
            # Select highest priority process (lower number = higher priority)
            process = min(ready_queue, key=lambda p: p.priority)
            ready_queue.remove(process)
            
            start_time = self.current_time
            
            # Execute process (no I/O events in this path)
            self.gantt_chart.append(GanttChartEntry(
                pid=process.pid,
                start_time=start_time,
                end_time=start_time + process.burst_time,
                is_io=False
            ))
            self.current_time = start_time + process.burst_time
            
            completed.add(process.pid)
            
            # Calculate metrics
            completion_time = self.current_time
            turnaround_time = completion_time - process.arrival_time
            waiting_time = turnaround_time - process.burst_time
            response_time = start_time - process.arrival_time
            
            self.process_metrics.append(ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=completion_time,
                turnaround_time=turnaround_time,
                waiting_time=waiting_time,
                response_time=response_time
            ))
    
    def _priority_preemptive(self, processes: List[Process]):
        """Priority Scheduling - Preemptive"""
        # Validate all processes have priority
        for p in processes:
            if p.priority is None:
                raise ValueError(f"Process {p.pid} missing priority for Priority Preemptive scheduling")
        
        # Create process state tracking
        process_state = {}
        for p in processes:
            process_state[p.pid] = {
                'process': p,
                'remaining_time': p.burst_time,
                'first_run': True,
                'response_time': None
            }
        
        completed = set()
        
        while len(completed) < len(processes):
            # Get available processes
            available = []
            for pid, state in process_state.items():
                if (pid not in completed and 
                    state['process'].arrival_time <= self.current_time and
                    state['remaining_time'] > 0):
                    available.append((pid, state))
            
            if not available:
                # Jump to next arrival time
                next_arrival = min(
                    state['process'].arrival_time 
                    for state in process_state.values()
                    if state['process'].pid not in completed and 
                    state['process'].arrival_time > self.current_time
                )
                self.current_time = next_arrival
                continue
            
            # Select highest priority process (lower number = higher priority)
            current_pid, current_state = min(available, key=lambda x: x[1]['process'].priority)
            
            # Record response time on first run
            if current_state['first_run']:
                current_state['response_time'] = self.current_time - current_state['process'].arrival_time
                current_state['first_run'] = False
            
            # Execute for 1 time unit (or until completion)
            start_time = self.current_time
            execution_time = min(1, current_state['remaining_time'])
            
            self.gantt_chart.append(GanttChartEntry(
                pid=current_pid,
                start_time=start_time,
                end_time=start_time + execution_time
            ))
            
            self.current_time += execution_time
            current_state['remaining_time'] -= execution_time
            
            # Check if process completed
            if current_state['remaining_time'] == 0:
                completed.add(current_pid)
                process = current_state['process']
                
                completion_time = self.current_time
                turnaround_time = completion_time - process.arrival_time
                waiting_time = turnaround_time - process.burst_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=process.pid,
                    arrival_time=process.arrival_time,
                    burst_time=process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=waiting_time,
                    response_time=current_state['response_time']
                ))
        
        # Merge consecutive entries for same process
        self._merge_gantt_entries()
    
    def _round_robin(self, processes: List[Process], time_quantum: int):
        """Round Robin with time quantum and I/O support"""
        # Create process state tracking
        process_state = {}
        for p in processes:
            process_state[p.pid] = {
                'process': p,
                'remaining_time': p.burst_time,
                'first_run': True,
                'response_time': None,
                'cpu_time_used': 0,  # Track CPU time for I/O timing
                'next_io_index': 0,  # Track next I/O burst
                'total_waiting_time': 0,
                'last_ready_time': None
            }

        ready_queue: List[int] = []
        blocked_queue: List[Tuple[int, int]] = []  # (pid, io_end_time)
        completed = set()

        while len(completed) < len(processes):
            # Check for I/O completions and move back to ready queue
            completed_io = []
            for pid, io_end_time in blocked_queue:
                if self.current_time >= io_end_time:
                    completed_io.append((pid, io_end_time))
            
            for pid, io_end_time in completed_io:
                blocked_queue.remove((pid, io_end_time))
                ready_queue.append(pid)
                process_state[pid]['last_ready_time'] = self.current_time
                
                # Add I/O to Gantt chart
                io_duration = self._get_current_io_duration(process_state[pid])
                self.gantt_chart.append(GanttChartEntry(
                    pid=pid,
                    start_time=io_end_time - io_duration,
                    end_time=io_end_time,
                    is_io=True
                ))

            # Add newly arrived processes to ready queue
            for p in processes:
                if (p.pid not in completed and 
                    p.pid not in ready_queue and 
                    p.pid not in [pid for pid, _ in blocked_queue] and
                    p.arrival_time <= self.current_time):
                    ready_queue.append(p.pid)
                    if process_state[p.pid]['last_ready_time'] is None:
                        process_state[p.pid]['last_ready_time'] = self.current_time

            if not ready_queue:
                # Find next event (arrival or I/O completion)
                next_events = []
                
                # Check future arrivals
                for p in processes:
                    if p.pid not in completed and p.arrival_time > self.current_time:
                        next_events.append(p.arrival_time)
                
                # Check I/O completions
                for _, io_end_time in blocked_queue:
                    next_events.append(io_end_time)
                
                if next_events:
                    self.current_time = min(next_events)
                    continue
                else:
                    break

            # Get next process from ready queue
            current_pid = ready_queue.pop(0)
            current_state = process_state[current_pid]

            # If already completed (race condition), skip
            if current_pid in completed:
                continue

            # Record response time on first run
            if current_state['first_run']:
                current_state['response_time'] = self.current_time - current_state['process'].arrival_time
                current_state['first_run'] = False

            # Calculate waiting time since last ready
            if current_state['last_ready_time'] is not None:
                current_state['total_waiting_time'] += self.current_time - current_state['last_ready_time']

            # Check for I/O interrupt during execution
            execution_time = min(time_quantum, current_state['remaining_time'])
            io_interrupt_time = self._check_io_interrupt(current_state, execution_time)
            
            if io_interrupt_time is not None and io_interrupt_time < execution_time:
                execution_time = io_interrupt_time
                io_interrupt = True
            else:
                io_interrupt = False

            # Guard against non-positive execution_time
            if execution_time <= 0:
                completed.add(current_pid)
                continue

            # Execute the process
            start_time = self.current_time
            self.gantt_chart.append(GanttChartEntry(
                pid=current_pid,
                start_time=start_time,
                end_time=start_time + execution_time,
                is_io=False
            ))

            self.current_time += execution_time
            current_state['remaining_time'] -= execution_time
            current_state['cpu_time_used'] += execution_time

            # Handle I/O interrupt
            if io_interrupt:
                # Move to blocked queue
                io_duration = self._get_io_duration_for_process(current_state)
                io_end_time = self.current_time + io_duration
                blocked_queue.append((current_pid, io_end_time))
                current_state['next_io_index'] += 1
            
            # Check if process completed
            elif current_state['remaining_time'] == 0:
                completed.add(current_pid)
                process = current_state['process']
                
                completion_time = self.current_time
                turnaround_time = completion_time - process.arrival_time
                waiting_time = current_state['total_waiting_time']

                self.process_metrics.append(ProcessMetrics(
                    pid=process.pid,
                    arrival_time=process.arrival_time,
                    burst_time=process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=waiting_time,
                    response_time=current_state['response_time']
                ))
            else:
                # Time quantum expired, add back to ready queue
                ready_queue.append(current_pid)
                current_state['last_ready_time'] = self.current_time
    
    def _check_io_interrupt(self, process_state, execution_time):
        """Check if I/O interrupt occurs during execution"""
        process = process_state['process']
        if not hasattr(process, 'io_bursts') or not process.io_bursts:
            return None
        
        if process_state['next_io_index'] >= len(process.io_bursts):
            return None
        
        io_burst = process.io_bursts[process_state['next_io_index']]
        io_start_time = io_burst['start']
        current_cpu_time = process_state['cpu_time_used']
        
        # Check if I/O starts during this execution
        if current_cpu_time < io_start_time <= current_cpu_time + execution_time:
            return io_start_time - current_cpu_time
        
        return None
    
    def _get_io_duration_for_process(self, process_state):
        """Get I/O duration for current I/O burst"""
        process = process_state['process']
        if (hasattr(process, 'io_bursts') and process.io_bursts and 
            process_state['next_io_index'] < len(process.io_bursts)):
            return process.io_bursts[process_state['next_io_index']]['duration']
        return 0
    
    def _get_current_io_duration(self, process_state):
        """Get duration of the last completed I/O burst"""
        process = process_state['process']
        if (hasattr(process, 'io_bursts') and process.io_bursts and 
            process_state['next_io_index'] > 0):
            return process.io_bursts[process_state['next_io_index'] - 1]['duration']
        return 0
    
    def _handle_io_bursts(self, process: Process, start_time: int):
        """Handle I/O bursts within a process execution"""
        current_pos = 0
        current_time = start_time
        
        # Sort I/O bursts by start time
        io_bursts = sorted(process.io_bursts or [], key=lambda x: x['start'])
        
        for io_burst in io_bursts:
            io_start = io_burst['start']
            io_duration = io_burst['duration']
            
            # Execute CPU portion before I/O
            if io_start > current_pos:
                cpu_time = io_start - current_pos
                self.gantt_chart.append(GanttChartEntry(
                    pid=process.pid,
                    start_time=current_time,
                    end_time=current_time + cpu_time
                ))
                current_time += cpu_time
                current_pos = io_start
            
            # Add I/O burst
            self.gantt_chart.append(GanttChartEntry(
                pid=process.pid,
                start_time=current_time,
                end_time=current_time + io_duration,
                is_io=True
            ))
            current_time += io_duration
        
        # Execute remaining CPU portion
        if current_pos < process.burst_time:
            remaining_time = process.burst_time - current_pos
            self.gantt_chart.append(GanttChartEntry(
                pid=process.pid,
                start_time=current_time,
                end_time=current_time + remaining_time
            ))
            current_time += remaining_time
        
        self.current_time = current_time
    
    def _add_to_ready_queue(self, process_state: ProcessState, algorithm="FCFS"):
        """Add process to ready queue based on algorithm"""
        if process_state not in self.ready_queue:
            if algorithm == "SJF":
                # Insert by remaining burst time (shortest first)
                self.ready_queue.append(process_state)
                self.ready_queue.sort(key=lambda ps: ps.remaining_burst)
            elif algorithm == "PRIORITY":
                # Insert by priority (lower number = higher priority)
                self.ready_queue.append(process_state)
                self.ready_queue.sort(key=lambda ps: (ps.process.priority if ps.process.priority is not None else 999))
            else:  # FCFS, RR
                self.ready_queue.append(process_state)
    
    def _move_arrivals_to_ready(self, processes: List[Process], process_states: Dict[int, ProcessState], algorithm="FCFS"):
        """Move newly arrived processes to ready queue"""
        for process in processes:
            process_state = process_states[process.pid]
            if (process.arrival_time <= self.current_time and 
                process_state not in self.ready_queue and 
                process_state not in [ps for ps, _ in self.blocked_queue] and 
                process.pid not in self.completed_processes):
                self._add_to_ready_queue(process_state, algorithm)
                if process_state.last_ready_time is None:
                    process_state.last_ready_time = self.current_time
    
    def _check_io_completion(self):
        """Check and move processes from blocked queue back to ready queue"""
        completed_io = []
        for process_state, io_end_time in self.blocked_queue:
            if self.current_time >= io_end_time:
                completed_io.append((process_state, io_end_time))
        
        for process_state, io_end_time in completed_io:
            self.blocked_queue.remove((process_state, io_end_time))
            # Add I/O completion to Gantt chart
            self.gantt_chart.append(GanttChartEntry(
                pid=process_state.process.pid,
                start_time=io_end_time - self._get_io_duration(process_state),
                end_time=io_end_time,
                is_io=True
            ))
            self._add_to_ready_queue(process_state)
            process_state.last_ready_time = self.current_time
    
    def _get_io_duration(self, process):
        """Get current I/O duration for process"""
        if (hasattr(process, 'io_bursts') and process.io_bursts and 
            hasattr(process, 'next_io_index') and process.next_io_index > 0):
            return process.io_bursts[process.next_io_index - 1]['duration']
        return 0
    
    def _check_for_io_interrupt(self, process, execution_time):
        """Check if process needs I/O during execution"""
        if not hasattr(process, 'io_bursts') or not process.io_bursts:
            return execution_time, False
        
        # Calculate how much CPU time this process has had
        cpu_time_before = process.burst_time - process.remaining_burst
        
        # Check if any I/O burst starts during this execution
        for i, io_burst in enumerate(process.io_bursts):
            if i >= getattr(process, 'next_io_index', 0):
                io_start = io_burst['start']
                if cpu_time_before < io_start <= cpu_time_before + execution_time:
                    # I/O interrupt occurs
                    time_until_io = io_start - cpu_time_before
                    return time_until_io, True
        
        return execution_time, False
    
    def _handle_io_interrupt(self, process):
        """Handle I/O interrupt for process"""
        if (hasattr(process, 'io_bursts') and process.io_bursts and 
            hasattr(process, 'next_io_index')):
            if process.next_io_index < len(process.io_bursts):
                io_burst = process.io_bursts[process.next_io_index]
                io_duration = io_burst['duration']
                io_end_time = self.current_time + io_duration
                
                # Add to blocked queue
                self.blocked_queue.append((process, io_end_time))
                process.next_io_index += 1
                
                # Remove from ready queue if present
                if process in self.ready_queue:
                    self.ready_queue.remove(process)
    
    def _get_next_event_time(self, processes):
        """Get the time of the next event (arrival or I/O completion)"""
        next_times = []
        
        # Check for next arrivals
        for process in processes:
            if (process.arrival_time > self.current_time and 
                process.pid not in self.completed_processes):
                next_times.append(process.arrival_time)
        
        # Check for I/O completions
        for process, io_end_time in self.blocked_queue:
            next_times.append(io_end_time)
        
        return min(next_times) if next_times else None
    
    def _round_robin_with_io(self, processes: List[Process], time_quantum: int):
        """Round Robin with I/O operations, ready queue, and blocked queue"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes)
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get next process from ready queue (FIFO for RR)
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Determine execution time
            execution_time = min(time_quantum, current_process.remaining_burst)
            
            # Check for I/O interrupts
            actual_execution_time, io_interrupt = self._check_for_io_interrupt(current_process, execution_time)
            
            # Execute the process
            start_time = self.current_time
            self.current_time += actual_execution_time
            current_process.remaining_burst -= actual_execution_time
            
            # Add to Gantt chart
            self.gantt_chart.append(GanttChartEntry(
                pid=current_process.pid,
                start_time=start_time,
                end_time=self.current_time,
                is_io=False
            ))
            
            # Handle different scenarios
            if io_interrupt:
                # Process interrupted by I/O
                self._handle_io_interrupt(current_process)
            elif current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
            else:
                # Time quantum expired, add back to ready queue
                self._add_to_ready_queue(current_process)
                current_process.last_ready_time = self.current_time
    
    def _fcfs_with_io(self, processes: List[Process]):
        """FCFS with I/O operations"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
        
        # Sort by arrival time
        processes.sort(key=lambda p: p.arrival_time)
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes, "FCFS")
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get next process (FCFS = first in queue)
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Execute until completion or I/O interrupt
            while current_process.remaining_burst > 0:
                # Check for I/O interrupts
                execution_time, io_interrupt = self._check_for_io_interrupt(current_process, current_process.remaining_burst)
                
                # Execute the process
                start_time = self.current_time
                self.current_time += execution_time
                current_process.remaining_burst -= execution_time
                
                # Add to Gantt chart
                self.gantt_chart.append(GanttChartEntry(
                    pid=current_process.pid,
                    start_time=start_time,
                    end_time=self.current_time,
                    is_io=False
                ))
                
                if io_interrupt:
                    # Process interrupted by I/O
                    self._handle_io_interrupt(current_process)
                    break
            
            if current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
    
    def _sjf_with_io(self, processes: List[Process]):
        """SJF with I/O operations"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes, "SJF")
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get shortest job (already sorted by _add_to_ready_queue)
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Execute until completion or I/O interrupt (non-preemptive)
            while current_process.remaining_burst > 0:
                # Check for I/O interrupts
                execution_time, io_interrupt = self._check_for_io_interrupt(current_process, current_process.remaining_burst)
                
                # Execute the process
                start_time = self.current_time
                self.current_time += execution_time
                current_process.remaining_burst -= execution_time
                
                # Add to Gantt chart
                self.gantt_chart.append(GanttChartEntry(
                    pid=current_process.pid,
                    start_time=start_time,
                    end_time=self.current_time,
                    is_io=False
                ))
                
                if io_interrupt:
                    # Process interrupted by I/O
                    self._handle_io_interrupt(current_process)
                    break
            
            if current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
    
    def _srtf_with_io(self, processes: List[Process]):
        """SRTF (preemptive SJF) with I/O operations"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes, "SJF")
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get shortest remaining time job
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Execute for 1 time unit (or until I/O interrupt)
            execution_time, io_interrupt = self._check_for_io_interrupt(current_process, 1)
            
            # Execute the process
            start_time = self.current_time
            self.current_time += execution_time
            current_process.remaining_burst -= execution_time
            
            # Add to Gantt chart
            self.gantt_chart.append(GanttChartEntry(
                pid=current_process.pid,
                start_time=start_time,
                end_time=self.current_time,
                is_io=False
            ))
            
            if io_interrupt:
                # Process interrupted by I/O
                self._handle_io_interrupt(current_process)
            elif current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
            else:
                # Add back to ready queue for preemption check
                self._add_to_ready_queue(current_process, "SJF")
                current_process.last_ready_time = self.current_time
    
    def _priority_non_preemptive_with_io(self, processes: List[Process]):
        """Priority (non-preemptive) with I/O operations"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
            if not hasattr(process, 'priority') or process.priority is None:
                process.priority = 999  # Default low priority
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes, "PRIORITY")
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get highest priority job (already sorted by _add_to_ready_queue)
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Execute until completion or I/O interrupt (non-preemptive)
            while current_process.remaining_burst > 0:
                # Check for I/O interrupts
                execution_time, io_interrupt = self._check_for_io_interrupt(current_process, current_process.remaining_burst)
                
                # Execute the process
                start_time = self.current_time
                self.current_time += execution_time
                current_process.remaining_burst -= execution_time
                
                # Add to Gantt chart
                self.gantt_chart.append(GanttChartEntry(
                    pid=current_process.pid,
                    start_time=start_time,
                    end_time=self.current_time,
                    is_io=False
                ))
                
                if io_interrupt:
                    # Process interrupted by I/O
                    self._handle_io_interrupt(current_process)
                    break
            
            if current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
    
    def _priority_preemptive_with_io(self, processes: List[Process]):
        """Priority (preemptive) with I/O operations"""
        # Initialize process tracking
        for process in processes:
            process.remaining_burst = process.burst_time
            process.next_io_index = 0
            process.response_time = None
            process.last_ready_time = None
            process.total_waiting_time = 0
            if not hasattr(process, 'priority') or process.priority is None:
                process.priority = 999  # Default low priority
        
        while len(self.completed_processes) < len(processes):
            # Move new arrivals to ready queue
            self._move_arrivals_to_ready(processes, "PRIORITY")
            
            # Check for I/O completions
            self._check_io_completion()
            
            if not self.ready_queue:
                # No ready processes, advance to next event
                next_event_time = self._get_next_event_time(processes)
                if next_event_time:
                    self.current_time = next_event_time
                    continue
                else:
                    break
            
            # Get highest priority job
            current_process = self.ready_queue.pop(0)
            
            # Set response time if first execution
            if current_process.response_time is None:
                current_process.response_time = self.current_time - current_process.arrival_time
            
            # Calculate waiting time since last ready
            if current_process.last_ready_time is not None:
                current_process.total_waiting_time += self.current_time - current_process.last_ready_time
            
            # Execute for 1 time unit (or until I/O interrupt)
            execution_time, io_interrupt = self._check_for_io_interrupt(current_process, 1)
            
            # Execute the process
            start_time = self.current_time
            self.current_time += execution_time
            current_process.remaining_burst -= execution_time
            
            # Add to Gantt chart
            self.gantt_chart.append(GanttChartEntry(
                pid=current_process.pid,
                start_time=start_time,
                end_time=self.current_time,
                is_io=False
            ))
            
            if io_interrupt:
                # Process interrupted by I/O
                self._handle_io_interrupt(current_process)
            elif current_process.remaining_burst == 0:
                # Process completed
                self.completed_processes.add(current_process.pid)
                completion_time = self.current_time
                turnaround_time = completion_time - current_process.arrival_time
                
                self.process_metrics.append(ProcessMetrics(
                    pid=current_process.pid,
                    arrival_time=current_process.arrival_time,
                    burst_time=current_process.burst_time,
                    completion_time=completion_time,
                    turnaround_time=turnaround_time,
                    waiting_time=current_process.total_waiting_time,
                    response_time=current_process.response_time
                ))
            else:
                # Add back to ready queue for preemption check
                self._add_to_ready_queue(current_process, "PRIORITY")
                current_process.last_ready_time = self.current_time
    
    def _merge_gantt_entries(self):
        """Merge consecutive Gantt chart entries for the same process"""
        if not self.gantt_chart:
            return
        
        merged = [self.gantt_chart[0]]
        
        for entry in self.gantt_chart[1:]:
            last_entry = merged[-1]
            
            # Merge if same process and consecutive times
            if (last_entry.pid == entry.pid and 
                last_entry.end_time == entry.start_time and
                last_entry.is_io == entry.is_io):
                last_entry.end_time = entry.end_time
            else:
                merged.append(entry)
        
        self.gantt_chart = merged
    
    def _calculate_response(self, algorithm: str) -> CPUSchedulingResponse:
        """Calculate final response with metrics"""
        # Calculate averages
        total_waiting = sum(m.waiting_time for m in self.process_metrics)
        total_turnaround = sum(m.turnaround_time for m in self.process_metrics)
        total_response = sum(m.response_time for m in self.process_metrics)
        num_processes = len(self.process_metrics)
        
        avg_waiting = total_waiting / num_processes
        avg_turnaround = total_turnaround / num_processes
        avg_response = total_response / num_processes
        
        # Calculate total execution time and CPU utilization
        total_execution_time = max(entry.end_time for entry in self.gantt_chart) if self.gantt_chart else 0
        cpu_time = sum(
            entry.end_time - entry.start_time 
            for entry in self.gantt_chart 
            if not entry.is_io and entry.pid != -1  # Exclude I/O and idle time
        )
        cpu_utilization = (cpu_time / total_execution_time * 100) if total_execution_time > 0 else 0
        
        return CPUSchedulingResponse(
            algorithm=algorithm,
            gantt_chart=self.gantt_chart,
            process_metrics=self.process_metrics,
            average_waiting_time=round(avg_waiting, 2),
            average_turnaround_time=round(avg_turnaround, 2),
            average_response_time=round(avg_response, 2),
            total_execution_time=total_execution_time,
            cpu_utilization=round(cpu_utilization, 2)
        )