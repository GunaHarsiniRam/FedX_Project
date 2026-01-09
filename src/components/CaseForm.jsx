import React, { useState } from 'react';
import { caseAPI } from '../services/api';

const CaseForm = ({ onCaseCreated }) => {
  const [formData, setFormData] = useState({
    customer_name: '',
    debt_amount: '',
    days_overdue: '',
    customer_age: '',
    previous_payments: '0',
    contact_attempts: '0'
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await caseAPI.createCase(formData);
      onCaseCreated(response.data);
      setFormData({
        customer_name: '',
        debt_amount: '',
        days_overdue: '',
        customer_age: '',
        previous_payments: '0',
        contact_attempts: '0'
      });
    } catch (error) {
      console.error('Error creating case:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h2 className="text-xl font-semibold mb-4">Add New Case</h2>
      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">Customer Name</label>
          <input
            type="text"
            name="customer_name"
            value={formData.customer_name}
            onChange={handleChange}
            required
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium mb-1">Debt Amount ($)</label>
          <input
            type="number"
            name="debt_amount"
            value={formData.debt_amount}
            onChange={handleChange}
            required
            min="0"
            step="0.01"
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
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
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium mb-1">Customer Age</label>
          <input
            type="number"
            name="customer_age"
            value={formData.customer_age}
            onChange={handleChange}
            required
            min="18"
            max="100"
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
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
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium mb-1">Contact Attempts</label>
          <input
            type="number"
            name="contact_attempts"
            value={formData.contact_attempts}
            onChange={handleChange}
            min="0"
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        <div className="md:col-span-2">
          <button
            type="submit"
            disabled={loading}
            className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Creating...' : 'Create Case'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default CaseForm;