import { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // In a real app, you'd fetch from your API
    // axios.get('http://localhost:8000/api/analytics').then(res => setStats(res.data));
    setStats({
      total_scans: 124,
      fraud_caught: 42,
      most_flagged_module: "Fraud Link Detection",
      chartData: [
        { name: 'Links', fraud: 15, safe: 30 },
        { name: 'Emails', fraud: 10, safe: 25 },
        { name: 'CC', fraud: 8, safe: 20 },
      ]
    });
  }, []);

  if (!stats) return <div>Loading...</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Total Scans</div>
          <div className="text-3xl font-bold mt-2">{stats.total_scans}</div>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Fraud Caught</div>
          <div className="text-3xl font-bold text-red-600 mt-2">{stats.fraud_caught}</div>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Top Threat</div>
          <div className="text-xl font-bold mt-2">{stats.most_flagged_module}</div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm h-96">
        <h3 className="font-semibold mb-6">Fraud vs Safe by Category</h3>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={stats.chartData}>
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="fraud" fill="#ef4444" name="Fraud" />
            <Bar dataKey="safe" fill="#22c55e" name="Safe" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
