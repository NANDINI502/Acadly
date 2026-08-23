import { Card, CardContent, CardHeader } from '../ui/Card';
import { Badge } from '../ui/Badge';

interface StudentData {
  id: string;
  name: string;
  email: string;
  score: number;
  maxScore: number;
  status: 'completed' | 'in_progress' | 'disputed';
  answers: {
    questionId: string;
    text: string;
    providedAnswer: string;
    score: number;
    maxScore: number;
    feedback: string;
    conceptualGaps?: string[];
    proofChunks?: Array<{ citation?: string; proof_text?: string; text?: string }>;
    idealAnswer?: string;
  }[];
}

export function StudentDetailView({ student }: { student: StudentData }) {
  return (
    <div className="space-y-6">
      <Card className="border border-border">
        <CardContent className="flex items-center justify-between p-6">
          <div>
            <h2 className="text-xl font-display font-semibold text-text-primary">{student.name}</h2>
            <p className="text-sm text-text-secondary">{student.email}</p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-accent">
              {student.score} / {student.maxScore}
            </div>
            <Badge 
              variant={student.status === 'completed' ? 'success' : student.status === 'disputed' ? 'warning' : 'default'}
              className="mt-1"
            >
              {student.status.replace('_', ' ').toUpperCase()}
            </Badge>
          </div>
        </CardContent>
      </Card>
      
      <div className="space-y-4">
        <h3 className="text-lg font-display font-semibold text-text-primary">Questions, Answers & Evaluation Proofs</h3>
        {student.answers.map((answer, index) => (
          <Card key={answer.questionId} className="border border-border">
            <CardHeader className="bg-surface-sunken/40">
              <div className="flex justify-between items-start">
                <div className="flex-1 pr-4">
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-surface border border-border text-text-secondary">
                    Question {index + 1}
                  </span>
                  <p className="text-text-primary mt-1 font-medium leading-relaxed">{answer.text}</p>
                </div>
                <div className="ml-2 flex-shrink-0 text-right">
                  <span className="font-bold text-text-primary px-2.5 py-1 bg-surface-raised rounded-md border border-border text-sm">
                    {answer.score} / {answer.maxScore}
                  </span>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4 pt-4">
              <div>
                <h4 className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-1.5">Student's Submission</h4>
                <div className="bg-surface-sunken p-3.5 rounded-md text-text-primary text-sm whitespace-pre-wrap border border-border/50">
                  {answer.providedAnswer || <span className="italic text-text-muted">No answer provided</span>}
                </div>
              </div>
              
              <div>
                <h4 className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-1.5 flex items-center gap-1">
                  <span>🤖</span> AI Grading Feedback
                </h4>
                <div className="bg-accent/5 border border-accent/20 p-3.5 rounded-md text-text-primary text-sm whitespace-pre-wrap leading-relaxed">
                  {answer.feedback}
                </div>
              </div>

              {answer.conceptualGaps && answer.conceptualGaps.length > 0 && (
                <div>
                  <h4 className="text-xs font-semibold text-danger uppercase tracking-wider mb-1.5">Conceptual Gaps</h4>
                  <div className="flex flex-wrap gap-1.5">
                    {answer.conceptualGaps.map((gap, gIdx) => (
                      <span key={gIdx} className="px-2 py-0.5 bg-danger/10 text-danger border border-danger/20 rounded text-xs">
                        {gap}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Proof of Answer / Textbook Evidence */}
              <div className="p-3.5 bg-surface-sunken/80 border border-accent/20 rounded-lg space-y-2">
                <h4 className="text-xs font-bold text-accent uppercase tracking-wider flex items-center gap-1.5">
                  <span>📖</span> Grounding Proof & Textbook Citation
                </h4>
                {answer.proofChunks && answer.proofChunks.length > 0 ? (
                  answer.proofChunks.map((chunk, cIdx) => (
                    <div key={cIdx} className="bg-surface-raised p-2.5 rounded border border-border text-xs text-text-secondary space-y-1">
                      <div className="font-semibold text-text-primary text-[11px]">{chunk.citation || "Introduction to Algorithms (CLRS 3rd Edition)"}</div>
                      <p className="italic font-mono text-[11px] text-text-secondary">{chunk.proof_text || chunk.text}</p>
                    </div>
                  ))
                ) : answer.idealAnswer ? (
                  <div className="bg-surface-raised p-2.5 rounded border border-border text-xs text-text-secondary">
                    <p className="font-mono text-[11px] text-text-secondary">{answer.idealAnswer}</p>
                  </div>
                ) : null}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}

