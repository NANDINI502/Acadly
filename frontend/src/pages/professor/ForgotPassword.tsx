import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Input } from '../../components/ui/Input';
import { api } from '../../api/client';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const res = await api.auth.forgotPassword({ email });
      setSuccess(res.data.message || 'Password reset link sent to your email.');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to send password reset link. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-transparent flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-10">
          <h1 className="text-6xl font-extrabold tracking-tighter text-slate-900 mb-4" style={{ fontFamily: 'Inter, sans-serif' }}>
            Acadly<span className="text-blue-600">.</span>
          </h1>
        </div>

        <div className="bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] rounded-[2rem] border border-white/60 overflow-hidden">
          <div className="p-8 sm:p-10">
            <h2 className="text-2xl font-display font-bold text-slate-800 mb-2">Forgot Password</h2>
            <p className="text-slate-500 font-medium text-sm mb-8">
              Enter your email address and we'll send you a link to reset your password.
            </p>
            
            {error && (
              <div className="mb-6 p-4 bg-danger/10 border border-danger/20 rounded-xl text-danger text-sm font-medium">
                {error}
              </div>
            )}
            
            {success && (
              <div className="mb-6 p-4 bg-success/10 border border-success/20 rounded-xl text-success text-sm font-medium">
                {success}
              </div>
            )}

            {!success ? (
              <form onSubmit={handleSubmit} className="space-y-5">
                <Input
                  label="Email Address"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="professor@university.edu"
                  required
                />
                
                <button 
                  type="submit" 
                  disabled={loading}
                  className="w-full mt-8 bg-slate-900 text-white py-3 rounded-xl font-semibold shadow-lg shadow-slate-900/20 hover:scale-[1.02] transition-transform disabled:opacity-70"
                >
                  {loading ? 'Processing...' : 'Send Reset Link'}
                </button>
              </form>
            ) : null}
            
            <div className="mt-8 text-center">
              <Link to="/professor/login" className="text-slate-900 hover:text-accent font-medium transition-colors text-sm">
                Back to Login
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
