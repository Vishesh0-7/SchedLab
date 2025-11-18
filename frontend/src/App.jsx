import React, { useState } from 'react';
import CPUSchedulingForm from './components/CPUSchedulingForm';
import BankersAlgorithmForm from './components/BankersAlgorithmForm';
import ResultsDisplay from './components/ResultsDisplay';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('cpu');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleResults = (newResults) => {
    setResults(newResults);
    setError(null);
  };

  const handleError = (errorMessage) => {
    setError(errorMessage);
    setResults(null);
  };

  const handleLoading = (isLoading) => {
    setLoading(isLoading);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            OS Scheduling & Banker's Algorithm Simulator
          </h1>
          <p className="text-lg text-gray-600">
            Simulate CPU scheduling algorithms and deadlock avoidance using Banker's algorithm
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="flex justify-center mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('cpu')}
                className={`py-2 px-4 text-sm font-medium border-b-2 ${
                  activeTab === 'cpu'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                CPU Scheduling
              </button>
              <button
                onClick={() => setActiveTab('bankers')}
                className={`py-2 px-4 text-sm font-medium border-b-2 ${
                  activeTab === 'bankers'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Banker's Algorithm
              </button>
            </nav>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Forms */}
          <div className="bg-white rounded-lg shadow-md p-6">
            {activeTab === 'cpu' ? (
              <CPUSchedulingForm
                onResults={handleResults}
                onError={handleError}
                onLoading={handleLoading}
              />
            ) : (
              <BankersAlgorithmForm
                onResults={handleResults}
                onError={handleError}
                onLoading={handleLoading}
              />
            )}
          </div>

          {/* Results Display */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <ResultsDisplay
              results={results}
              error={error}
              loading={loading}
              activeTab={activeTab}
            />
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-12 text-gray-500">
          <p>Built with React + FastAPI for educational purposes</p>
        </div>
      </div>
    </div>
  );
}

export default App;
