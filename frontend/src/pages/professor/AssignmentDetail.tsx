import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../../api/client';
import { Button } from '../../components/ui/Button';
import { Card } from '../../components/ui/Card';
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell } from '../../components/ui/Table';
import { Badge } from '../../components/ui/Badge';
import { StudentDetailView } from '../../components/professor/StudentDetailView';
import { MistakePatterns } from '../../components/professor/MistakePatterns';

export default function AssignmentDetail() {
  const { id } = useParams<{ id: string }>();
  const [assignment, setAssignment] = useState<any>(null);
  const [students, setStudents] = useState<any[]>([]);
  const [patterns, setPatterns] = useState<any[]>([]);
  const [selectedStudentId, setSelectedStudentId] = useState<string | null>(null);
  const [studentDetail, setStudentDetail] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<'submissions' | 'patterns'>('submissions');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    const fetchData = async () => {
      try {
        const [assignRes, studentsRes, patternsRes] = await Promise.all([
          api.assignments.getById(id),
          api.dashboard.getStudents(id),
          api.dashboard.getPatterns(id)
        ]);
        setAssignment(assignRes.data);
        setStudents(studentsRes.data);
        setPatterns(patternsRes.data);
      } catch (err) {
        console.error("Failed to load assignment details", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  useEffect(() => {
    if (!id || !selectedStudentId) return;
    const fetchStudentDetail = async () => {
      try {
        const res = await api.dashboard.getStudentDetail(id, selectedStudentId);
        setStudentDetail(res.data);
      } catch (err) {
        console.error("Failed to load student details", err);
      }
    };
    fetchStudentDetail();
  }, [id, selectedStudentId]);

  const handleExport = async () => {
    if (!id) return;
    try {
      const res = await api.dashboard.exportCSV(id);
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${assignment?.title || 'grades'}.csv`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error("Failed to export CSV", err);
    }
  };

  if (loading) return <div>Loading details...</div>;
  if (!assignment) return <div>Assignment not found</div>;

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div className="space-y-1">
          <div className="flex items-center gap-4 text-sm text-text-secondary">
            <Link to="/professor/dashboard" className="hover:text-accent">Dashboard</Link>
            <span>/</span>
            <span className="text-text-primary font-medium">{assignment.title}</span>
          </div>
          <h1 className="text-3xl font-display font-bold text-text-primary">{assignment.title}</h1>
          <div className="flex gap-4 text-sm text-text-secondary">
            <span>Invite Link: <a href={`${window.location.origin}/a/${assignment.inviteToken}`} className="text-accent hover:underline" target="_blank" rel="noreferrer">{window.location.origin}/a/{assignment.inviteToken}</a></span>
          </div>
        </div>
        <div className="flex gap-3">
          <Button variant="outline" onClick={handleExport}>
            <svg className="w-4 h-4 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Export Grades
          </Button>
        </div>
      </div>

      <div className="flex border-b border-border mb-6">
        <button 
          className={`py-3 px-6 font-medium text-sm transition-colors border-b-2 ${activeTab === 'submissions' ? 'border-accent text-accent' : 'border-transparent text-text-secondary hover:text-text-primary'}`}
          onClick={() => setActiveTab('submissions')}
        >
          Submissions
        </button>
        <button 
          className={`py-3 px-6 font-medium text-sm transition-colors border-b-2 ${activeTab === 'patterns' ? 'border-accent text-accent' : 'border-transparent text-text-secondary hover:text-text-primary'}`}
          onClick={() => setActiveTab('patterns')}
        >
          Mistake Patterns
        </button>
      </div>

      {activeTab === 'submissions' && (
        <div className="flex gap-6">
          <div className={`transition-all ${selectedStudentId ? 'w-1/3' : 'w-full'}`}>
            <Card>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Student</TableHead>
                    <TableHead>Score</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {students.map((student) => (
                    <TableRow 
                      key={student.id} 
                      className={`cursor-pointer ${selectedStudentId === student.id ? 'bg-surface-sunken' : ''}`}
                      onClick={() => setSelectedStudentId(student.id)}
                    >
                      <TableCell className="font-medium">
                        {student.name}
                        <div className="text-xs text-text-muted font-normal">{student.email}</div>
                      </TableCell>
                      <TableCell>{student.score !== null ? `${student.score} / ${student.maxScore}` : '-'}</TableCell>
                      <TableCell>
                        <Badge variant={student.status === 'completed' ? 'success' : student.status === 'disputed' ? 'warning' : 'default'}>
                          {student.status.replace('_', ' ').toUpperCase()}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        <svg className="w-5 h-5 text-text-muted inline" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </TableCell>
                    </TableRow>
                  ))}
                  {students.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-8 text-text-muted">No submissions yet.</TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </Card>
          </div>
          
          {selectedStudentId && (
            <div className="w-2/3">
              {studentDetail ? (
                <div className="relative">
                  <button 
                    className="absolute top-4 right-4 z-10 text-text-secondary hover:text-text-primary"
                    onClick={() => setSelectedStudentId(null)}
                  >
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <StudentDetailView student={studentDetail} />
                </div>
              ) : (
                <div className="h-full flex items-center justify-center text-text-muted bg-surface-raised border border-border rounded-lg">
                  Loading student details...
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {activeTab === 'patterns' && (
        <MistakePatterns patterns={patterns} />
      )}
    </div>
  );
}
