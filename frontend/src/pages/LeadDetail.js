import React, { useState, useEffect } from 'react';
import { getLead, updateLead, generateEmail, sendEmail } from '../services/api';
import { enrichLead } from '../services/api';

export default function LeadDetail({ leadId, onBack }) {
  const [lead, setLead] = useState(null);
  const [loading, setLoading] = useState(true);
  const [emailData, setEmailData] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [sending, setSending] = useState(false);
  const [tone, setTone] = useState('professional');
  const [status, setStatus] = useState('');
  const [notes, setNotes] = useState('');
  const [enriching, setEnriching] = useState(false);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    setLoading(true);
    getLead(leadId).then(d => {
      setLead(d);
      setStatus(d.status);
      setNotes(d.notes || '');
    }).catch(() => setMsg('Failed to load lead')).finally(() => setLoading(false));
  }, [leadId]);

  const handleStatusUpdate = async () => {
    try {
      await updateLead(leadId, { status, notes });
      setMsg('✅ Lead updated');
    } catch { setMsg('❌ Update failed'); }
  };

  const handleGenerateEmail = async () => {
    setGenerating(true);
    setEmailData(null);
    try {
      const result = await generateEmail(leadId, tone);
      if (result.error) { setMsg('Email generation failed'); }
      else { setEmailData(result); }
    } catch { setMsg('Email generation failed'); }
    setGenerating(false);
  };

  const handleSend = async () => {
    if (!emailData || !lead.email) { setMsg('No email address or email content'); return; }
    setSending(true);
    try {
      const result = await sendEmail(leadId, lead.email, emailData.subject, emailData.body);
      if (result.id) setMsg('✅ Email sent!');
      else setMsg('❌ Send failed');
    } catch { setMsg('❌ Send failed'); }
    setSending(false);
  };

  if (loading) return <p className="text-slate-400">Loading lead...</p>;
  const handleEnrich = async () => {
    setEnriching(true);
    setMsg('');
    try {
      const result = await enrichLead(leadId);
      if (result.owner_name) setMsg(`✅ Found owner: ${result.owner_name}`);
      else setMsg('ℹ️ No additional info found via SOS');
      // Refresh lead data
      const updated = await getLead(leadId);
      setLead(updated);
    } catch (e) {
      setMsg('❌ Enrichment failed');
    }
    setEnriching(false);
  };

  if (!lead) return <p className="text-red-400">Lead not found</p>;

  return (
    <div>
      <button onClick={onBack} className="text-forge-400 hover:text-forge-300 mb-4 inline-block">← Back to Leads</button>
      
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Lead Info */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <div className="flex justify-between items-start">
              <div>
                <h2 className="text-2xl font-bold text-white">{lead.name}</h2>
                <p className="text-slate-400 mt-1">{lead.address}</p>
                <p className="text-slate-400">{lead.city}, {lead.state} {lead.zip}</p>
              </div>
              <div className="text-right">
                <p className="text-3xl font-bold text-forge-400">{lead.score}</p>
                <p className="text-sm text-slate-400">Lead Score</p>
              </div>
            </div>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <h3 className="font-semibold mb-3">Details</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div><span className="text-slate-400">Phone:</span> <span className="text-white">{lead.phone || '-'}</span></div>
              <div><span className="text-slate-400">Website:</span> {lead.website ? <a href={lead.website} target="_blank" rel="noreferrer" className="text-forge-400 hover:underline">{lead.website}</a> : '-'}</div>
              <div><span className="text-slate-400">Industry:</span> <span className="text-white">{lead.industry || lead.category || '-'}</span></div>
              <div><span className="text-slate-400">Rating:</span> <span className="text-yellow-400">⭐ {lead.rating || '-'} ({lead.review_count || 0} reviews)</span></div>
              <div><span className="text-slate-400">Est. CC Volume:</span> <span className="text-green-400">${(lead.cc_volume_estimate || 0).toLocaleString()}/mo</span></div>
              <div><span className="text-slate-400">Owner:</span> <span className="text-white">{lead.owner_name || 'Unknown'}</span></div>
              <div><span className="text-slate-400">Owner Phone:</span> <span className="text-white">{lead.owner_phone || '-'}</span></div>
              <div><span className="text-slate-400">Email:</span> <span className="text-white">{lead.email || '-'}</span></div>
            </div>

            {/* Enrich button */}
            <div className="mt-4 pt-4 border-t border-slate-700">
              <button onClick={handleEnrich} disabled={enriching}
                className="bg-purple-700 hover:bg-purple-600 disabled:bg-slate-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition">
                {enriching ? '🔍 Searching SOS...' : '🔍 Find Owner via State Records'}
              </button>
              <p className="text-xs text-slate-500 mt-1">Looks up business owner/agent in Colorado Secretary of State database</p>
            </div>
          </div>

          {/* Status & Notes */}
          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <h3 className="font-semibold mb-3">Status & Notes</h3>
            <div className="flex gap-3 items-center mb-3">
              <select value={status} onChange={e => setStatus(e.target.value)}
                className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm">
                <option value="new">New</option>
                <option value="contacted">Contacted</option>
                <option value="interested">Interested</option>
                <option value="meeting">Meeting Set</option>
                <option value="closed">Closed (Won)</option>
                <option value="lost">Lost</option>
              </select>
              <button onClick={handleStatusUpdate} className="bg-forge-600 hover:bg-forge-500 text-white px-4 py-2 rounded-lg text-sm">Update</button>
            </div>
            <textarea value={notes} onChange={e => setNotes(e.target.value)} rows={3} placeholder="Add notes..."
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm placeholder-slate-500" />
          </div>
        </div>

        {/* Email Panel */}
        <div className="space-y-4">
          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <h3 className="font-semibold mb-3">✉️ Email Outreach</h3>
            
            <div className="mb-3">
              <label className="block text-sm text-slate-400 mb-1">Tone</label>
              <select value={tone} onChange={e => setTone(e.target.value)}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm">
                <option value="professional">Professional</option>
                <option value="friendly">Friendly</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>

            <button onClick={handleGenerateEmail} disabled={generating}
              className="w-full bg-forge-600 hover:bg-forge-500 disabled:bg-slate-600 text-white font-semibold py-2.5 rounded-lg text-sm mb-3">
              {generating ? '🤖 Generating...' : '🤖 Generate Email'}
            </button>

            {emailData && (
              <div className="space-y-3">
                <div className="bg-slate-700/50 rounded-lg p-3">
                  <p className="text-xs text-slate-500 mb-1">Subject</p>
                  <p className="text-white text-sm font-medium">{emailData.subject}</p>
                </div>
                <div className="bg-slate-700/50 rounded-lg p-3">
                  <p className="text-xs text-slate-500 mb-1">Body</p>
                  <pre className="text-white text-sm whitespace-pre-wrap font-sans">{emailData.body}</pre>
                </div>

                <input value={lead.email || ''} onChange={e => setLead({...lead, email: e.target.value})} 
                  placeholder="Recipient email" className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm placeholder-slate-500" />

                <button onClick={handleSend} disabled={sending || !lead.email}
                  className="w-full bg-green-600 hover:bg-green-500 disabled:bg-slate-600 text-white font-semibold py-2.5 rounded-lg text-sm">
                  {sending ? '📤 Sending...' : `📤 Send to ${lead.email || '...'}`}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {msg && <div className="mt-4 bg-slate-800 border border-slate-700 rounded-xl p-3 text-sm text-slate-300">{msg}</div>}
    </div>
  );
}
