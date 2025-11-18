import React, { useState } from 'react';
import axios from 'axios';

const BankersAlgorithmForm = ({ onResults, onError, onLoading }) => {
  const [numProcesses, setNumProcesses] = useState(5);
  const [numResources, setNumResources] = useState(3);
  const [allocationMatrix, setAllocationMatrix] = useState([
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2],
  ]);
  const [maxMatrix, setMaxMatrix] = useState([
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3],
  ]);
  const [availableResources, setAvailableResources] = useState([3, 3, 2]);

  const updateMatrixSize = (newProcesses, newResources) => {
    const processes = Math.max(1, newProcesses);
    const resources = Math.max(1, newResources);

    // Update allocation matrix
    const newAllocation = Array(processes).fill().map((_, i) => 
      Array(resources).fill().map((_, j) => 
        (allocationMatrix[i] && allocationMatrix[i][j] !== undefined) ? allocationMatrix[i][j] : 0
      )
    );

    // Update max matrix
    const newMax = Array(processes).fill().map((_, i) => 
      Array(resources).fill().map((_, j) => 
        (maxMatrix[i] && maxMatrix[i][j] !== undefined) ? maxMatrix[i][j] : 1
      )
    );

    // Update available resources
    const newAvailable = Array(resources).fill().map((_, j) => 
      (availableResources[j] !== undefined) ? availableResources[j] : 1
    );

    setAllocationMatrix(newAllocation);
    setMaxMatrix(newMax);
    setAvailableResources(newAvailable);
  };

  const updateAllocationMatrix = (row, col, value) => {
    const newMatrix = [...allocationMatrix];
    newMatrix[row][col] = parseInt(value) || 0;
    setAllocationMatrix(newMatrix);
  };

  const updateMaxMatrix = (row, col, value) => {
    const newMatrix = [...maxMatrix];
    newMatrix[row][col] = parseInt(value) || 0;
    setMaxMatrix(newMatrix);
  };

  const updateAvailableResources = (index, value) => {
    const newAvailable = [...availableResources];
    newAvailable[index] = parseInt(value) || 0;
    setAvailableResources(newAvailable);
  };

  const validateForm = () => {
    if (numProcesses <= 0 || numResources <= 0) {
      throw new Error('Number of processes and resources must be greater than 0');
    }

    // Check allocation matrix
    for (let i = 0; i < numProcesses; i++) {
      for (let j = 0; j < numResources; j++) {
        if (allocationMatrix[i][j] < 0) {
          throw new Error(`Allocation[${i}][${j}] cannot be negative`);
        }
        if (maxMatrix[i][j] < 0) {
          throw new Error(`Max[${i}][${j}] cannot be negative`);
        }
        if (allocationMatrix[i][j] > maxMatrix[i][j]) {
          throw new Error(`Allocation[${i}][${j}] (${allocationMatrix[i][j]}) exceeds Max[${i}][${j}] (${maxMatrix[i][j]})`);
        }
      }
    }

    // Check available resources
    for (let j = 0; j < numResources; j++) {
      if (availableResources[j] < 0) {
        throw new Error(`Available resources[${j}] cannot be negative`);
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      validateForm();
      onLoading(true);
      onError(null);

      const requestData = {
        num_processes: numProcesses,
        num_resources: numResources,
        allocation_matrix: allocationMatrix,
        max_matrix: maxMatrix,
        available_resources: availableResources
      };

      const response = await axios.post('http://localhost:8000/bankers', requestData);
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

  const loadSampleData = () => {
    setNumProcesses(5);
    setNumResources(3);
    setAllocationMatrix([
      [0, 1, 0],
      [2, 0, 0],
      [3, 0, 2],
      [2, 1, 1],
      [0, 0, 2],
    ]);
    setMaxMatrix([
      [7, 5, 3],
      [3, 2, 2],
      [9, 0, 2],
      [2, 2, 2],
      [4, 3, 3],
    ]);
    setAvailableResources([3, 3, 2]);
  };

  const loadUnsafeExample = () => {
    setNumProcesses(3);
    setNumResources(3);
    setAllocationMatrix([
      [0, 1, 0],
      [2, 0, 0],
      [3, 0, 3],
    ]);
    setMaxMatrix([
      [7, 5, 3],
      [3, 2, 2],
      [9, 0, 2],
    ]);
    setAvailableResources([1, 0, 0]);
    updateMatrixSize(3, 3);
  };

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 text-gray-900">Banker's Algorithm</h2>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Sample Data Buttons */}
        <div className="flex gap-2 mb-4">
          <button
            type="button"
            onClick={loadSampleData}
            className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 text-sm"
          >
            Load Safe Example
          </button>
          <button
            type="button"
            onClick={loadUnsafeExample}
            className="px-4 py-2 bg-orange-600 text-white rounded-md hover:bg-orange-700 focus:outline-none focus:ring-2 focus:ring-orange-500 text-sm"
          >
            Load Unsafe Example
          </button>
        </div>

        {/* System Configuration */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Processes
            </label>
            <input
              type="number"
              value={numProcesses}
              onChange={(e) => {
                const newVal = parseInt(e.target.value) || 1;
                setNumProcesses(newVal);
                updateMatrixSize(newVal, numResources);
              }}
              min="1"
              max="10"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Resources
            </label>
            <input
              type="number"
              value={numResources}
              onChange={(e) => {
                const newVal = parseInt(e.target.value) || 1;
                setNumResources(newVal);
                updateMatrixSize(numProcesses, newVal);
              }}
              min="1"
              max="10"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        {/* Available Resources */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Available Resources
          </label>
          <div className="grid grid-cols-6 gap-2">
            {availableResources.map((resource, index) => (
              <div key={index}>
                <label className="block text-xs text-gray-500 mb-1">R{index}</label>
                <input
                  type="number"
                  value={resource}
                  onChange={(e) => updateAvailableResources(index, e.target.value)}
                  min="0"
                  className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>
            ))}
          </div>
        </div>

        {/* Allocation Matrix */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Allocation Matrix (Current allocation)
          </label>
          <div className="overflow-x-auto">
            <table className="min-w-full border border-gray-300">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Process</th>
                  {Array(numResources).fill().map((_, index) => (
                    <th key={index} className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">
                      R{index}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {allocationMatrix.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b">
                    <td className="px-4 py-2 font-medium">P{rowIndex}</td>
                    {row.map((cell, colIndex) => (
                      <td key={colIndex} className="px-4 py-2">
                        <input
                          type="number"
                          value={cell}
                          onChange={(e) => updateAllocationMatrix(rowIndex, colIndex, e.target.value)}
                          min="0"
                          className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                        />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Max Matrix */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Max Matrix (Maximum demand)
          </label>
          <div className="overflow-x-auto">
            <table className="min-w-full border border-gray-300">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Process</th>
                  {Array(numResources).fill().map((_, index) => (
                    <th key={index} className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">
                      R{index}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {maxMatrix.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b">
                    <td className="px-4 py-2 font-medium">P{rowIndex}</td>
                    {row.map((cell, colIndex) => (
                      <td key={colIndex} className="px-4 py-2">
                        <input
                          type="number"
                          value={cell}
                          onChange={(e) => updateMaxMatrix(rowIndex, colIndex, e.target.value)}
                          min="0"
                          className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                        />
                      </td>
                    ))}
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
          Run Banker's Algorithm
        </button>
      </form>

      {/* Algorithm Description */}
      <div className="mt-6 p-4 bg-blue-50 rounded-md">
        <h3 className="font-medium text-blue-900 mb-2">Algorithm Description:</h3>
        <p className="text-sm text-blue-800">
          The Banker's Algorithm is used for deadlock avoidance. It checks if the system is in a safe state 
          by simulating resource allocation and ensuring all processes can complete their execution.
          A safe state means there exists a sequence of process execution that avoids deadlock.
        </p>
      </div>
    </div>
  );
};

export default BankersAlgorithmForm;