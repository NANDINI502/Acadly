import { AssignmentForm } from '../../components/professor/AssignmentForm';
import { Card, CardContent } from '../../components/ui/Card';
import { Link } from 'react-router-dom';

export default function CreateAssignment() {
  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-4 text-sm text-text-secondary mb-2">
        <Link to="/professor/dashboard" className="hover:text-accent">Dashboard</Link>
        <span>/</span>
        <span className="text-text-primary font-medium">Create Assignment</span>
      </div>
      
      <div>
        <h1 className="text-3xl font-display font-bold text-text-primary">Create AI-Generated Assignment</h1>
        <p className="text-text-secondary mt-1">Select syllabus topics and upload student roster. The AI generates questions and textbook-grounded grading proofs automatically.</p>
      </div>

      <Card className="mt-8">
        <CardContent className="p-8">
          <AssignmentForm />
        </CardContent>
      </Card>
      
      <div className="bg-accent/5 border border-accent/20 p-5 rounded-xl mt-8 space-y-2">
        <h3 className="font-semibold text-accent flex items-center gap-2">
          <span>⚡</span> How AI Automated Grading & Question Generation Works
        </h3>
        <p className="text-xs text-text-secondary leading-relaxed">
          1. <strong>Automated Questions</strong>: You specify the syllabus topics. The AI retrieves semantic excerpts from the reference textbook (<em>Introduction to Algorithms - CLRS</em>) and creates rigorous exam questions with scoring rubrics and reference solutions.
        </p>
        <p className="text-xs text-text-secondary leading-relaxed">
          2. <strong>Student Assessment</strong>: Each student receives a test link. Anti-paste monitoring and automated autosave ensure integrity.
        </p>
        <p className="text-xs text-text-secondary leading-relaxed">
          3. <strong>Verifiable Evaluation & Proofs</strong>: Upon submission, the AI grades each answer against the rubric and attaches <strong>Authoritative Textbook Proof Citations</strong> so students and professors can verify how marks were calculated.
        </p>
      </div>
    </div>
  );
}
