import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { api } from '../../api/client';
import { Card, CardContent } from '../../components/ui/Card';

export default function VerifyEmail() {
  const { token } = useParams<{ token: string }>();
  const navigate = useNavigate();
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading');
  const [message, setMessage] = useState('Verifying your email...');

  useEffect(() => {
    if (!token) {
      setStatus('error');
      setMessage('Invalid verification link.');
      return;
    }

    const verify = async () => {
      try {
        const res = await api.auth.verifyEmail(token);
        setStatus('success');
        setMessage(res.data.message || 'Email verified successfully.');
        setTimeout(() => {
          navigate('/professor/login');
        }, 3000);
      } catch (err: any) {
        setStatus('error');
        setMessage(err.response?.data?.detail || 'Failed to verify email. The link might be invalid or expired.');
      }
    };

    verify();
  }, [token, navigate]);

  return (
    <div className="min-h-screen bg-surface flex items-center justify-center p-4">
      <div className="w-full max-w-md text-center space-y-6">
        <h1 className="text-4xl font-display font-bold text-accent mb-2">Acadly</h1>
        
        <Card>
          <CardContent className="p-8 space-y-4">
            <h2 className="text-2xl font-display font-semibold">Email Verification</h2>
            
            {status === 'loading' && (
              <div className="text-text-secondary animate-pulse">
                {message}
              </div>
            )}
            
            {status === 'success' && (
              <div className="p-4 bg-success/10 border border-success/20 rounded-md text-success">
                <p className="font-medium mb-2">{message}</p>
                <p className="text-sm">Redirecting to login...</p>
              </div>
            )}
            
            {status === 'error' && (
              <div className="p-4 bg-danger/10 border border-danger/20 rounded-md text-danger">
                <p className="font-medium">{message}</p>
              </div>
            )}
            
            {(status === 'success' || status === 'error') && (
              <div className="pt-4">
                <Link to="/professor/login" className="text-accent hover:underline text-sm font-medium">
                  Return to Login
                </Link>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
