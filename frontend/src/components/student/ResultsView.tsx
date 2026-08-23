import { Card, CardHeader, CardContent } from '../ui/Card';
import { Button } from '../ui/Button';
import { Badge } from '../ui/Badge';

interface ResultAnswer {
  questionId: string;
  text: string;
  providedAnswer: string;
  score: number;
  maxScore: number;
  feedback: string;
  conceptualGaps?: string[];
  proofChunks?: Array<{ citation?: string; proof_text?: string; text?: string; ideal_reference?: string }>;
  idealAnswer?: string;
}

interface ResultsViewProps {
  totalScore: number;
  maxTotalScore: number;
  answers: ResultAnswer[];
  onDispute: (questionId: string) => void;
}

export function ResultsView({ totalScore, maxTotalScore, answers, onDispute }: ResultsViewProps) {
  const percentage = maxTotalScore > 0 ? (totalScore / maxTotalScore) * 100 : 0;
  
  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      <Card className="text-center overflow-hidden border-accent/30 shadow-md">
        <div className="bg-gradient-to-b from-accent/10 to-surface-raised py-10 px-6">
          <Badge variant={percentage >= 70 ? "success" : percentage >= 40 ? "warning" : "default"} className="mb-3">
            {percentage >= 90 ? "Excellent (A+)" : percentage >= 75 ? "Proficient (A)" : percentage >= 50 ? "Satisfactory (B)" : "Needs Improvement"}
          </Badge>
          <h2 className="text-lg font-display text-text-secondary">Overall Assessment Score</h2>
          <div className="text-6xl font-display font-bold text-accent my-2">
            {totalScore} <span className="text-3xl text-text-muted font-normal">/ {maxTotalScore}</span>
          </div>
          <p className="text-sm font-medium text-text-primary mt-2">
            {percentage.toFixed(1)}% Score • Evaluated & Verified by AI Model
          </p>
        </div>
      </Card>

      <div className="space-y-6">
        <div className="flex items-center justify-between border-b border-border pb-3">
          <h3 className="text-xl font-display font-bold text-text-primary">Detailed Question Breakdown & Proofs</h3>
          <span className="text-xs text-text-muted">Grounded in Introduction to Algorithms (CLRS)</span>
        </div>
        
        {answers.map((answer, index) => {
          const isFullCredit = answer.score === answer.maxScore;
          const isPartial = answer.score > 0 && answer.score < answer.maxScore;
          
          return (
            <Card key={answer.questionId} className="border border-border shadow-sm">
              <CardHeader className="bg-surface-sunken/40">
                <div className="flex justify-between items-start">
                  <div className="flex-1 pr-4">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-semibold px-2 py-0.5 rounded bg-surface border border-border text-text-secondary">
                        Question {index + 1}
                      </span>
                      <span className="text-xs font-medium text-text-muted">
                        {answer.maxScore} marks
                      </span>
                    </div>
                    <p className="text-text-primary mt-1 font-medium leading-relaxed">{answer.text}</p>
                  </div>
                  <div className="ml-2 flex-shrink-0 text-right">
                    <span className={`inline-block px-3 py-1 rounded-full text-sm font-bold ${
                      isFullCredit ? 'bg-success/15 text-success border border-success/30' :
                      isPartial ? 'bg-warning/15 text-warning border border-warning/30' :
                      'bg-danger/15 text-danger border border-danger/30'
                    }`}>
                      {answer.score} / {answer.maxScore}
                    </span>
                  </div>
                </div>
              </CardHeader>
              
              <CardContent className="space-y-6 pt-6">
                {/* Student's Answer */}
                <div>
                  <h4 className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-2">Your Submitted Answer</h4>
                  <div className="bg-surface-sunken p-4 rounded-lg text-text-primary text-sm whitespace-pre-wrap leading-relaxed border border-border/60">
                    {answer.providedAnswer ? (
                      answer.providedAnswer
                    ) : (
                      <span className="italic text-text-muted">No response submitted.</span>
                    )}
                  </div>
                </div>
                
                {/* AI Qualitative Feedback */}
                <div>
                  <h4 className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-2 flex items-center gap-1.5">
                    <span>🤖</span> AI Evaluation & Marks Breakdown
                  </h4>
                  <div className="bg-accent/5 border border-accent/20 p-4 rounded-lg text-text-primary text-sm whitespace-pre-wrap leading-relaxed">
                    {answer.feedback}
                  </div>
                </div>

                {/* Conceptual Gaps (if any) */}
                {answer.conceptualGaps && answer.conceptualGaps.length > 0 && (
                  <div>
                    <h4 className="text-xs font-semibold text-danger uppercase tracking-wider mb-2">Identified Conceptual Gaps</h4>
                    <div className="flex flex-wrap gap-2">
                      {answer.conceptualGaps.map((gap, gIdx) => (
                        <span key={gIdx} className="px-2.5 py-1 bg-danger/10 text-danger border border-danger/20 rounded-md text-xs font-medium">
                          ⚠ {gap}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Proof of Answer & Textbook Citations */}
                <div className="p-4 bg-surface-sunken/80 border border-accent/20 rounded-xl space-y-3">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold text-accent uppercase tracking-wider flex items-center gap-1.5">
                      <span>📖</span> Proof of Answer & Authoritative Textbook Citation
                    </h4>
                    <span className="text-[11px] text-text-muted font-medium bg-surface px-2 py-0.5 rounded border border-border">
                      Verified Reference
                    </span>
                  </div>

                  {answer.proofChunks && answer.proofChunks.length > 0 ? (
                    <div className="space-y-2.5">
                      {answer.proofChunks.map((chunk, cIdx) => (
                        <div key={cIdx} className="bg-surface-raised p-3.5 rounded-lg border border-border/80 text-xs text-text-secondary space-y-1.5">
                          <div className="font-semibold text-text-primary flex items-center gap-1.5 text-[11px]">
                            <svg className="w-3.5 h-3.5 text-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                            </svg>
                            {chunk.citation || "Introduction to Algorithms (CLRS 3rd Edition)"}
                          </div>
                          <p className="italic text-text-secondary leading-relaxed bg-surface-sunken/50 p-2.5 rounded border border-border/40 font-mono text-[11px]">
                            "{chunk.proof_text || chunk.text}"
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : answer.idealAnswer ? (
                    <div className="bg-surface-raised p-3 rounded-lg border border-border text-xs text-text-secondary">
                      <div className="font-semibold text-text-primary mb-1">Standard Reference Solution:</div>
                      <p className="font-mono text-[11px] text-text-primary whitespace-pre-wrap">{answer.idealAnswer}</p>
                    </div>
                  ) : null}
                </div>

                {/* Dispute Button */}
                <div className="pt-2 border-t border-border flex justify-end">
                  <Button variant="outline" size="sm" onClick={() => onDispute(answer.questionId)}>
                    Dispute Question Grade
                  </Button>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

