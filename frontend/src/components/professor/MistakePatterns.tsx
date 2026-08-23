import { Card, CardHeader, CardContent } from '../ui/Card';
import { Badge } from '../ui/Badge';

interface Pattern {
  id: string;
  description: string;
  frequency: number;
  affectedStudents: number;
  relatedConcepts: string[];
}

interface MistakePatternsProps {
  patterns: Pattern[];
}

export function MistakePatterns({ patterns }: MistakePatternsProps) {
  if (patterns.length === 0) {
    return (
      <Card>
        <CardContent className="p-8 text-center text-text-secondary">
          No clear mistake patterns identified yet. More submissions needed.
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      {patterns.map((pattern) => (
        <Card key={pattern.id}>
          <CardHeader>
            <div className="flex justify-between items-start">
              <h3 className="font-medium text-text-primary text-lg">{pattern.description}</h3>
              <Badge variant="warning">{pattern.frequency}% Frequency</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-4 text-sm text-text-secondary">
              <div className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                </svg>
                <span>Affected {pattern.affectedStudents} students</span>
              </div>
              <div className="flex gap-2">
                {pattern.relatedConcepts.map(concept => (
                  <Badge key={concept} variant="default" className="text-xs">
                    {concept}
                  </Badge>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
