import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../../components/ui/Button';
import { DashboardCards } from '../../components/professor/DashboardCards';
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell } from '../../components/ui/Table';
import { Badge } from '../../components/ui/Badge';
import { api } from '../../api/client';

export default function Dashboard() {
  const [stats, setStats] = useState({ totalAssignments: 0, activeSubmissions: 0, needsReview: 0 });
  const [assignments, setAssignments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const [statsRes, assignmentsRes] = await Promise.all([
          api.dashboard.getSummary(),
          api.assignments.list()
        ]);
        
        setStats(statsRes.data);
        setAssignments(assignmentsRes.data);
      } catch (err) {
        console.error("Failed to fetch dashboard data", err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchDashboard();
  }, []);

  if (loading) return <div className="flex items-center justify-center h-full">Loading dashboard...</div>;

  return (
    <div className="h-full flex flex-col items-center max-w-5xl mx-auto pb-32">
      {/* Header Area with Mascot */}
      <div className="w-full flex items-center justify-between mb-10 pt-10">
        <div className="max-w-xl relative z-10">
          <h1 className="text-5xl font-display font-medium text-slate-800 leading-[1.1] tracking-tight">
            Hi Professor, Ready to Achieve Great Things?
          </h1>
        </div>
        
        {/* Mascot Image */}
        <div className="relative z-0 w-64 h-64 -mt-10 mr-10 drop-shadow-[0_20px_50px_rgba(0,0,0,0.15)] animate-[bounce_4s_ease-in-out_infinite]">
          <img src="/mascot.jpg" alt="AI Mascot" className="w-full h-full object-cover rounded-full shadow-[0_0_40px_rgba(255,255,255,0.8)]" style={{ clipPath: "circle(48% at 50% 50%)" }} />
          <div className="absolute -top-4 -right-12 bg-white px-4 py-2 rounded-2xl shadow-lg rounded-bl-none border border-slate-100 animate-pulse">
            <p className="text-xs font-medium text-slate-700">Hey there! 👋<br/>Need a boost?</p>
          </div>
        </div>
      </div>

      <DashboardCards stats={stats} />

      {/* Quick Actions Floating Bar */}
      <div className="fixed bottom-12 left-1/2 transform -translate-x-1/2 bg-white/70 backdrop-blur-2xl border border-white/60 p-2 rounded-[2rem] shadow-[0_20px_60px_-10px_rgba(0,0,0,0.1)] flex flex-col gap-2 z-50 w-full max-w-2xl transition-all duration-300 hover:bg-white/90">
        <div className="px-4 py-2 flex items-center justify-between border-b border-slate-200/50">
          <span className="text-xs font-medium text-slate-500">✨ Quick Actions</span>
          <span className="text-xs font-medium text-slate-400">Powered by Acadly AI</span>
        </div>
        <div className="flex items-center gap-3 p-2">
          <div className="flex-1 bg-transparent border-none flex items-center px-4 text-slate-600 text-sm">
            <span className="mr-3 opacity-50">+</span> Ask Assistant to grade or summarize...
          </div>
          <Link to="/professor/assignments/new">
            <button className="bg-slate-900 text-white px-6 py-2.5 rounded-full text-sm font-medium flex items-center gap-2 shadow-lg shadow-slate-900/20 hover:scale-105 transition-transform">
              Create Assignment
            </button>
          </Link>
          <button className="bg-white text-slate-700 border border-slate-200 px-6 py-2.5 rounded-full text-sm font-medium hover:bg-slate-50 transition-colors">
            View Analytics
          </button>
        </div>
      </div>
    </div>
  );
}
