import sys
sys.path.insert(0, '.')
from cpu_scheduling import CPUScheduler
from models import Process, CPUSchedulingRequest, SchedulingAlgorithm

processes = [
    Process(pid=1, arrival_time=0, burst_time=5),
    Process(pid=2, arrival_time=10, burst_time=3),
]

req = CPUSchedulingRequest(algorithm=SchedulingAlgorithm.ROUND_ROBIN, processes=processes, time_quantum=2)

sched = CPUScheduler()
resp = sched.schedule(req)
print(resp)
