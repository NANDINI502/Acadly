import { Navigate, Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { LayoutDashboard, PlusCircle, LogOut, Settings, Hexagon } from 'lucide-react';

export default function ProfessorLayout() {
  const { user, loading, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  if (loading) return <div>Loading...</div>;
  if (!user) return <Navigate to="/professor/login" replace />;

  const handleLogout = () => {
    logout();
    navigate('/professor/login');
  };

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="flex h-screen w-full overflow-hidden bg-transparent font-body text-slate-800 p-4 sm:p-8">
      
      {/* Floating App Container */}
      <div className="flex w-full h-full bg-white/40 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] rounded-[2rem] overflow-hidden border border-white/60">
        
        {/* Slim Icon Sidebar */}
        <aside className="w-20 bg-white/20 border-r border-white/30 flex flex-col items-center py-8 gap-8 shadow-[4px_0_24px_-10px_rgba(0,0,0,0.05)] z-10 flex-shrink-0">
          <div className="w-10 h-10 bg-slate-900 rounded-xl flex items-center justify-center text-white mb-4 shadow-lg shadow-slate-900/20">
            <Hexagon size={24} fill="currentColor" />
          </div>
          
          <nav className="flex-1 flex flex-col items-center gap-4 w-full">
            <Link 
              to="/professor/dashboard" 
              className={`p-3 rounded-2xl transition-all duration-300 ${isActive('/professor/dashboard') ? 'bg-white shadow-sm text-slate-900 scale-110' : 'text-slate-500 hover:text-slate-800 hover:bg-white/50'}`}
              title="Dashboard"
            >
              <LayoutDashboard size={24} />
            </Link>
            <Link 
              to="/professor/assignments/new" 
              className={`p-3 rounded-2xl transition-all duration-300 ${isActive('/professor/assignments/new') ? 'bg-white shadow-sm text-slate-900 scale-110' : 'text-slate-500 hover:text-slate-800 hover:bg-white/50'}`}
              title="Create Assignment"
            >
              <PlusCircle size={24} />
            </Link>
            <button 
              className="p-3 rounded-2xl transition-all duration-300 text-slate-500 hover:text-slate-800 hover:bg-white/50 mt-auto"
              title="Settings"
            >
              <Settings size={24} />
            </button>
            <button 
              onClick={handleLogout} 
              className="p-3 rounded-2xl transition-all duration-300 text-slate-500 hover:text-danger hover:bg-white/50"
              title="Logout"
            >
              <LogOut size={24} />
            </button>
          </nav>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 flex flex-col min-w-0 bg-transparent relative">
          
          {/* Top Header */}
          <header className="h-20 flex items-center justify-between px-10 z-0">
            <div className="flex items-center gap-3">
              <span className="text-sm font-semibold text-slate-500 flex items-center gap-2">
                <Hexagon size={16} /> Acadly v2.4
              </span>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm font-medium text-slate-700 bg-white/50 px-4 py-2 rounded-full shadow-sm border border-white/60">
                Daily Nixtio
              </span>
              <button className="bg-slate-900 text-white text-sm font-medium px-5 py-2 rounded-full shadow-lg shadow-slate-900/20 hover:scale-105 transition-transform flex items-center gap-2">
                <span className="text-lg leading-none">✨</span> Upgrade
              </button>
            </div>
          </header>

          {/* Scrollable Content */}
          <div className="flex-1 overflow-y-auto overflow-x-hidden rounded-br-[2rem]">
            <Outlet />
          </div>

        </main>
      </div>
    </div>
  );
}
