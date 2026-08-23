import { useState } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { FileUpload } from '../ui/FileUpload';
import { Badge } from '../ui/Badge';
import { api } from '../../api/client';
import { useNavigate } from 'react-router-dom';

const SUGGESTED_TOPICS = [
  "Dynamic Programming",
  "Greedy Algorithms",
  "Divide and Conquer",
  "Graph Algorithms (BFS / DFS)",
  "Shortest Paths (Dijkstra)",
  "Minimum Spanning Trees (Kruskal / Prim)",
  "NP-Completeness & Reductions",
  "Matrix Multiplication (Strassen)",
  "Sorting & Order Statistics"
];

export function AssignmentForm() {
  const [subject, setSubject] = useState('Design and Analysis of Algorithms (DAA)');
  const [selectedTopics, setSelectedTopics] = useState<string[]>([
    "Dynamic Programming",
    "Greedy Algorithms",
    "Divide and Conquer"
  ]);
  const [customTopic, setCustomTopic] = useState('');
  const [numQuestions, setNumQuestions] = useState(3);
  const [totalMarks, setTotalMarks] = useState(50);
  const [difficulty, setDifficulty] = useState<'balanced' | 'easy' | 'hard'>('balanced');
  const [deadline, setDeadline] = useState(
    new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().slice(0, 16)
  );
  
  const [rosterFile, setRosterFile] = useState<File | null>(null);
  const [useDemoRoster, setUseDemoRoster] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleToggleTopic = (topic: string) => {
    if (selectedTopics.includes(topic)) {
      if (selectedTopics.length === 1) {
        setError('At least one topic must be selected for the AI to generate questions.');
        return;
      }
      setSelectedTopics(selectedTopics.filter(t => t !== topic));
    } else {
      setSelectedTopics([...selectedTopics, topic]);
      setError('');
    }
  };

  const handleAddCustomTopic = (e: React.FormEvent) => {
    e.preventDefault();
    if (!customTopic.trim()) return;
    if (!selectedTopics.includes(customTopic.trim())) {
      setSelectedTopics([...selectedTopics, customTopic.trim()]);
    }
    setCustomTopic('');
    setError('');
  };

  const downloadSampleRoster = () => {
    const csvContent = "data:text/csv;charset=utf-8," + 
      "Student Name,Email Address,Roll No\n" +
      "Aarav Sharma,aarav.sharma@student.edu,CS2026-001\n" +
      "Priya Patel,priya.patel@student.edu,CS2026-002\n" +
      "Rohan Gupta,rohan.gupta@student.edu,CS2026-003\n" +
      "Ananya Singh,ananya.singh@student.edu,CS2026-004\n";
    
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "student_roster_sample.csv");
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!subject.trim()) {
      setError('Please enter an assignment title / subject.');
      return;
    }
    if (selectedTopics.length === 0) {
      setError('Please select or add at least one topic for AI question generation.');
      return;
    }

    setIsSubmitting(true);
    setError('');

    try {
      const assignmentData = {
        subject: subject.trim(),
        topics: selectedTopics,
        num_questions: Number(numQuestions),
        total_marks: Number(totalMarks),
        deadline: new Date(deadline).toISOString(),
        results_release_mode: 'immediate',
        difficulty_mix: {
          easy: difficulty === 'easy' ? 60 : difficulty === 'hard' ? 10 : 30,
          medium: difficulty === 'easy' ? 30 : difficulty === 'hard' ? 40 : 50,
          hard: difficulty === 'easy' ? 10 : difficulty === 'hard' ? 50 : 20
        }
      };

      const formData = new FormData();
      formData.append('assignment_data', JSON.stringify(assignmentData));
      
      if (rosterFile && !useDemoRoster) {
        formData.append('file', rosterFile);
      }

      await api.assignments.create(formData);
      navigate('/professor/dashboard');
    } catch (err: any) {
      console.error("Assignment creation failed:", err);
      const detail = err.response?.data?.detail || err.message || 'Failed to create assignment. Please check inputs.';
      setError(detail);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-8 max-w-3xl">
      {/* 1. Subject / Title */}
      <div className="space-y-2">
        <Input 
          label="Assignment Title / Subject" 
          value={subject} 
          onChange={(e) => setSubject(e.target.value)} 
          placeholder="e.g. Design and Analysis of Algorithms - Midterm Assessment"
          required
        />
        <p className="text-xs text-text-muted">The AI model will use this subject context along with the textbook index.</p>
      </div>

      {/* 2. Topic Selection for Automated AI Generation */}
      <div className="space-y-3 p-5 bg-surface-sunken/60 border border-border rounded-xl">
        <div className="flex justify-between items-center">
          <div>
            <h3 className="text-sm font-semibold text-text-primary">Syllabus Topics for AI Generation</h3>
            <p className="text-xs text-text-secondary">Click to toggle topics. The AI will automatically generate questions, rubrics, and answer proofs for each selected topic.</p>
          </div>
          <Badge variant="accent">{selectedTopics.length} selected</Badge>
        </div>

        {/* Suggested Chips */}
        <div className="flex flex-wrap gap-2 pt-2">
          {SUGGESTED_TOPICS.map((topic) => {
            const isSelected = selectedTopics.includes(topic);
            return (
              <button
                type="button"
                key={topic}
                onClick={() => handleToggleTopic(topic)}
                className={`px-3 py-1.5 rounded-full text-xs font-medium transition-all cursor-pointer flex items-center gap-1.5 ${
                  isSelected
                    ? 'bg-accent text-white shadow-sm ring-1 ring-accent'
                    : 'bg-surface-raised border border-border text-text-secondary hover:border-accent hover:text-text-primary'
                }`}
              >
                <span>{topic}</span>
                {isSelected ? (
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                  </svg>
                ) : (
                  <span className="text-text-muted">+</span>
                )}
              </button>
            );
          })}
        </div>

        {/* Custom topic add */}
        <div className="flex gap-2 pt-2">
          <input
            type="text"
            value={customTopic}
            onChange={(e) => setCustomTopic(e.target.value)}
            placeholder="Add custom topic (e.g. Backtracking, Network Flow)..."
            className="flex-1 text-xs px-3 py-2 bg-surface-raised border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-accent"
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault();
                handleAddCustomTopic(e);
              }
            }}
          />
          <Button type="button" variant="outline" size="sm" onClick={handleAddCustomTopic}>
            Add Topic
          </Button>
        </div>
      </div>

      {/* 3. Exam Configuration: Questions, Marks, Difficulty, Deadline */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Number of Questions</label>
          <input
            type="number"
            min={1}
            max={10}
            value={numQuestions}
            onChange={(e) => setNumQuestions(Math.max(1, parseInt(e.target.value) || 1))}
            className="w-full px-3 py-2 bg-surface-raised border border-border rounded-lg text-sm text-text-primary focus:ring-1 focus:ring-accent"
          />
          <span className="text-xs text-text-muted mt-1 block">~{Math.round(totalMarks / numQuestions)} marks per question</span>
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Total Marks</label>
          <input
            type="number"
            min={10}
            max={200}
            step={5}
            value={totalMarks}
            onChange={(e) => setTotalMarks(Math.max(10, parseInt(e.target.value) || 10))}
            className="w-full px-3 py-2 bg-surface-raised border border-border rounded-lg text-sm text-text-primary focus:ring-1 focus:ring-accent"
          />
          <span className="text-xs text-text-muted mt-1 block">Graded automatically</span>
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Difficulty Distribution</label>
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value as any)}
            className="w-full px-3 py-2 bg-surface-raised border border-border rounded-lg text-sm text-text-primary focus:ring-1 focus:ring-accent"
          >
            <option value="balanced">Balanced (Easy, Medium, Hard)</option>
            <option value="easy">Introductory (Easy & Medium)</option>
            <option value="hard">Advanced (Rigorous & Hard)</option>
          </select>
          <span className="text-xs text-text-muted mt-1 block">Controls question rigor</span>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-text-primary mb-1">Submission Deadline</label>
        <input
          type="datetime-local"
          value={deadline}
          onChange={(e) => setDeadline(e.target.value)}
          className="w-full max-w-sm px-3 py-2 bg-surface-raised border border-border rounded-lg text-sm text-text-primary focus:ring-1 focus:ring-accent"
          required
        />
      </div>

      {/* 4. Student Roster (Excel / CSV / Demo) */}
      <div className="space-y-4 pt-2 border-t border-border">
        <div className="flex justify-between items-center">
          <div>
            <h3 className="text-sm font-semibold text-text-primary">Student Roster (.xlsx, .xls, .csv)</h3>
            <p className="text-xs text-text-secondary">Upload your class student list. Columns detected automatically (Name, Email, Roll No).</p>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={downloadSampleRoster}
              className="text-xs text-accent hover:underline flex items-center gap-1"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              Download Sample Template
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-start">
          <div className="md:col-span-2">
            <FileUpload 
              onFileSelect={(file) => {
                setRosterFile(file);
                setUseDemoRoster(false);
              }} 
              accept={{
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
                'application/vnd.ms-excel': ['.xls'],
                'text/csv': ['.csv']
              }}
              description="Supports Excel (.xlsx, .xls) and CSV (.csv)"
            />
            {rosterFile && !useDemoRoster && (
              <div className="mt-2 flex items-center justify-between p-2.5 bg-success/10 border border-success/20 rounded-lg text-xs text-success font-medium">
                <span>Selected: {rosterFile.name} ({(rosterFile.size / 1024).toFixed(1)} KB)</span>
                <button type="button" onClick={() => setRosterFile(null)} className="text-danger hover:underline">Remove</button>
              </div>
            )}
          </div>

          <div className="bg-surface-sunken p-4 rounded-lg border border-border space-y-3">
            <h4 className="text-xs font-semibold text-text-primary uppercase tracking-wider">Quick Testing</h4>
            <p className="text-xs text-text-muted leading-relaxed">
              Don't have an Excel file right now? Use the pre-configured demo student roster for 1-click testing.
            </p>
            <Button
              type="button"
              variant={useDemoRoster ? "primary" : "outline"}
              size="sm"
              className="w-full text-xs"
              onClick={() => {
                setUseDemoRoster(!useDemoRoster);
                setRosterFile(null);
              }}
            >
              {useDemoRoster ? "✓ Demo Roster Active" : "Use Demo Students (3 Students)"}
            </Button>
          </div>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-danger/10 border border-danger/30 rounded-lg text-danger text-sm flex items-start gap-2">
          <svg className="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div>{error}</div>
        </div>
      )}

      {/* 5. Submit Button */}
      <div className="pt-4 flex items-center justify-between border-t border-border">
        <div className="text-xs text-text-muted">
          🤖 AI will parse syllabus topics, generate questions, and index citation proofs automatically.
        </div>
        <Button type="submit" isLoading={isSubmitting} size="lg">
          {isSubmitting ? "Generating AI Assignment..." : "Generate AI Assignment"}
        </Button>
      </div>
    </form>
  );
}

