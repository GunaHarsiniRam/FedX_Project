import React, { useState, useEffect } from 'react';
import { dashboardAPI, caseAPI } from '../services/api';

const DCADashboard = () => {
  const [metrics, setMetrics] = useState({});
  const [priorityCases, setPriorityCases] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDCAData();
  }, []);

  const fetchDCAData = async () => {
    try {
      const [metricsRes, casesRes] = await Promise.all([
        dashboardAPI.getDCADashboard(),
        caseAPI.getPrioritizedCases()
      ]);
      
      setMetrics(metricsRes.data);
      setPriorityCases(casesRes.data.slice(0, 10));
    } catch (error) {
      console.error('Error fetching DCA data:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateCaseStatus = async (caseId, newStatus) => {
    try {
      await caseAPI.updateCase(caseId, { status: newStatus });
      fetchDCAData(); // Refresh data
    } catch (error) {
      console.error('Error updating case:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Loading DCA Dashboard...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-green-600 to-teal-600 text-white p-6 rounded-lg">
        <h1 className="text-3xl font-bold">My Collection Dashboard</h1>
        <p className="text-green-100 mt-2">Manage your assigned cases efficiently</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-3 bg-blue-100 rounded-lg">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Assigned Cases</p>
              <p className="text-2xl font-semibold text-gray-900">{metrics.assigned_cases || 0}</p>
              <p className="text-xs text-blue-600">Active: {metrics.active_cases || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-3 bg-green-100 rounded-lg">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Resolution Rate</p>
              <p className="text-2xl font-semibold text-gray-900">{metrics.resolution_rate || 0}%</p>
              <p className="text-xs text-green-600">Resolved: {metrics.resolved_cases || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-3 bg-red-100 rounded-lg">
              <svg className="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z"></path>
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">High Priority</p>
              <p className="text-2xl font-semibold text-gray-900">{metrics.high_priority_cases || 0}</p>
              <p className="text-xs text-red-600">SLA Risk: {metrics.sla_at_risk || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-3 bg-yellow-100 rounded-lg">
              <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path>
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Recovery Rate</p>
              <p className="text-2xl font-semibold text-gray-900">{metrics.avg_recovery_rate || 0}%</p>
              <p className="text-xs text-yellow-600">${(metrics.resolved_amount || 0).toLocaleString()}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Priority Cases Table */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b">
          <h2 className="text-xl font-semibold">Top Priority Cases</h2>
          <p className="text-sm text-gray-600">AI-ranked cases requiring immediate attention</p>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Amount</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Days Overdue</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">AI Score</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Recommendation</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {priorityCases.map((case_item) => (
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
                      case_item.status === 'follow_up' ? 'bg-purple-100 text-purple-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {case_item.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      {case_item.status === 'assigned' && (
                        <button
                          onClick={() => updateCaseStatus(case_item.id, 'in_progress')}
                          className="text-blue-600 hover:text-blue-900"
                        >
                          Start
                        </button>
                      )}
                      {case_item.status === 'in_progress' && (
                        <button
                          onClick={() => updateCaseStatus(case_item.id, 'follow_up')}
                          className="text-purple-600 hover:text-purple-900"
                        >
                          Follow Up
                        </button>
                      )}
                      {case_item.status === 'follow_up' && (
                        <button
                          onClick={() => updateCaseStatus(case_item.id, 'resolved')}
                          className="text-green-600 hover:text-green-900"
                        >
                          Resolve
                        </button>
                      )}
                    </div>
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

export default DCADashboard;