import React, { useState, useEffect } from 'react';
import { getDashboard, getIndustries } from './services/api';

// Pages
import DiscoverPage from './pages/DiscoverPage';
import LeadsPage from './pages/LeadsPage';
import LeadDetail from './pages/LeadDetail';
import DashboardPage from './pages/DashboardPage';
import LoginPage from './pages/LoginPage';

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [user, setUser] = useState(null);
  const [selectedLeadId, setSelectedLeadId] = useState(null);
  const [industries, setIndustries] = useState([]);

  useEffect(() => {
    const token = localStorage.getItem('lf_token');
    if (token) setUser({ token });
    getIndustries().then(setIndustries).catch(() => {});
  }, []);

  if (!user) return <LoginPage onLogin={(u) => { setUser(u); localStorage.setItem('lf_token', u.access_token); }} />;

  const nav = [
    { key: 'dashboard', label: '📊 Dashboard' },
    { key: 'discover', label: '🔍 Discover' },
    { key: 'leads', label: '📋 Leads' },
  ];

  const renderPage = () => {
    switch (page) {
      case 'discover': return <DiscoverPage industries={industries} />;
      case 'leads': return <LeadsPage onSelect={(id) => { setSelectedLeadId(id); setPage('lead-detail'); }} />;
      case 'lead-detail': return <LeadDetail leadId={selectedLeadId} onBack={() => setPage('leads')} />;
      default: return <DashboardPage />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      {/* Nav */}
      <header className="bg-slate-800 border-b border-slate-700 px-6 py-3 flex items-center justify-between">
        <h1 className="text-xl font-bold text-forge-400">⚒️ LeadForge</h1>
        <nav className="flex gap-4">
          {nav.map(n => (
            <button
              key={n.key}
              onClick={() => setPage(n.key)}
              className={`px-3 py-1.5 rounded text-sm font-medium transition ${page === n.key ? 'bg-forge-600 text-white' : 'text-slate-300 hover:text-white hover:bg-slate-700'}`}
            >{n.label}</button>
          ))}
          <button
            onClick={() => { setUser(null); localStorage.removeItem('lf_token'); }}
            className="px-3 py-1.5 rounded text-sm text-slate-400 hover:text-red-400"
          >🚪 Logout</button>
        </nav>
      </header>

      {/* Content */}
      <main className="p-6 max-w-7xl mx-auto">
        {renderPage()}
      </main>
    </div>
  );
}
