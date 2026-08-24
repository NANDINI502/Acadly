import { Card, CardContent } from '../ui/Card';
import { Layers, Users, Calendar } from 'lucide-react';

interface DashboardStats {
  totalAssignments: number;
  activeSubmissions: number;
  needsReview: number;
}

export function DashboardCards({ stats }: { stats: DashboardStats }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6 w-full max-w-6xl">
      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_8px_30px_rgba(0,0,0,0.04)] rounded-[1.5rem] overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_12px_40px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-6 h-full">
          <div className="w-10 h-10 rounded-xl bg-orange-100 flex items-center justify-center text-orange-500 mb-4">
            <Layers size={20} />
          </div>
          <p className="text-base font-medium text-slate-800 leading-snug mb-3">
            Manage your {stats.totalAssignments} created assignments, track submissions, and sync syllabus.
          </p>
          <div className="mt-auto pt-3 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Total Assignments
          </div>
        </CardContent>
      </Card>
      
      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_8px_30px_rgba(0,0,0,0.04)] rounded-[1.5rem] overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_12px_40px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-6 h-full">
          <div className="w-10 h-10 rounded-xl bg-blue-100 flex items-center justify-center text-blue-500 mb-4">
            <Users size={20} />
          </div>
          <p className="text-base font-medium text-slate-800 leading-snug mb-3">
            Stay connected. You have {stats.activeSubmissions} recent submissions from your students to review.
          </p>
          <div className="mt-auto pt-3 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Recent Submissions
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white/80 backdrop-blur-xl border border-white shadow-[0_8px_30px_rgba(0,0,0,0.04)] rounded-[1.5rem] overflow-hidden transform transition-all duration-300 hover:scale-[1.02] hover:shadow-[0_12px_40px_rgba(0,0,0,0.08)]">
        <CardContent className="flex flex-col p-6 h-full">
          <div className="w-10 h-10 rounded-xl bg-green-100 flex items-center justify-center text-green-500 mb-4">
            <Calendar size={20} />
          </div>
          <p className="text-base font-medium text-slate-800 leading-snug mb-3">
            Organize your time efficiently. {stats.needsReview} disputes need your attention to clear.
          </p>
          <div className="mt-auto pt-3 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
            Disputes to Review
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
