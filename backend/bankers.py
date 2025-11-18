"""
Banker's Algorithm Implementation for Deadlock Avoidance
"""

from typing import List, Tuple
from models import BankersRequest, BankersResponse, AllocationStep
import copy

class BankersAlgorithm:
    """
    Banker's Algorithm implementation for deadlock avoidance
    
    The algorithm works by:
    1. Calculating the Need matrix (Max - Allocation)
    2. Finding processes that can complete with available resources
    3. Simulating resource allocation and deallocation
    4. Determining if a safe sequence exists
    """
    
    def __init__(self):
        self.allocation_steps = []
    
    def check_safety(self, request: BankersRequest) -> BankersResponse:
        """
        Main method to check if the system is in a safe state
        
        Args:
            request: BankersRequest with allocation, max matrices and available resources
            
        Returns:
            BankersResponse with safety status and safe sequence if exists
        """
        self.allocation_steps = []
        
        # Calculate Need matrix
        need_matrix = self._calculate_need_matrix(
            request.allocation_matrix, 
            request.max_matrix
        )
        
        # Calculate total resources
        total_resources = self._calculate_total_resources(
            request.allocation_matrix,
            request.available_resources
        )
        
        # Check safety and find safe sequence
        is_safe, safe_sequence = self._find_safe_sequence(
            request.allocation_matrix,
            need_matrix,
            request.available_resources,
            request.num_processes
        )
        
        # Generate appropriate message
        if is_safe:
            message = f"System is in SAFE state. Safe sequence: {' -> '.join(map(str, safe_sequence))}"
        else:
            message = "System is in UNSAFE state. No safe sequence exists. Potential deadlock!"
        
        return BankersResponse(
            is_safe=is_safe,
            safe_sequence=safe_sequence if is_safe else None,
            allocation_steps=self.allocation_steps,
            need_matrix=need_matrix,
            total_resources=total_resources,
            message=message
        )
    
    def _calculate_need_matrix(self, allocation: List[List[int]], max_matrix: List[List[int]]) -> List[List[int]]:
        """
        Calculate the Need matrix = Max - Allocation
        
        Args:
            allocation: Current allocation matrix
            max_matrix: Maximum demand matrix
            
        Returns:
            Need matrix
        """
        need = []
        for i in range(len(allocation)):
            need_row = []
            for j in range(len(allocation[i])):
                need_val = max_matrix[i][j] - allocation[i][j]
                if need_val < 0:
                    raise ValueError(f"Process {i} has allocation > max for resource {j}")
                need_row.append(need_val)
            need.append(need_row)
        return need
    
    def _calculate_total_resources(self, allocation: List[List[int]], available: List[int]) -> List[int]:
        """
        Calculate total system resources = sum of all allocations + available
        
        Args:
            allocation: Current allocation matrix
            available: Available resources
            
        Returns:
            Total resources vector
        """
        total = [0] * len(available)
        
        # Sum all allocations
        for process_alloc in allocation:
            for j, alloc_val in enumerate(process_alloc):
                total[j] += alloc_val
        
        # Add available resources
        for j, avail_val in enumerate(available):
            total[j] += avail_val
        
        return total
    
    def _find_safe_sequence(self, allocation: List[List[int]], need: List[List[int]], 
                           available: List[int], num_processes: int) -> Tuple[bool, List[int]]:
        """
        Find safe sequence using Banker's algorithm with sequential checking
        
        Args:
            allocation: Current allocation matrix
            need: Need matrix
            available: Available resources
            num_processes: Number of processes
            
        Returns:
            Tuple of (is_safe, safe_sequence)
        """
        # Create working copies
        work = available.copy()  # Available resources
        finish = [False] * num_processes  # Process completion status
        safe_sequence = []
        
        step_count = 0
        
        # Initial state
        self.allocation_steps.append(AllocationStep(
            step=step_count,
            process_id=-1,
            allocated_resources=work.copy(),
            remaining_available=work.copy(),
            explanation=f"Initial state: Available resources = {work}"
        ))
        step_count += 1
        
        # Main algorithm loop - check ALL processes in each round
        round_number = 1
        
        while len(safe_sequence) < num_processes:
            found_process_in_round = False
            processes_completed_this_round = []
            
            # Add round header
            remaining_processes = [i for i in range(num_processes) if not finish[i]]
            self.allocation_steps.append(AllocationStep(
                step=step_count,
                process_id=-1,
                allocated_resources=[],
                remaining_available=work.copy(),
                explanation=f"--- Round {round_number}: Checking processes {remaining_processes} ---"
            ))
            step_count += 1
            
            # Check ALL processes in this round (only unfinished ones)
            for i in range(num_processes):
                if finish[i]:
                    continue  # Skip already completed processes
                    
                if self._can_allocate(need[i], work):
                    # Process i can complete: Need[i] <= Available
                    found_process_in_round = True
                    finish[i] = True
                    safe_sequence.append(i)
                    processes_completed_this_round.append(i)
                    
                    # Add explanation for why this process can proceed
                    need_str = f"Need[{i}] = {need[i]}"
                    work_str = f"Available = {work}"
                    explanation = f"✓ P{i} can proceed: {need_str} <= {work_str}"
                    
                    self.allocation_steps.append(AllocationStep(
                        step=step_count,
                        process_id=i,
                        allocated_resources=need[i].copy(),  # Show the need that was satisfied
                        remaining_available=work.copy(),
                        explanation=explanation
                    ))
                    step_count += 1
                    
                    # Simulate process completion: Available = Available + Allocation[i]
                    for j in range(len(work)):
                        work[j] += allocation[i][j]
                    
                    # Add step showing resource release after completion
                    release_explanation = f"P{i} finishes and returns allocated resources {allocation[i]}. Available = {work}"
                    self.allocation_steps.append(AllocationStep(
                        step=step_count,
                        process_id=i,
                        allocated_resources=allocation[i].copy(),  # Show what was returned
                        remaining_available=work.copy(),
                        explanation=release_explanation
                    ))
                    step_count += 1
                    
                else:
                    # Process cannot proceed: Need[i] > Available  
                    need_str = f"Need[{i}] = {need[i]}"
                    work_str = f"Available = {work}"
                    explanation = f"✗ P{i} cannot proceed: {need_str} > {work_str}"
                    
                    self.allocation_steps.append(AllocationStep(
                        step=step_count,
                        process_id=i,
                        allocated_resources=[],
                        remaining_available=work.copy(),
                        explanation=explanation
                    ))
                    step_count += 1
            
            # End of round summary
            if processes_completed_this_round:
                self.allocation_steps.append(AllocationStep(
                    step=step_count,
                    process_id=-1,
                    allocated_resources=[],
                    remaining_available=work.copy(),
                    explanation=f"Round {round_number} completed: P{processes_completed_this_round} finished. Remaining: {[i for i in range(num_processes) if not finish[i]]}"
                ))
                step_count += 1
            
            # If no process could be allocated in this round, system is unsafe
            if not found_process_in_round:
                # Add explanation for unsafe state
                unfinished = [i for i in range(num_processes) if not finish[i]]
                explanation = f"No process among {unfinished} can be allocated with available resources {work}"
                self.allocation_steps.append(AllocationStep(
                    step=step_count,
                    process_id=-1,
                    allocated_resources=[],
                    remaining_available=work.copy(),
                    explanation=f"UNSAFE STATE: {explanation}"
                ))
                return False, []
            
            round_number += 1
        
        # Check if all processes completed
        if len(safe_sequence) == num_processes:
            # All processes completed successfully
            self.allocation_steps.append(AllocationStep(
                step=step_count,
                process_id=-1,
                allocated_resources=[],
                remaining_available=work.copy(),
                explanation=f"SAFE STATE: All processes completed. Safe sequence: {safe_sequence}"
            ))
            return True, safe_sequence
        else:
            # Should not reach here due to loop condition
            self.allocation_steps.append(AllocationStep(
                step=step_count,
                process_id=-1,
                allocated_resources=[],
                remaining_available=work.copy(),
                explanation="UNSAFE STATE: Unexpected termination"
            ))
            return False, []
    
    def _can_allocate(self, need: List[int], available: List[int]) -> bool:
        """
        Check if a process's need can be satisfied with available resources
        
        Args:
            need: Process's need vector
            available: Available resources vector
            
        Returns:
            True if need <= available for all resources
        """
        for i in range(len(need)):
            if need[i] > available[i]:
                return False
        return True
    
    def simulate_request(self, request: BankersRequest, process_id: int, 
                        request_vector: List[int]) -> BankersResponse:
        """
        Simulate a resource request and check if it leads to a safe state
        
        Args:
            request: Current system state
            process_id: Process making the request
            request_vector: Resources being requested
            
        Returns:
            BankersResponse indicating if request can be granted safely
        """
        # Validate request
        if process_id < 0 or process_id >= request.num_processes:
            raise ValueError(f"Invalid process ID: {process_id}")
        
        if len(request_vector) != request.num_resources:
            raise ValueError(f"Request vector must have {request.num_resources} elements")
        
        # Check if request exceeds process need
        need_matrix = self._calculate_need_matrix(request.allocation_matrix, request.max_matrix)
        for i, req_val in enumerate(request_vector):
            if req_val > need_matrix[process_id][i]:
                raise ValueError(
                    f"Process {process_id} requesting {req_val} of resource {i} "
                    f"but only needs {need_matrix[process_id][i]}"
                )
        
        # Check if request exceeds available resources
        for i, req_val in enumerate(request_vector):
            if req_val > request.available_resources[i]:
                return BankersResponse(
                    is_safe=False,
                    safe_sequence=None,
                    allocation_steps=[],
                    need_matrix=need_matrix,
                    total_resources=self._calculate_total_resources(
                        request.allocation_matrix, request.available_resources
                    ),
                    message=f"Request denied: Insufficient resources. "
                           f"Requesting {req_val} of resource {i} but only {request.available_resources[i]} available"
                )
        
        # Create modified state after granting request
        new_allocation = copy.deepcopy(request.allocation_matrix)
        new_available = request.available_resources.copy()
        
        for i, req_val in enumerate(request_vector):
            new_allocation[process_id][i] += req_val
            new_available[i] -= req_val
        
        # Create new request object with modified state
        new_request = BankersRequest(
            num_processes=request.num_processes,
            num_resources=request.num_resources,
            allocation_matrix=new_allocation,
            max_matrix=request.max_matrix,
            available_resources=new_available
        )
        
        # Check safety of new state
        result = self.check_safety(new_request)
        
        if result.is_safe:
            result.message = f"Request granted safely. {result.message}"
        else:
            result.message = f"Request denied - would lead to unsafe state. {result.message}"
        
        return result