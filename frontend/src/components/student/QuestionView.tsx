import { ReactNode } from 'react';
import { Card, CardContent } from '../ui/Card';

interface QuestionViewProps {
  questionNumber: number;
  totalQuestions: number;
  text: string;
  points: number;
  children: ReactNode;
}

export function QuestionView({ questionNumber, totalQuestions, text, points, children }: QuestionViewProps) {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-display font-semibold text-text-primary">
          Question {questionNumber} of {totalQuestions}
        </h2>
        <span className="text-sm font-medium text-text-secondary bg-surface-sunken px-3 py-1 rounded-full">
          {points} {points === 1 ? 'Point' : 'Points'}
        </span>
      </div>
      
      <Card>
        <CardContent className="p-6">
          <div className="prose prose-slate max-w-none">
            <p className="text-lg text-text-primary leading-relaxed whitespace-pre-wrap">{text}</p>
          </div>
        </CardContent>
      </Card>
      
      <div className="mt-8">
        {children}
      </div>
    </div>
  );
}
