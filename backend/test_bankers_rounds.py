import sys
sys.path.insert(0, '.')
from bankers import BankersAlgorithm
from models import BankersRequest

# Test case with 5 processes to show round-by-round checking
processes = 5
resources = 3
allocation_matrix = [
    [0, 1, 0],  # P0 - can run in round 1
    [2, 0, 0],  # P1 - needs more, will run later  
    [3, 0, 2],  # P2 - needs more, will run later
    [2, 1, 1],  # P3 - needs more, will run later
    [0, 0, 2]   # P4 - can run in round 1
]
max_matrix = [
    [2, 2, 1],  # P0 - small need
    [3, 2, 2],  # P1 - larger need
    [5, 1, 3],  # P2 - medium need
    [4, 2, 2],  # P3 - medium need
    [1, 1, 3]   # P4 - small need
]
available_resources = [2, 1, 1]

req = BankersRequest(
    num_processes=processes,
    num_resources=resources,
    allocation_matrix=allocation_matrix,
    max_matrix=max_matrix,
    available_resources=available_resources
)

banker = BankersAlgorithm()
result = banker.check_safety(req)

print(f"Is Safe: {result.is_safe}")
print(f"Safe Sequence: {result.safe_sequence}")
print(f"Message: {result.message}")
print("\nStep-by-step execution:")
for step in result.allocation_steps:
    print(f"Step {step.step}: {step.explanation}")