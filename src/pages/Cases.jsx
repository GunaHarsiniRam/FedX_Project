import React, { useState, useEffect } from 'react';
import { caseAPI, aiAPI } from '../services/api';

const Cases = () => {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    fedex_account_id: '',
    customer_name: '',
    amount_due: '',
    days_overdue: '',
    account_age: '',
    previous_recovery_rate: '0.5',
    contact_attempts: '0'
  });
  const [aiPrediction, setAiPrediction] = useState(null);

  useEffect(() => {
    fetchCases();
  }, []);

  const fetchCases = async () => {
    try {
      const response = await caseAPI.getCases({ per_page: 50 });
      setCases(response.data.cases);
    } catch (error) {
      console.error('Error fetching cases:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await caseAPI.createCase(formData);
      setCases([response.data, ...cases]);
      setFormData({
        fedex_account_id: '',
        customer_name: '',
        amount_due: '',
        days_overdue: '',
        account_age: '',
        previous_recovery_rate: '0.5',
        contact_attempts: '0'
      });
      setAiPrediction(null);
      setShowForm(false);
    } catch (error) {
      console.error('Error creating case:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePredict = async () => {
    if (!formData.amount_due || !formData.days_overdue || !formData.account_age) {
      return;
    }

    try {
      const response = await aiAPI.predictRecovery(formData);
      setAiPrediction(response.data);
    } catch (error) {
      console.error('Error getting prediction:', error);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setAiPrediction(null);
  };

  if (loading && cases.length === 0) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading Cases...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Case Management</h1>
          <p className="text-gray-600 mt-2">AI-powered debt collection case management</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700"
        >
          {showForm ? 'Cancel' : 'Add New Case'}
        </button>
      </div>

      {/* Case Creation Form */}
      {showForm && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-semibold mb-4">Create New Case</h2>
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
                <label className="block text-sm font-medium mb-1">Amount Due ($)</label>
                <input
                  type="number"
                  name="amount_due"
                  value={formData.amount_due}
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
                  name="account_age"
                  value={formData.account_age}
                  onChange={handleChange}
                  required
                  min="0"
                  className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-1">Previous Recovery Rate</label>
                <input
                  type="number"
                  name="previous_recovery_rate"
                  value={formData.previous_recovery_rate}
                  onChange={handleChange}
                  min="0"
                  max="1"
                  step="0.1"
                  className="w-full p-2 border rounded focus:ring-2 focus:ring-purple-500"
                />
              </div>
            </div>
            
            {/* AI Prediction Preview */}
            <div className="border-t pt-4">
              <div className="flex justify-between items-center mb-3">
                <h3 className="text-lg font-medium">AI Analysis</h3>
                <button
                  type="button"
                  onClick={handlePredict}
                  className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 text-sm"
                >
                  Get AI Prediction
                </button>
              </div>
              
              {aiPrediction && (
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 p-4 bg-gray-50 rounded">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-green-600">
                      {(aiPrediction.recovery_probability * 100).toFixed(1)}%
                    </div>
                    <div className="text-sm text-gray-600">Recovery Probability</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {aiPrediction.priority_score}
                    </div>
                    <div className="text-sm text-gray-600">Priority Score</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-600">
                      {aiPrediction.priority_level}
                    </div>
                    <div className="text-sm text-gray-600">Priority Level</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-orange-600">
                      {aiPrediction.recommended_action}
                    </div>
                    <div className="text-sm text-gray-600">Recommended Action</div>
                  </div>
                </div>
              )}
            </div>
            
            <div className="flex justify-end space-x-4">
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="px-6 py-2 border border-gray-300 rounded hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="bg-purple-600 text-white px-6 py-2 rounded hover:bg-purple-700 disabled:opacity-50"
              >
                {loading ? 'Creating...' : 'Create Case'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Cases Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="px-6 py-4 border-b">
          <h2 className="text-xl font-semibold">All Cases ({cases.length})</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Amount</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Days Overdue</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">AI Score</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {cases.map((case_item) => (
                <tr key={case_item.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">{case_item.customer_name}</div>
                    <div className="text-sm text-gray-500">{case_item.fedex_account_id}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    ${case_item.amount_due.toLocaleString()}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {case_item.days_overdue} days
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">
                      Priority: {case_item.priority_score.toFixed(0)}
                    </div>
                    <div className="text-sm text-gray-500">
                      Recovery: {(case_item.recovery_probability * 100).toFixed(1)}%
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      case_item.recommended_action === 'call' ? 'bg-blue-100 text-blue-800' :
                      case_item.recommended_action === 'email' ? 'bg-purple-100 text-purple-800' :
                      case_item.recommended_action === 'escalate' ? 'bg-red-100 text-red-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {case_item.recommended_action}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      case_item.status === 'assigned' ? 'bg-yellow-100 text-yellow-800' :
                      case_item.status === 'in_progress' ? 'bg-blue-100 text-blue-800' :
                      case_item.status === 'resolved' ? 'bg-green-100 text-green-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {case_item.status.replace('_', ' ')}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Cases;