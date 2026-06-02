import React, { useState } from 'react';
import { discoverLeads } from '../services/api';

export default function DiscoverPage({ industries }) {
  const [location, setLocation] = useState('');
  const [industry, setIndustry] = useState('');
  const [radius, setRadius] = useState(5000);
  const [minRating, setMinRating] = useState(4.0);
  const [maxResults, setMaxResults] = useState(50);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleSearch = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const data = await discoverLeads(location, radius, industry || null, minRating, maxResults);
      setResult(data);
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || 'Search failed');
    }
    setLoading(false);
  };

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">🔍 Discover Leads</h2>

      <form onSubmit={handleSearch} className="bg-slate-800 border border-slate-700 rounded-xl p-6 space-y-4">
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm text-slate-400 mb-1">Location</label>
            <input value={location} onChange={e => setLocation(e.target.value)} placeholder="e.g. Denver, CO" required
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-forge-500" />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-1">Industry</label>
            <select value={industry} onChange={e => setIndustry(e.target.value)}
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-forge-500">
              <option value="">All Industries</option>
              {industries.map(ind => (
                <option key={ind.key} value={ind.key}>{ind.label} ({ind.cc_volume_weight * 100}% CC weight)</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-1">Min Rating</label>
            <select value={minRating} onChange={e => setMinRating(Number(e.target.value))}
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-forge-500">
              {[3.0, 3.5, 4.0, 4.5].map(r => <option key={r} value={r}>{r}+ stars</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-1">Max Results</label>
            <select value={maxResults} onChange={e => setMaxResults(Number(e.target.value))}
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-forge-500">
              {[20, 50, 100].map(n => <option key={n} value={n}>{n}</option>)}
            </select>
          </div>
        </div>

        <button type="submit" disabled={loading}
          className="bg-forge-600 hover:bg-forge-500 disabled:bg-slate-600 text-white font-semibold px-6 py-2.5 rounded-lg transition">
          {loading ? '🔍 Searching...' : '🚀 Discover Leads'}
        </button>
      </form>

      {error && <div className="mt-4 bg-red-900/30 border border-red-700 rounded-xl p-4 text-red-300">{error}</div>}

      {result && (
        <div className="mt-6">
          <div className="bg-slate-800 border border-slate-700 rounded-xl p-4 mb-4">
            <p className="text-forge-400 font-semibold">Found {result.count} leads</p>
            <p className="text-sm text-slate-400">{result.message}</p>
          </div>

          {result.leads?.length > 0 && (
            <div className="bg-slate-800 border border-slate-700 rounded-xl overflow-hidden">
              <div className="p-3 border-b border-slate-700 text-sm text-slate-400 font-medium">Top 10 Preview</div>
              {result.leads.map((lead, i) => (
                <div key={lead.place_id} className="flex items-center justify-between px-4 py-3 border-b border-slate-700/50 hover:bg-slate-700/30">
                  <div className="flex-1">
                    <p className="font-medium text-white">{i + 1}. {lead.name}</p>
                    <p className="text-sm text-slate-400">{lead.address}</p>
                  </div>
                  <div className="text-right text-sm">
                    <p className="text-forge-400 font-semibold">Score: {lead.score}</p>
                    <p className="text-slate-400">⭐ {lead.rating} ({lead.review_count})</p>
                    <p className="text-green-400">${(lead.cc_volume_estimate || 0).toLocaleString()}/mo</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
