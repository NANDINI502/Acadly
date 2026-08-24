import { Card, CardContent } from '../ui/Card';
import { Layers, Users, Calendar } from 'lucide-react';

interface DashboardStats {
  totalAssignments: number;
  activeSubmissions: number;
  needsReview: number;
}

export function DashboardCards({ stats }: { stats: DashboardStats }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 w-full">
      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_4px_20px_rgba(0,0,0,0.04)] rounded-xl overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_8px_30px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-5 h-full">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-lg bg-orange-100 flex items-center justify-center text-orange-500">
              <Layers size={18} />
            </div>
            <div className="text-2xl font-bold text-slate-800">{stats.totalAssignments}</div>
          </div>
          <p className="text-sm text-slate-600 leading-snug">
            Total assignments created. Track submissions & sync syllabus.
          </p>
          <div className="mt-auto pt-2 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Assignments
          </div>
        </CardContent>
      </Card>
      
      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_4px_20px_rgba(0,0,0,0.04)] rounded-xl overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_8px_30px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-5 h-full">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-lg bg-blue-100 flex items-center justify-center text-blue-500">
              <Users size={18} />
            </div>
            <div className="text-2xl font-bold text-slate-800">{stats.activeSubmissions}</div>
          </div>
          <p className="text-sm text-slate-600 leading-snug">
            Recent submissions from students to review.
          </p>
          <div className="mt-auto pt-2 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Submissions
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_4px_20px_rgba(0,0,0,0.04)] rounded-xl overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_8px_30px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-5 h-full">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-lg bg-green-100 flex items-center justify-center text-green-500">
              <Calendar size={18} />
            </div>
            <div className="text-2xl font-bold text-slate-800">{stats.needsReview}</div>
          </div>
          <p className="text-sm text-slate-600 leading-snug">
            Disputes needing your attention to clear.
          </p>
          <div className="mt-auto pt-2 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Disputes
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
