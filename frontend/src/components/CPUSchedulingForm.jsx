import React, { useState } from 'react';
import axios from 'axios';

const CPUSchedulingForm = ({ onResults, onError, onLoading }) => {
  const [processes, setProcesses] = useState([
    { pid: 0, arrival_time: 0, burst_time: 8, priority: 3 },
    { pid: 1, arrival_time: 1, burst_time: 4, priority: 1 },
    { pid: 2, arrival_time: 2, burst_time: 9, priority: 4 },
    { pid: 3, arrival_time: 3, burst_time: 5, priority: 2 },
  ]);
  
  const [algorithm, setAlgorithm] = useState('FCFS');
  const [timeQuantum, setTimeQuantum] = useState(3);
  const [showIoInputs, setShowIoInputs] = useState(false);
  const [ioEvents, setIoEvents] = useState([
    { time: 3, duration: 2 },
    { time: 8, duration: 1 }
  ]);

  const algorithms = [
    { value: 'FCFS', label: 'First Come First Serve (FCFS)' },
    { value: 'SJF', label: 'Shortest Job First (SJF)' },
    { value: 'SRTF', label: 'Shortest Remaining Time First (SRTF)' },
    { value: 'Priority', label: 'Priority (Non-preemptive)' },
    { value: 'Priority_Preemptive', label: 'Priority (Preemptive)' },
    { value: 'Round_Robin', label: 'Round Robin' },
  ];

  const addProcess = () => {
    const newPid = processes.length > 0 ? Math.max(...processes.map(p => p.pid)) + 1 : 0;
    setProcesses([...processes, {
      pid: newPid,
      arrival_time: 0,
      burst_time: 1,
      priority: 1
    }]);
  };

  const removeProcess = (index) => {
    if (processes.length > 1) {
      setProcesses(processes.filter((_, i) => i !== index));
    }
  };

  const updateProcess = (index, field, value) => {
    const updatedProcesses = [...processes];
    updatedProcesses[index][field] = parseInt(value) || 0;
    setProcesses(updatedProcesses);
  };

  const addIoEvent = () => {
    setIoEvents([...ioEvents, { time: 1, duration: 1 }]);
  };

  const removeIoEvent = (index) => {
    if (ioEvents.length > 0) {
      setIoEvents(ioEvents.filter((_, i) => i !== index));
    }
  };

  const updateIoEvent = (index, field, value) => {
    const updatedIoEvents = [...ioEvents];
    updatedIoEvents[index][field] = parseInt(value) || 0;
    setIoEvents(updatedIoEvents);
  };

  const validateForm = () => {
    if (processes.length === 0) {
      throw new Error('At least one process is required');
    }

    for (let i = 0; i < processes.length; i++) {
      const process = processes[i];
      if (process.burst_time <= 0) {
        throw new Error(`Process ${process.pid}: Burst time must be greater than 0`);
      }
      if (process.arrival_time < 0) {
        throw new Error(`Process ${process.pid}: Arrival time cannot be negative`);
      }
      if ((algorithm === 'Priority' || algorithm === 'Priority_Preemptive') && 
          (process.priority === undefined || process.priority < 0)) {
        throw new Error(`Process ${process.pid}: Priority must be specified and non-negative`);
      }
    }

    if (algorithm === 'Round_Robin' && (timeQuantum <= 0)) {
      throw new Error('Time quantum must be greater than 0 for Round Robin');
    }

    // Check for duplicate PIDs
    const pids = processes.map(p => p.pid);
    const uniquePids = new Set(pids);
    if (pids.length !== uniquePids.size) {
      throw new Error('Process IDs must be unique');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      validateForm();
      onLoading(true);
      onError(null);

      const requestData = {
        processes: processes.map(p => ({
          pid: p.pid,
          arrival_time: p.arrival_time,
          burst_time: p.burst_time,
          ...(algorithm === 'Priority' || algorithm === 'Priority_Preemptive' ? 
              { priority: p.priority } : {})
        })),
        algorithm: algorithm,
        ...(algorithm === 'Round_Robin' ? { time_quantum: timeQuantum } : {}),
        ...(showIoInputs && ioEvents.length > 0 ? { io_events: ioEvents } : {})
      };

      const response = await axios.post('http://localhost:8000/cpu-scheduling', requestData);
      onResults(response.data);
    } catch (error) {
      if (error.response) {
        onError(`Server Error: ${error.response.data.detail || error.response.data.message || 'Unknown error'}`);
      } else if (error.request) {
        onError('Cannot connect to server. Make sure the backend is running on http://localhost:8000');
      } else {
        onError(error.message);
      }
    } finally {
      onLoading(false);
    }
  };

  const requiresPriority = algorithm === 'Priority' || algorithm === 'Priority_Preemptive';
  const requiresTimeQuantum = algorithm === 'Round_Robin';

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 text-gray-900">CPU Scheduling</h2>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Algorithm Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Scheduling Algorithm
          </label>
          <select
            value={algorithm}
            onChange={(e) => setAlgorithm(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {algorithms.map(alg => (
              <option key={alg.value} value={alg.value}>{alg.label}</option>
            ))}
          </select>
        </div>

        {/* Time Quantum for Round Robin */}
        {requiresTimeQuantum && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Time Quantum
            </label>
            <input
              type="number"
              value={timeQuantum}
              onChange={(e) => setTimeQuantum(parseInt(e.target.value) || 1)}
              min="1"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        )}

        {/* I/O Operations Toggle */}
        <div>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={showIoInputs}
              onChange={(e) => setShowIoInputs(e.target.checked)}
              className="mr-2"
            />
            <span className="text-sm font-medium text-gray-700">
              Enable Global I/O Events (Advanced)
            </span>
          </label>
          <p className="text-xs text-gray-500 mt-1">
            Add global I/O events that interrupt the currently running process at specified times
          </p>
        </div>

        {/* Global I/O Events Section */}
        {showIoInputs && (
          <div className="border rounded-lg p-4 bg-gray-50">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-sm font-medium text-gray-700">Global I/O Events</h3>
              <button
                type="button"
                onClick={addIoEvent}
                className="px-3 py-1 bg-purple-600 text-white text-sm rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500"
              >
                Add I/O Event
              </button>
            </div>
            
            {ioEvents.length > 0 && (
              <div className="overflow-x-auto">
                <table className="min-w-full border border-gray-300">
                  <thead className="bg-gray-100">
                    <tr>
                      <th className="px-3 py-2 text-left text-sm font-medium text-gray-700 border-b">I/O Time</th>
                      <th className="px-3 py-2 text-left text-sm font-medium text-gray-700 border-b">Duration</th>
                      <th className="px-3 py-2 text-left text-sm font-medium text-gray-700 border-b">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ioEvents.map((ioEvent, index) => (
                      <tr key={index} className="border-b">
                        <td className="px-3 py-2">
                          <input
                            type="number"
                            value={ioEvent.time}
                            onChange={(e) => updateIoEvent(index, 'time', e.target.value)}
                            min="0"
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-purple-500"
                            placeholder="Time when I/O occurs"
                          />
                        </td>
                        <td className="px-3 py-2">
                          <input
                            type="number"
                            value={ioEvent.duration}
                            onChange={(e) => updateIoEvent(index, 'duration', e.target.value)}
                            min="1"
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-purple-500"
                            placeholder="How long I/O takes"
                          />
                        </td>
                        <td className="px-3 py-2">
                          <button
                            type="button"
                            onClick={() => removeIoEvent(index)}
                            className="px-2 py-1 bg-red-500 text-white text-sm rounded hover:bg-red-600 focus:outline-none focus:ring-2 focus:ring-red-500"
                          >
                            Remove
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            
            {ioEvents.length === 0 && (
              <p className="text-sm text-gray-500 text-center py-4">
                No I/O events configured. Click "Add I/O Event" to add global I/O interrupts.
              </p>
            )}
          </div>
        )}

        {/* Process Table */}
        <div>
          <div className="flex justify-between items-center mb-4">
            <label className="block text-sm font-medium text-gray-700">
              Process Table
            </label>
            <button
              type="button"
              onClick={addProcess}
              className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500"
            >
              Add Process
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="min-w-full border border-gray-300">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">PID</th>
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Arrival Time</th>
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Burst Time</th>
                  {requiresPriority && (
                    <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Priority</th>
                  )}
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Actions</th>
                </tr>
              </thead>
              <tbody>
                {processes.map((process, index) => (
                  <tr key={index} className="border-b">
                    <td className="px-4 py-2">
                      <input
                        type="number"
                        value={process.pid}
                        onChange={(e) => updateProcess(index, 'pid', e.target.value)}
                        min="0"
                        className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                      />
                    </td>
                    <td className="px-4 py-2">
                      <input
                        type="number"
                        value={process.arrival_time}
                        onChange={(e) => updateProcess(index, 'arrival_time', e.target.value)}
                        min="0"
                        className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                      />
                    </td>
                    <td className="px-4 py-2">
                      <input
                        type="number"
                        value={process.burst_time}
                        onChange={(e) => updateProcess(index, 'burst_time', e.target.value)}
                        min="1"
                        className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                      />
                    </td>
                    {requiresPriority && (
                      <td className="px-4 py-2">
                        <input
                          type="number"
                          value={process.priority}
                          onChange={(e) => updateProcess(index, 'priority', e.target.value)}
                          min="0"
                          className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                        />
                      </td>
                    )}
                    <td className="px-4 py-2">
                      <button
                        type="button"
                        onClick={() => removeProcess(index)}
                        disabled={processes.length <= 1}
                        className="px-3 py-1 bg-red-500 text-white text-sm rounded-md hover:bg-red-600 disabled:bg-gray-300 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-red-500"
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        {/* Submit Button */}
        <button
          type="submit"
          className="w-full py-3 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 font-medium"
        >
          Run CPU Scheduling
        </button>
      </form>

      {/* Algorithm Description */}
      <div className="mt-6 p-4 bg-blue-50 rounded-md">
        <h3 className="font-medium text-blue-900 mb-2">Algorithm Description:</h3>
        <p className="text-sm text-blue-800">
          {algorithm === 'FCFS' && 'Processes are executed in order of arrival. Non-preemptive. Supports global I/O events.'}
          {algorithm === 'SJF' && 'Process with shortest burst time is executed first. Non-preemptive. Supports global I/O events.'}
          {algorithm === 'SRTF' && 'Process with shortest remaining time is executed. Preemptive. Supports global I/O events.'}
          {algorithm === 'Priority' && 'Process with highest priority (lowest number) is executed first. Non-preemptive. Supports global I/O events.'}
          {algorithm === 'Priority_Preemptive' && 'Process with highest priority is executed. Can be interrupted. Preemptive. Supports global I/O events.'}
          {algorithm === 'Round_Robin' && 'Each process gets a fixed time quantum in circular order. Preemptive. Supports global I/O events with ready/blocked queues.'}
        </p>
        {showIoInputs && (
          <div className="mt-3 p-3 bg-purple-50 border border-purple-200 rounded">
            <h4 className="font-medium text-purple-900 mb-1">Global I/O Events:</h4>
            <p className="text-xs text-purple-800">
              • <strong>I/O Time:</strong> Global CPU time when I/O event occurs<br/>
              • <strong>Duration:</strong> How long the I/O operation takes<br/>
              • I/O events interrupt whatever process is currently running<br/>
              • Interrupted process moves to blocked queue during I/O<br/>
              • After I/O completes, process returns to ready queue<br/>
              • Gantt chart shows both CPU execution and I/O operations
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default CPUSchedulingForm;