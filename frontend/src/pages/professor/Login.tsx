import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Input } from '../../components/ui/Input';
import { useAuth } from '../../hooks/useAuth';
import { api } from '../../api/client';

export default function Login() {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      if (isLogin) {
        await login(email, password);
        navigate('/professor/dashboard');
      } else {
        const msg = await register(name, email, password);
        setSuccess(msg || 'Registration successful. Please check your email to verify your account.');
        setIsLogin(true); // Switch to login view
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || err.response?.data?.message || 'Authentication failed. Please try again.');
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
          <p className="text-slate-500 font-medium">AI-driven platform for professors</p>
        </div>

        <div className="bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] rounded-[2rem] border border-white/60 overflow-hidden">
          <div className="p-8 sm:p-10">
            <h2 className="text-2xl font-display font-bold text-slate-800 mb-8 text-center">
              {isLogin ? 'Welcome back' : 'Create an account'}
            </h2>
            
            {error && (
              <div className="mb-6 p-4 bg-danger/10 border border-danger/20 rounded-xl text-danger text-sm font-medium flex flex-col gap-2">
                <div>{error}</div>
                {error.includes('Email not verified') && email && (
                  <button 
                    type="button" 
                    onClick={async () => {
                      try {
                        setLoading(true);
                        const res = await api.auth.resendVerification({ email });
                        setSuccess(res.data.message || 'Verification email sent. Please check your inbox.');
                        setError('');
                      } catch (err: any) {
                        setError(err.response?.data?.detail || 'Failed to resend verification email.');
                      } finally {
                        setLoading(false);
                      }
                    }}
                    className="text-xs font-bold underline text-danger hover:text-red-700 text-left w-max"
                  >
                    Resend Verification Email
                  </button>
                )}
              </div>
            )}
            
            {success && (
              <div className="mb-6 p-4 bg-success/10 border border-success/20 rounded-xl text-success text-sm font-medium">
                {success}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-5">
              {!isLogin && (
                <Input
                  label="Full Name"
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Prof. Smith"
                  required={!isLogin}
                />
              )}
              
              <Input
                label="Email Address"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="professor@university.edu"
                required
              />
              
              <div className="space-y-1">
                <Input
                  label="Password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                />
                {isLogin && (
                  <div className="text-right pt-1">
                    <button 
                      type="button" 
                      onClick={() => navigate('/professor/forgot-password')}
                      className="text-sm text-slate-500 hover:text-accent font-medium transition-colors focus:outline-none"
                    >
                      Forgot Password?
                    </button>
                  </div>
                )}
              </div>
              
              <button 
                type="submit" 
                disabled={loading}
                className="w-full mt-8 bg-slate-900 text-white py-3 rounded-xl font-semibold shadow-lg shadow-slate-900/20 hover:scale-[1.02] transition-transform disabled:opacity-70"
              >
                {loading ? 'Processing...' : (isLogin ? 'Sign In' : 'Sign Up')}
              </button>
            </form>
            
            <div className="mt-8 text-center text-sm font-medium text-slate-500">
              {isLogin ? "Don't have an account? " : "Already have an account? "}
              <button 
                type="button" 
                className="text-slate-900 hover:text-accent transition-colors focus:outline-none"
                onClick={() => {
                  setIsLogin(!isLogin);
                  setError('');
                  setSuccess('');
                }}
              >
                {isLogin ? 'Sign up here' : 'Log in instead'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
