import React, { useState, useEffect } from 'react';
import { caseAPI } from '../services/api';

const SmartAllocation = ({ onCaseAllocated }) => {
  const [formData, setFormData] = useState({
    fedex_account_id: '',
    customer_name: '',
    debt_amount: '',
    days_overdue: '',
    customer_age: '',
    previous_payments: '0',
    contact_attempts: '0'
  });
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await caseAPI.allocateCase(formData);
      onCaseAllocated(response.data);
      setPrediction(null);
      setFormData({
        fedex_account_id: '',
        customer_name: '',
        debt_amount: '',
        days_overdue: '',
        customer_age: '',
        previous_payments: '0',
        contact_attempts: '0'
      });
    } catch (error) {
      console.error('Error allocating case:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePredict = async () => {
    if (!formData.debt_amount || !formData.days_overdue || !formData.customer_age) {
      return;
    }

    try {
      const response = await caseAPI.predictRecovery(formData);
      setPrediction(response.data);
    } catch (error) {
      console.error('Error predicting:', error);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setPrediction(null); // Clear prediction when form changes
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <div className="flex items-center mb-4">
        <div className="p-2 bg-purple-100 rounded-lg mr-3">
          <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
          </svg>
        </div>
        <h2 className="text-xl font-semibold">Smart Case Allocation</h2>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1">FedEx Account ID</label>
            <input
              type="text"
              name="fedex_account_id"
              value={formData.fedex_account_id}
              onChange={handleChange}
              required
              placeholder="FX123456"
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-1">Customer Name</label>
            <input
              type="text"
              name="customer_name"
              value={formData.customer_name}
              onChange={handleChange}
              required
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-1">Outstanding Amount ($)</label>
            <input
              type="number"
              name="debt_amount"
              value={formData.debt_amount}
              onChange={handleChange}
              required
              min="0"
              step="0.01"
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-1">Days Overdue</label>
            <input
              type="number"
              name="days_overdue"
              value={formData.days_overdue}
              onChange={handleChange}
              required
              min="1"
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-1">Account Age (Years)</label>
            <input
              type="number"
              name="customer_age"
              value={formData.customer_age}
              onChange={handleChange}
              required
              min="0"
              max="50"
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-1">Previous Payments</label>
            <input
              type="number"
              name="previous_payments"
              value={formData.previous_payments}
              onChange={handleChange}
              min="0"
              className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
            />
          </div>
        </div>
        
        {/* AI Prediction Preview */}
        <div className="border-t pt-4">
          <div className="flex justify-between items-center mb-3">
            <h3 className="text-lg font-medium">AI Analysis Preview</h3>
            <button
              type="button"
              onClick={handlePredict}
              className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 text-sm"
            >
              Analyze Case
            </button>
          </div>
          
          {prediction && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-4 bg-gray-50 rounded">
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">
                  {(prediction.recovery_probability * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-gray-600">Recovery Probability</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">High</div>
                <div className="text-sm text-gray-600">Priority Level</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">7 days</div>
                <div className="text-sm text-gray-600">SLA Deadline</div>
              </div>
            </div>
          )}
        </div>
        
        <div className="flex justify-between items-center pt-4">
          <div className="text-sm text-gray-600">
            System will automatically assign to the best-matched DCA
          </div>
          <button
            type="submit"
            disabled={loading}
            className="bg-purple-600 text-white px-6 py-2 rounded hover:bg-purple-700 disabled:opacity-50"
          >
            {loading ? 'Allocating...' : 'Allocate Case'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default SmartAllocation;