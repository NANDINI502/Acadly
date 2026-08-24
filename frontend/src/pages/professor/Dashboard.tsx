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
    <div className="h-full flex flex-col items-center max-w-5xl mx-auto pb-48 px-4">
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

      <div className="w-full max-w-5xl mt-4 bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-[2rem] overflow-hidden">
        <div className="px-8 py-6 border-b border-white/40 flex justify-between items-center">
          <h2 className="text-2xl font-display font-bold text-slate-800">Recent Assignments</h2>
          <Link to="/professor/assignments/new">
            <button className="bg-slate-900 text-white px-5 py-2.5 rounded-xl text-sm font-medium shadow-lg shadow-slate-900/20 hover:scale-105 transition-transform">
              + New Assignment
            </button>
          </Link>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200/50 bg-slate-50/50">
                <th className="px-8 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Title</th>
                <th className="px-8 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Created At</th>
                <th className="px-8 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Submissions</th>
                <th className="px-8 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                <th className="px-8 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100/50">
              {assignments.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-8 py-12 text-center text-slate-500 font-medium">
                    No assignments created yet.
                  </td>
                </tr>
              ) : (
                assignments.map((assignment) => (
                  <tr key={assignment.id} className="hover:bg-white/40 transition-colors">
                    <td className="px-8 py-4 font-medium text-slate-800">{assignment.title}</td>
                    <td className="px-8 py-4 text-slate-600">{new Date(assignment.created_at || assignment.createdAt).toLocaleDateString()}</td>
                    <td className="px-8 py-4 text-slate-600">{assignment.submissionCount || 0}</td>
                    <td className="px-8 py-4">
                      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${assignment.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-700'}`}>
                        {assignment.status || 'Active'}
                      </span>
                    </td>
                    <td className="px-8 py-4 text-right">
                      <Link to={`/professor/assignments/${assignment.id}`}>
                        <button className="text-sm font-medium text-blue-600 hover:text-blue-800 hover:underline">
                          View Details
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
