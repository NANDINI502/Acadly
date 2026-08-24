import { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Input } from '../../components/ui/Input';
import { api } from '../../api/client';

export default function ResetPassword() {
  const { token } = useParams<{ token: string }>();
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }
    
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const res = await api.auth.resetPassword({ token, new_password: password });
      setSuccess(res.data.message || 'Password successfully reset.');
      setTimeout(() => {
        navigate('/professor/login');
      }, 3000);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to reset password. The link might be invalid or expired.');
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
            <h2 className="text-2xl font-display font-bold text-slate-800 mb-6">Reset Password</h2>
            
            {error && (
              <div className="mb-6 p-4 bg-danger/10 border border-danger/20 rounded-xl text-danger text-sm font-medium">
                {error}
              </div>
            )}
            
            {success && (
              <div className="mb-6 p-4 bg-success/10 border border-success/20 rounded-xl text-success text-sm font-medium">
                {success}
                <p className="mt-2 text-xs opacity-80">Redirecting to login...</p>
              </div>
            )}

            {!success ? (
              <form onSubmit={handleSubmit} className="space-y-5">
                <Input
                  label="New Password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                />
                <Input
                  label="Confirm New Password"
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                />
                
                <button 
                  type="submit" 
                  disabled={loading}
                  className="w-full mt-8 bg-slate-900 text-white py-3 rounded-xl font-semibold shadow-lg shadow-slate-900/20 hover:scale-[1.02] transition-transform disabled:opacity-70"
                >
                  {loading ? 'Processing...' : 'Reset Password'}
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
