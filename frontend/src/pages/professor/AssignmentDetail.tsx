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
    <div className="flex flex-col w-full max-w-6xl mx-auto px-6 py-8 space-y-6">
      <div className="flex items-start justify-between gap-4">
        <div className="space-y-1 min-w-0 flex-1">
          <div className="flex items-center gap-2 text-sm text-slate-500 mb-2">
            <Link to="/professor/dashboard" className="hover:text-blue-600 transition-colors">Dashboard</Link>
            <span>/</span>
            <span className="text-slate-700 font-medium truncate">{assignment.title}</span>
          </div>
          <h1 className="text-3xl font-display font-bold text-slate-800 tracking-tight">{assignment.title}</h1>
          <div className="flex gap-4 text-sm text-slate-500 mt-2">
            <span className="truncate block">Invite Link: <a href={`${window.location.origin}/a/${assignment.inviteToken}`} className="text-blue-600 hover:underline break-all" target="_blank" rel="noreferrer">{window.location.origin}/a/{assignment.inviteToken}</a></span>
          </div>
        </div>
        <div className="flex gap-3 flex-shrink-0 pt-6">
          <Button variant="outline" onClick={handleExport} className="bg-white/50 backdrop-blur-sm border-white/60 hover:bg-white/80 text-slate-700 shadow-sm rounded-xl">
            <svg className="w-4 h-4 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Export Grades
          </Button>
        </div>
      </div>

      <div className="flex border-b border-white/30 mb-6">
        <button 
          className={`py-3 px-6 font-medium text-sm transition-colors border-b-2 ${activeTab === 'submissions' ? 'border-blue-600 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'}`}
          onClick={() => setActiveTab('submissions')}
        >
          Submissions
        </button>
        <button 
          className={`py-3 px-6 font-medium text-sm transition-colors border-b-2 ${activeTab === 'patterns' ? 'border-blue-600 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'}`}
          onClick={() => setActiveTab('patterns')}
        >
          Mistake Patterns
        </button>
      </div>

      {activeTab === 'submissions' && (
        <div className="flex gap-6 h-[600px]">
          <div className={`transition-all duration-300 ${selectedStudentId ? 'w-1/3' : 'w-full'}`}>
            <div className="h-full bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-2xl overflow-hidden flex flex-col">
              <Table>
                <TableHeader className="bg-white/40">
                  <TableRow>
                    <TableHead className="text-slate-600 font-medium">Student</TableHead>
                    <TableHead className="text-slate-600 font-medium">Score</TableHead>
                    <TableHead className="text-slate-600 font-medium">Status</TableHead>
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody className="overflow-y-auto">
                  {students.map((student) => (
                    <TableRow 
                      key={student.id} 
                      className={`cursor-pointer transition-colors ${selectedStudentId === student.id ? 'bg-white/80 shadow-sm' : 'hover:bg-white/40'}`}
                      onClick={() => setSelectedStudentId(student.id)}
                    >
                      <TableCell className="font-medium text-slate-800">
                        {student.name}
                        <div className="text-xs text-slate-500 font-normal">{student.email}</div>
                      </TableCell>
                      <TableCell className="text-slate-700">{student.score !== null ? `${student.score} / ${student.maxScore}` : '-'}</TableCell>
                      <TableCell>
                        <Badge variant={student.status === 'completed' ? 'success' : student.status === 'disputed' ? 'warning' : 'default'}>
                          {student.status.replace('_', ' ').toUpperCase()}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        <svg className="w-5 h-5 text-slate-400 inline" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </TableCell>
                    </TableRow>
                  ))}
                  {students.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-8 text-slate-500">No submissions yet.</TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </div>
          </div>
          
          {selectedStudentId && (
            <div className="w-2/3 h-full">
              {studentDetail ? (
                <div className="relative h-full bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-2xl overflow-y-auto">
                  <button 
                    className="absolute top-4 right-4 z-10 p-2 bg-white/50 rounded-full text-slate-500 hover:text-slate-800 hover:bg-white/80 transition-colors"
                    onClick={() => setSelectedStudentId(null)}
                  >
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <StudentDetailView student={studentDetail} />
                </div>
              ) : (
                <div className="h-full flex items-center justify-center text-slate-500 bg-white/60 backdrop-blur-3xl shadow-[0_8px_32px_rgba(0,0,0,0.05)] border border-white/60 rounded-2xl">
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
