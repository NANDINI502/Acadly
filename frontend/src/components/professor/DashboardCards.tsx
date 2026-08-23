import { Card, CardContent } from '../ui/Card';

interface DashboardStats {
  totalAssignments: number;
  activeSubmissions: number;
  needsReview: number;
}

export function DashboardCards({ stats }: { stats: DashboardStats }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      <Card className="bg-white/40 backdrop-blur-md border border-white/60 shadow-xl rounded-2xl overflow-hidden transform transition hover:scale-105">
        <CardContent className="flex flex-col items-center justify-center p-8">
          <span className="text-5xl font-display font-bold text-accent mb-3 drop-shadow-sm">{stats.totalAssignments}</span>
          <span className="text-sm font-semibold text-text-secondary uppercase tracking-wider">Total Assignments</span>
        </CardContent>
      </Card>
      
      <Card className="bg-white/40 backdrop-blur-md border border-white/60 shadow-xl rounded-2xl overflow-hidden transform transition hover:scale-105">
        <CardContent className="flex flex-col items-center justify-center p-8">
          <span className="text-5xl font-display font-bold text-success mb-3 drop-shadow-sm">{stats.activeSubmissions}</span>
          <span className="text-sm font-semibold text-text-secondary uppercase tracking-wider">Recent Submissions</span>
        </CardContent>
      </Card>

      <Card className="bg-white/40 backdrop-blur-md border border-white/60 shadow-xl rounded-2xl overflow-hidden transform transition hover:scale-105">
        <CardContent className="flex flex-col items-center justify-center p-8">
          <span className="text-5xl font-display font-bold text-warning mb-3 drop-shadow-sm">{stats.needsReview}</span>
          <span className="text-sm font-semibold text-text-secondary uppercase tracking-wider">Disputes to Review</span>
        </CardContent>
      </Card>
    </div>
  );
}
