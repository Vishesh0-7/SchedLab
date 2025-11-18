import React from 'react';

const ResultsDisplay = ({ results, error, loading, activeTab }) => {
  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        <span className="ml-3 text-gray-600">Processing...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="ml-3">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <div className="mt-2 text-sm text-red-700">
              {error}
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!results) {
    return (
      <div className="text-center py-12">
        <div className="text-gray-400 text-lg mb-2">
          {activeTab === 'cpu' ? '⚙️' : '🔒'}
        </div>
        <h3 className="text-lg font-medium text-gray-900 mb-2">
          {activeTab === 'cpu' ? 'CPU Scheduling Results' : 'Banker\'s Algorithm Results'}
        </h3>
        <p className="text-gray-500">
          {activeTab === 'cpu' 
            ? 'Configure processes and run CPU scheduling to see results here.'
            : 'Configure the system state and run the algorithm to see results here.'
          }
        </p>
      </div>
    );
  }

  if (activeTab === 'cpu') {
    return <CPUSchedulingResults results={results} />;
  } else {
    return <BankersAlgorithmResults results={results} />;
  }
};

const CPUSchedulingResults = ({ results }) => {
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-gray-900">Results - {results.algorithm}</h3>
      
      {/* Summary Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="text-sm font-medium text-blue-800">Avg Waiting Time</div>
          <div className="text-2xl font-bold text-blue-900">{results.average_waiting_time}</div>
        </div>
        <div className="bg-green-50 p-4 rounded-lg">
          <div className="text-sm font-medium text-green-800">Avg Turnaround Time</div>
          <div className="text-2xl font-bold text-green-900">{results.average_turnaround_time}</div>
        </div>
        <div className="bg-purple-50 p-4 rounded-lg">
          <div className="text-sm font-medium text-purple-800">Avg Response Time</div>
          <div className="text-2xl font-bold text-purple-900">{results.average_response_time}</div>
        </div>
        <div className="bg-yellow-50 p-4 rounded-lg">
          <div className="text-sm font-medium text-yellow-800">CPU Utilization</div>
          <div className="text-2xl font-bold text-yellow-900">{results.cpu_utilization}%</div>
        </div>
      </div>

      {/* Gantt Chart */}
      <div>
        <h4 className="text-lg font-semibold text-gray-900 mb-3">Gantt Chart</h4>
        <div className="bg-gray-50 p-4 rounded-lg">
          <div className="flex items-center mb-2">
            <div className="flex items-center space-x-4 text-sm">
              <div className="flex items-center">
                <div className="w-4 h-4 bg-blue-500 mr-2"></div>
                <span>CPU Execution</span>
              </div>
              <div className="flex items-center">
                <div className="w-4 h-4 bg-red-500 mr-2"></div>
                <span>I/O Operations</span>
              </div>
            </div>
          </div>
          <div className="flex items-center mb-4">
            {results.gantt_chart.map((entry, index) => {
              let backgroundColor, displayText, title;
              
              if (entry.pid === -1) {
                // CPU Idle
                backgroundColor = '#9ca3af'; // gray-400
                displayText = 'IDLE';
                title = 'CPU Idle Time';
              } else if (entry.is_io) {
                // I/O Operation
                backgroundColor = '#ef4444'; // red-500
                displayText = `P${entry.pid}-I/O`;
                title = `P${entry.pid} I/O Operation`;
              } else {
                // CPU Execution
                backgroundColor = `hsl(${(entry.pid * 60) % 360}, 70%, 50%)`;
                displayText = `P${entry.pid}`;
                title = `P${entry.pid} CPU Execution`;
              }
              
              return (
                <div key={index} className="flex-1 min-w-0">
                  <div 
                    className="h-12 flex items-center justify-center text-white font-medium text-sm border-r border-white"
                    style={{ backgroundColor }}
                    title={title}
                  >
                    {displayText}
                  </div>
                  <div className="text-xs text-center mt-1">
                    {entry.start_time}-{entry.end_time}
                  </div>
                </div>
              );
            })}
          </div>
          
          {/* Gantt Chart Legend */}
          <div className="flex flex-wrap gap-4 mb-4 text-sm">
            <div className="flex items-center">
              <div className="w-4 h-4 bg-blue-500 mr-2"></div>
              <span>CPU Execution</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-red-500 mr-2"></div>
              <span>I/O Operation</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-gray-400 mr-2"></div>
              <span>CPU Idle</span>
            </div>
          </div>
          
          <div className="text-sm text-gray-600">
            Total Execution Time: {results.total_execution_time} time units
          </div>
        </div>
      </div>

      {/* Process Metrics Table */}
      <div>
        <h4 className="text-lg font-semibold text-gray-900 mb-3">Process Metrics</h4>
        <div className="overflow-x-auto">
          <table className="min-w-full border border-gray-300">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">PID</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Arrival</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Burst</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Completion</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Turnaround</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Waiting</th>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Response</th>
              </tr>
            </thead>
            <tbody>
              {results.process_metrics.map((process, index) => (
                <tr key={index} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-2 font-medium">P{process.pid}</td>
                  <td className="px-4 py-2">{process.arrival_time}</td>
                  <td className="px-4 py-2">{process.burst_time}</td>
                  <td className="px-4 py-2">{process.completion_time}</td>
                  <td className="px-4 py-2">{process.turnaround_time}</td>
                  <td className="px-4 py-2">{process.waiting_time}</td>
                  <td className="px-4 py-2">{process.response_time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

const BankersAlgorithmResults = ({ results }) => {
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-gray-900">Banker's Algorithm Results</h3>
      
      {/* Safety Status */}
      <div className={`p-4 rounded-lg ${
        results.is_safe ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
      }`}>
        <div className="flex items-center">
          <div className="flex-shrink-0">
            {results.is_safe ? (
              <svg className="h-6 w-6 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            ) : (
              <svg className="h-6 w-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
            )}
          </div>
          <div className="ml-3">
            <h4 className={`text-lg font-medium ${
              results.is_safe ? 'text-green-800' : 'text-red-800'
            }`}>
              {results.is_safe ? 'SAFE STATE' : 'UNSAFE STATE'}
            </h4>
            <p className={`text-sm ${
              results.is_safe ? 'text-green-700' : 'text-red-700'
            }`}>
              {results.message}
            </p>
          </div>
        </div>
      </div>

      {/* Safe Sequence */}
      {results.is_safe && results.safe_sequence && (
        <div>
          <h4 className="text-lg font-semibold text-gray-900 mb-3">Safe Sequence</h4>
          <div className="flex items-center space-x-2">
            {results.safe_sequence.map((processId, index) => (
              <React.Fragment key={index}>
                <div className="bg-green-100 text-green-800 px-3 py-2 rounded font-medium">
                  P{processId}
                </div>
                {index < results.safe_sequence.length - 1 && (
                  <div className="text-gray-400">→</div>
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Need Matrix */}
      <div>
        <h4 className="text-lg font-semibold text-gray-900 mb-3">Need Matrix (Max - Allocation)</h4>
        <div className="overflow-x-auto">
          <table className="min-w-full border border-gray-300">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">Process</th>
                {results.need_matrix[0] && results.need_matrix[0].map((_, index) => (
                  <th key={index} className="px-4 py-2 text-left text-sm font-medium text-gray-700 border-b">
                    R{index}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {results.need_matrix.map((row, rowIndex) => (
                <tr key={rowIndex} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-2 font-medium">P{rowIndex}</td>
                  {row.map((cell, colIndex) => (
                    <td key={colIndex} className="px-4 py-2">{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Allocation Steps */}
      <div>
        <h4 className="text-lg font-semibold text-gray-900 mb-3">Allocation Steps</h4>
        <div className="space-y-3 max-h-64 overflow-y-auto">
          {results.allocation_steps.map((step, index) => (
            <div key={index} className="bg-gray-50 p-3 rounded-lg">
              <div className="text-sm font-medium text-gray-900">
                Step {step.step}
                {step.process_id >= 0 && ` - Process P${step.process_id}`}
              </div>
              <div className="text-sm text-gray-700 mt-1">
                {step.explanation}
              </div>
              {step.remaining_available.length > 0 && (
                <div className="text-xs text-gray-500 mt-2">
                  Available: [{step.remaining_available.join(', ')}]
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Total Resources */}
      <div>
        <h4 className="text-lg font-semibold text-gray-900 mb-3">System Resources</h4>
        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="text-sm font-medium text-blue-800 mb-2">Total System Resources</div>
          <div className="flex items-center space-x-4">
            {results.total_resources.map((resource, index) => (
              <div key={index} className="text-center">
                <div className="text-xs text-blue-600">R{index}</div>
                <div className="text-lg font-bold text-blue-900">{resource}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResultsDisplay;