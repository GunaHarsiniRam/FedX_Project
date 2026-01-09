import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const Charts = ({ analytics }) => {
  // Recovery probability chart data
  const recoveryData = {
    labels: analytics.recovery_distribution?.map(item => item.label) || [],
    datasets: [
      {
        label: 'Cases',
        data: analytics.recovery_distribution?.map(item => item.count) || [],
        backgroundColor: ['#ef4444', '#f97316', '#eab308', '#22c55e'],
        borderWidth: 1,
      },
    ],
  };

  // Amount distribution chart data
  const amountData = {
    labels: analytics.amount_distribution?.map(item => item.label) || [],
    datasets: [
      {
        label: 'Cases',
        data: analytics.amount_distribution?.map(item => item.count) || [],
        backgroundColor: '#3b82f6',
        borderWidth: 1,
      },
    ],
  };

  // Status distribution for doughnut chart
  const statusData = {
    labels: analytics.status_distribution?.map(item => item.label) || [],
    datasets: [
      {
        data: analytics.status_distribution?.map(item => item.count) || [],
        backgroundColor: ['#fbbf24', '#3b82f6', '#8b5cf6', '#10b981'],
        borderWidth: 2,
        borderColor: '#ffffff',
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  const doughnutOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'bottom',
      },
    },
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold mb-4">Recovery Probability</h3>
        <Bar data={recoveryData} options={chartOptions} />
      </div>
      
      <div className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold mb-4">Amount Distribution</h3>
        <Bar data={amountData} options={chartOptions} />
      </div>
      
      <div className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold mb-4">Case Status</h3>
        <Doughnut data={statusData} options={doughnutOptions} />
      </div>
    </div>
  );
};

export default Charts;