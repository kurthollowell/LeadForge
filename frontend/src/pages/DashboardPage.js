import React, { useState, useEffect } from 'react';
import { getDashboard } from '../services/api';

export default function DashboardPage() {
  const [stats, setStats] = useState(null);

  useEffect(() => { getDashboard().then(setStats).catch(() => {}); }, []);

  if (!stats) return <p className="text-slate-400">Loading dashboard...</p>;

  const cards = [
    { label: 'Total Leads', value: stats.total_leads, color: 'text-forge-400' },
    { label: 'New', value: stats.new_leads, color: 'text-green-400' },
    { label: 'Contacted', value: stats.contacted, color: 'text-yellow-400' },
    { label: 'Interested', value: stats.interested, color: 'text-blue-400' },
    { label: 'Meetings Set', value: stats.meetings_set, color: 'text-purple-400' },
    { label: 'Closed', value: stats.closed, color: 'text-emerald-400' },
    { label: 'Emails Sent', value: stats.emails_sent, color: 'text-pink-400' },
  ];

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">📊 Dashboard</h2>
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {cards.map(c => (
          <div key={c.label} className="bg-slate-800 border border-slate-700 rounded-xl p-5">
            <p className="text-slate-400 text-sm">{c.label}</p>
            <p className={`text-3xl font-bold mt-1 ${c.color}`}>{c.value}</p>
          </div>
        ))}
      </div>

      {/* Quick actions */}
      <div className="mt-8 bg-slate-800 border border-slate-700 rounded-xl p-6">
        <h3 className="text-lg font-semibold mb-4">Quick Start</h3>
        <div className="grid md:grid-cols-3 gap-4">
          <div className="bg-slate-700/50 rounded-lg p-4">
            <p className="font-medium text-forge-400">🔍 Discover Leads</p>
            <p className="text-sm text-slate-400 mt-1">Search for businesses in a target market</p>
          </div>
          <div className="bg-slate-700/50 rounded-lg p-4">
            <p className="font-medium text-forge-400">📋 Review Leads</p>
            <p className="text-sm text-slate-400 mt-1">Browse scored and prioritized leads</p>
          </div>
          <div className="bg-slate-700/50 rounded-lg p-4">
            <p className="font-medium text-forge-400">✉️ Send Emails</p>
            <p className="text-sm text-slate-400 mt-1">Generate and send personalized outreach</p>
          </div>
        </div>
      </div>
    </div>
  );
}
