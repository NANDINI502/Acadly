import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import { Card, CardContent } from '../../components/ui/Card';
import { useAuth } from '../../hooks/useAuth';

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
    <div className="min-h-screen bg-surface flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-display font-bold text-accent mb-2">Acadly</h1>
          <p className="text-text-secondary">AI-driven assignment platform for professors</p>
        </div>

        <Card>
          <CardContent className="p-8">
            <h2 className="text-2xl font-display font-semibold mb-6">
              {isLogin ? 'Welcome back' : 'Create an account'}
            </h2>
            
            {error && (
              <div className="mb-4 p-3 bg-danger/10 border border-danger/20 rounded-md text-danger text-sm">
                {error}
              </div>
            )}
            
            {success && (
              <div className="mb-4 p-3 bg-success/10 border border-success/20 rounded-md text-success text-sm">
                {success}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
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
                  <div className="text-right">
                    <button 
                      type="button" 
                      onClick={() => navigate('/professor/forgot-password')}
                      className="text-xs text-accent hover:underline focus:outline-none"
                    >
                      Forgot Password?
                    </button>
                  </div>
                )}
              </div>
              
              <Button type="submit" className="w-full mt-6" isLoading={loading}>
                {isLogin ? 'Sign In' : 'Sign Up'}
              </Button>
            </form>
            
            <div className="mt-6 text-center text-sm text-text-secondary">
              {isLogin ? "Don't have an account? " : "Already have an account? "}
              <button 
                type="button" 
                className="text-accent hover:underline font-medium focus:outline-none"
                onClick={() => {
                  setIsLogin(!isLogin);
                  setError('');
                  setSuccess('');
                }}
              >
                {isLogin ? 'Sign up here' : 'Log in instead'}
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
