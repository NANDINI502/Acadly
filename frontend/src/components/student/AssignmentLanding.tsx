import { Button } from '../ui/Button';
import { Card, CardContent } from '../ui/Card';

interface AssignmentLandingProps {
  title: string;
  professorName: string;
  totalQuestions: number;
  onStart: () => void;
}

export function AssignmentLanding({ title, professorName, totalQuestions, onStart }: AssignmentLandingProps) {
  return (
    <Card className="max-w-2xl mx-auto mt-12">
      <CardContent className="p-10 text-center space-y-6">
        <div className="w-16 h-16 bg-accent/10 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg className="w-8 h-8 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <h1 className="text-3xl font-display font-bold text-text-primary">{title}</h1>
        <p className="text-text-secondary text-lg">
          Assigned by Prof. {professorName}
        </p>
        
        <div className="bg-surface-sunken rounded-lg p-6 flex justify-center gap-12 mt-8 mb-8">
          <div>
            <span className="block text-3xl font-bold text-text-primary">{totalQuestions}</span>
            <span className="text-sm text-text-secondary uppercase tracking-wider">Questions</span>
          </div>
          <div>
            <span className="block text-3xl font-bold text-text-primary">AI</span>
            <span className="text-sm text-text-secondary uppercase tracking-wider">Graded</span>
          </div>
        </div>
        
        <div className="pt-4 text-left bg-warning/10 p-4 rounded-md text-sm text-warning mb-6">
          <p className="font-semibold mb-1">Important Instructions:</p>
          <ul className="list-disc pl-5 space-y-1">
            <li>Your answers will be automatically saved as you type.</li>
            <li>Copy-pasting is disabled to ensure academic integrity.</li>
            <li>Do not close this window until you have submitted your assignment.</li>
          </ul>
        </div>
        
        <Button size="lg" className="w-full sm:w-auto" onClick={onStart}>
          Start Assignment
        </Button>
      </CardContent>
    </Card>
  );
}
