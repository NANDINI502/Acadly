import { Navigate, Outlet, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export default function ProfessorLayout() {
  const { user, loading, logout } = useAuth();
  const navigate = useNavigate();

  if (loading) return <div>Loading...</div>;
  if (!user) return <Navigate to="/professor/login" replace />;

  const handleLogout = () => {
    logout();
    navigate('/professor/login');
  };

  return (
    <div className="flex h-screen w-full overflow-hidden bg-transparent font-body text-slate-800">
      <aside className="w-64 bg-white/20 backdrop-blur-xl border-r border-white/40 flex flex-col shadow-[4px_0_24px_-10px_rgba(0,0,0,0.1)] z-10">
        <div className="p-8 pb-4">
          <h1 className="text-3xl font-display font-extrabold bg-gradient-to-r from-accent to-[#7c9cb6] bg-clip-text text-transparent">Acadly</h1>
        </div>
        <nav className="flex-1 px-4 py-4 space-y-3">
          <Link to="/professor/dashboard" className="block px-4 py-3 text-sm font-medium text-slate-700 hover:bg-white/40 hover:text-accent hover:shadow-sm transition-all duration-200 rounded-xl">Dashboard</Link>
          <Link to="/professor/assignments/new" className="block px-4 py-3 text-sm font-medium text-slate-700 hover:bg-white/40 hover:text-accent hover:shadow-sm transition-all duration-200 rounded-xl">Create Assignment</Link>
        </nav>
      </aside>
      <main className="flex-1 flex flex-col min-w-0">
        <header className="h-[72px] bg-white/10 backdrop-blur-md border-b border-white/30 flex items-center justify-between px-10 shadow-sm z-0">
          <span className="font-semibold text-slate-700">Welcome, {user.name || 'Professor'}</span>
          <button onClick={handleLogout} className="text-sm font-medium px-4 py-2 rounded-lg text-slate-600 hover:bg-white/30 hover:text-slate-900 transition-colors">Logout</button>
        </header>
        <div className="flex-1 p-10 overflow-y-auto overflow-x-hidden">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
