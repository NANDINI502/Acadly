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
    <div className="max-w-7xl mx-auto space-y-8">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-display font-bold text-text-primary">Dashboard</h1>
          <p className="text-text-secondary mt-1">Overview of your courses and assignments</p>
        </div>
        <Link to="/professor/assignments/new">
          <Button>Create New Assignment</Button>
        </Link>
      </div>

      <DashboardCards stats={stats} />

      <div className="bg-white/40 backdrop-blur-md border border-white/50 rounded-2xl overflow-hidden shadow-xl">
        <div className="px-6 py-5 border-b border-white/40 bg-white/30 backdrop-blur-sm">
          <h2 className="text-xl font-display font-bold text-text-primary">Recent Assignments</h2>
        </div>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Title</TableHead>
              <TableHead>Created At</TableHead>
              <TableHead>Submissions</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="text-right">Action</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {assignments.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-8 text-text-muted">
                  No assignments created yet.
                </TableCell>
              </TableRow>
            ) : (
              assignments.map((assignment) => (
                <TableRow key={assignment.id}>
                  <TableCell className="font-medium">{assignment.title}</TableCell>
                  <TableCell>{new Date(assignment.created_at || assignment.createdAt).toLocaleDateString()}</TableCell>
                  <TableCell>{assignment.submissionCount || 0}</TableCell>
                  <TableCell>
                    <Badge variant={assignment.status === 'active' ? 'success' : 'default'}>
                      {assignment.status || 'Active'}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-right">
                    <Link to={`/professor/assignments/${assignment.id}`}>
                      <Button variant="outline" size="sm">View Details</Button>
                    </Link>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
