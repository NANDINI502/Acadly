import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { DashboardCards } from '../../components/professor/DashboardCards';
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
    <div className="flex flex-col items-center w-full max-w-6xl mx-auto px-6 py-6 overflow-y-auto" style={{ height: '100%' }}>
      {/* Header Area with Mascot */}
      <div className="w-full flex items-center justify-between mb-4 flex-shrink-0">
        <div className="flex-1 min-w-0 mr-4">
          <h1 className="text-3xl font-display font-medium text-slate-800 leading-tight tracking-tight">
            Hi Professor, Ready to Achieve Great Things?
          </h1>
        </div>
        
        {/* Mascot Image - contained, no overflow */}
        <div className="relative flex-shrink-0 w-24 h-24">
          <img src="/mascot.jpg" alt="AI Mascot" className="w-full h-full object-cover rounded-full shadow-lg" style={{ clipPath: "circle(48% at 50% 50%)" }} />
          <div className="absolute -top-1 -right-2 bg-white px-2 py-1 rounded-lg shadow-md rounded-bl-none border border-slate-100">
            <p className="text-[9px] font-medium text-slate-700 whitespace-nowrap">Hey! 👋</p>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="w-full flex-shrink-0 mb-4">
        <DashboardCards stats={stats} />
      </div>

      {/* Assignments Table */}
      <div className="w-full flex-1 min-h-0 bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-2xl overflow-hidden flex flex-col">
        <div className="px-6 py-4 border-b border-white/40 flex justify-between items-center flex-shrink-0">
          <h2 className="text-xl font-display font-bold text-slate-800">Recent Assignments</h2>
          <Link to="/professor/assignments/new">
            <button className="bg-slate-900 text-white px-4 py-2 rounded-xl text-sm font-medium shadow-lg shadow-slate-900/20 hover:scale-105 transition-transform">
              + New Assignment
            </button>
          </Link>
        </div>
        
        <div className="flex-1 overflow-y-auto">
          <table className="w-full text-left border-collapse">
            <thead className="sticky top-0 bg-slate-50/90 backdrop-blur-sm z-10">
              <tr className="border-b border-slate-200/50">
                <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Title</th>
                <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Created</th>
                <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Submissions</th>
                <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100/50">
              {assignments.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-6 py-10 text-center text-slate-500 font-medium">
                    No assignments created yet. Click "+ New Assignment" to get started!
                  </td>
                </tr>
              ) : (
                assignments.map((assignment) => (
                  <tr key={assignment.id} className="hover:bg-white/40 transition-colors">
                    <td className="px-6 py-3.5 font-medium text-slate-800">{assignment.title}</td>
                    <td className="px-6 py-3.5 text-slate-600 text-sm">{new Date(assignment.created_at || assignment.createdAt).toLocaleDateString()}</td>
                    <td className="px-6 py-3.5 text-slate-600 text-sm">{assignment.submissionCount || 0}</td>
                    <td className="px-6 py-3.5">
                      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${assignment.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-700'}`}>
                        {assignment.status || 'Active'}
                      </span>
                    </td>
                    <td className="px-6 py-3.5 text-right">
                      <Link to={`/professor/assignments/${assignment.id}`}>
                        <button className="text-sm font-medium text-blue-600 hover:text-blue-800 hover:underline">
                          View Details →
                        </button>
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
