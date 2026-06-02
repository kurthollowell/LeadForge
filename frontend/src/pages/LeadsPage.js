import React, { useState, useEffect } from 'react';
import { listLeads, deleteLead } from '../services/api';

export default function LeadsPage({ onSelect }) {
  const [leads, setLeads] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [industry, setIndustry] = useState('');
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const pageSize = 20;

  const fetchLeads = () => {
    setLoading(true);
    const params = { page, page_size: pageSize, sort_by: 'score' };
    if (industry) params.industry = industry;
    if (status) params.status = status;
    listLeads(params).then(data => {
      setLeads(data.leads || []);
      setTotal(data.total || 0);
    }).catch(() => {}).finally(() => setLoading(false));
  };

  useEffect(() => { fetchLeads(); }, [page, industry, status]);

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">📋 Leads</h2>

      {/* Filters */}
      <div className="flex gap-3 mb-4 flex-wrap">
        <select value={industry} onChange={e => { setIndustry(e.target.value); setPage(1); }}
          className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm">
          <option value="">All Industries</option>
          <option value="restaurant">Restaurants</option>
          <option value="retail">Retail</option>
          <option value="medical">Medical</option>
          <option value="dental">Dental</option>
          <option value="auto_repair">Auto Repair</option>
          <option value="salon">Salons</option>
          <option value="gym">Gyms</option>
          <option value="hotel">Hotels</option>
        </select>
        <select value={status} onChange={e => { setStatus(e.target.value); setPage(1); }}
          className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm">
          <option value="">All Status</option>
          <option value="new">New</option>
          <option value="contacted">Contacted</option>
          <option value="interested">Interested</option>
          <option value="meeting">Meeting Set</option>
          <option value="closed">Closed</option>
        </select>
        <span className="text-sm text-slate-400 self-center">{total} total</span>
      </div>

      {loading ? <p className="text-slate-400">Loading...</p> : (
        <>
          <div className="bg-slate-800 border border-slate-700 rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-700 text-slate-400">
                  <th className="text-left px-4 py-3">Business</th>
                  <th className="text-left px-4 py-3 hidden md:table-cell">Location</th>
                  <th className="text-center px-4 py-3">Rating</th>
                  <th className="text-center px-4 py-3">Score</th>
                  <th className="text-center px-4 py-3 hidden lg:table-cell">CC Vol/mo</th>
                  <th className="text-center px-4 py-3">Status</th>
                  <th className="text-right px-4 py-3">Actions</th>
                </tr>
              </thead>
              <tbody>
                {leads.map(lead => (
                  <tr key={lead.id} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                    <td className="px-4 py-3">
                      <p className="text-white font-medium">{lead.name}</p>
                      <p className="text-slate-500 text-xs">{lead.industry || lead.category}</p>
                    </td>
                    <td className="px-4 py-3 text-slate-400 hidden md:table-cell">{lead.city}, {lead.state}</td>
                    <td className="px-4 py-3 text-center">{lead.rating ? `⭐ ${lead.rating}` : '-'}</td>
                    <td className="px-4 py-3 text-center font-semibold text-forge-400">{lead.score || '-'}</td>
                    <td className="px-4 py-3 text-center text-green-400 hidden lg:table-cell">${(lead.cc_volume_estimate || 0).toLocaleString()}</td>
                    <td className="px-4 py-3 text-center">
                      <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${
                        lead.status === 'new' ? 'bg-blue-900/50 text-blue-300' :
                        lead.status === 'contacted' ? 'bg-yellow-900/50 text-yellow-300' :
                        lead.status === 'interested' ? 'bg-purple-900/50 text-purple-300' :
                        lead.status === 'meeting' ? 'bg-green-900/50 text-green-300' :
                        lead.status === 'closed' ? 'bg-emerald-900/50 text-emerald-300' :
                        'bg-slate-700 text-slate-400'
                      }`}>{lead.status}</span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button onClick={() => onSelect(lead.id)} className="text-forge-400 hover:text-forge-300 text-xs font-medium mr-2">View</button>
                      <button onClick={async () => { if (window.confirm('Delete this lead?')) { await deleteLead(lead.id); fetchLeads(); } }} className="text-red-400 hover:text-red-300 text-xs">Del</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex justify-center gap-2 mt-4">
              <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="px-3 py-1.5 bg-slate-700 rounded text-sm disabled:opacity-50">← Prev</button>
              <span className="px-3 py-1.5 text-slate-400 text-sm">Page {page} of {totalPages}</span>
              <button disabled={page >= totalPages} onClick={() => setPage(page + 1)} className="px-3 py-1.5 bg-slate-700 rounded text-sm disabled:opacity-50">Next →</button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
