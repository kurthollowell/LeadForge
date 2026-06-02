import React, { useState } from 'react';
import { login, register } from '../services/api';

export default function LoginPage({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const fn = isRegister ? register : login;
      const result = await fn(email, password, name);
      if (result.error) { setError(result.detail || 'Error'); return; }
      onLogin(result);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Connection error');
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center">
      <div className="bg-slate-800 rounded-xl p-8 w-full max-w-md border border-slate-700">
        <h1 className="text-3xl font-bold text-center text-forge-400 mb-2">⚒️ LeadForge</h1>
        <p className="text-slate-400 text-center mb-6">Credit Card Sales Lead Platform</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          {isRegister && (
            <input value={name} onChange={e => setName(e.target.value)} placeholder="Your name" className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:border-forge-500" />
          )}
          <input value={email} onChange={e => setEmail(e.target.value)} type="email" placeholder="Email" required className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:border-forge-500" />
          <input value={password} onChange={e => setPassword(e.target.value)} type="password" placeholder="Password" required className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:border-forge-500" />
          {error && <p className="text-red-400 text-sm">{error}</p>}
          <button type="submit" className="w-full bg-forge-600 hover:bg-forge-500 text-white font-semibold py-2.5 rounded-lg transition">{isRegister ? 'Create Account' : 'Sign In'}</button>
        </form>

        <p className="text-slate-400 text-sm text-center mt-4">
          {isRegister ? 'Already have an account?' : "Don't have an account?"}{' '}
          <button onClick={() => setIsRegister(!isRegister)} className="text-forge-400 hover:underline">{isRegister ? 'Sign In' : 'Register'}</button>
        </p>
      </div>
    </div>
  );
}
