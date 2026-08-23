import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../../api/client';
import { useAutosave } from '../../hooks/useAutosave';
import { AssignmentLanding } from '../../components/student/AssignmentLanding';
import { QuestionView } from '../../components/student/QuestionView';
import { AnswerInput } from '../../components/student/AnswerInput';
import { Button } from '../../components/ui/Button';
import { ProgressBar } from '../../components/ui/ProgressBar';
import { Modal } from '../../components/ui/Modal';
import { Input } from '../../components/ui/Input';

export default function AssignmentPage() {
  const { token } = useParams<{ token: string }>();
  const navigate = useNavigate();
  
  const [assignment, setAssignment] = useState<any>(null);
  const [questions, setQuestions] = useState<any[]>([]);
  const [currentIndex, setCurrentIndex] = useState(-1); // -1 means landing page
  const [answers, setAnswers] = useState<Record<string, string>>({});
  
  const [loading, setLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  const [studentName, setStudentName] = useState('');
  const [studentEmail, setStudentEmail] = useState('');
  const [showIdentityModal, setShowIdentityModal] = useState(false);
  
  const { status: autosaveStatus, save } = useAutosave(token || '');

  useEffect(() => {
    if (!token) return;
    
    const verifyToken = async () => {
      try {
        const res = await api.student.verifyToken(token);
        setAssignment(res.data);
        if (res.data?.student?.name) {
          setStudentName(res.data.student.name);
          setStudentEmail(res.data.student.email);
        }
        if (res.data?.roster_entry?.status === 'submitted' || res.data?.roster_entry?.status === 'graded') {
          navigate(`/a/${token}/results`, { replace: true });
          return;
        }
      } catch (err) {
        console.error("Invalid token", err);
      } finally {
        setLoading(false);
      }
    };
    
    verifyToken();
  }, [token, navigate]);

  const handleStart = async () => {
    if (!token) return;
    try {
      setLoading(true);
      const res = await api.student.getQuestions(token);
      setQuestions(res.data || []);
      setCurrentIndex(0);
    } catch (err) {
      console.error("Failed to fetch questions", err);
      setShowIdentityModal(true);
    } finally {
      setLoading(false);
    }
  };

  const submitIdentity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;
    
    setShowIdentityModal(false);
    
    try {
      const res = await api.student.getQuestions(token);
      setQuestions(res.data || []);
      setCurrentIndex(0);
    } catch (err) {
      console.error("Failed to fetch questions", err);
    }
  };

  const handleAnswerChange = (val: string) => {
    if (!questions[currentIndex]) return;
    const qId = questions[currentIndex].id;
    
    setAnswers(prev => ({ ...prev, [qId]: val }));
    
    // Trigger autosave
    save({ questionId: qId, answer: val });
  };

  const handleNext = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
    }
  };

  const handlePrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
    }
  };

  const handleSubmit = async () => {
    if (!token) return;
    if (!window.confirm("Are you sure you want to submit? You won't be able to change your answers.")) return;
    
    setIsSubmitting(true);
    try {
      // Ensure final save happens before submit
      await api.student.submit(token);
      navigate(`/a/${token}/results`);
    } catch (err) {
      console.error("Failed to submit", err);
      alert("Failed to submit assignment. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading) return <div className="h-full flex items-center justify-center">Loading assignment...</div>;
  if (!assignment) return <div className="h-full flex items-center justify-center text-danger">Invalid or expired assignment link.</div>;

  if (currentIndex === -1) {
    return (
      <>
        <AssignmentLanding
          title={assignment.title}
          professorName={assignment.professorName}
          totalQuestions={assignment.totalQuestions}
          onStart={handleStart}
        />
        
        <Modal 
          isOpen={showIdentityModal} 
          onClose={() => setShowIdentityModal(false)}
          title="Enter your details to begin"
        >
          <form onSubmit={submitIdentity} className="space-y-4">
            <Input 
              label="Full Name" 
              value={studentName}
              onChange={(e) => setStudentName(e.target.value)}
              required
            />
            <Input 
              label="Student Email" 
              type="email"
              value={studentEmail}
              onChange={(e) => setStudentEmail(e.target.value)}
              required
            />
            <div className="pt-4 flex justify-end">
              <Button type="submit">Begin Assessment</Button>
            </div>
          </form>
        </Modal>
      </>
    );
  }

  const currentQuestion = questions[currentIndex];
  const progress = ((currentIndex) / questions.length) * 100;

  return (
    <div className="w-full max-w-4xl mx-auto py-8">
      <div className="mb-8">
        <ProgressBar progress={progress} />
      </div>
      
      <QuestionView
        questionNumber={currentIndex + 1}
        totalQuestions={questions.length}
        text={currentQuestion.text}
        points={currentQuestion.points}
      >
        <AnswerInput
          value={answers[currentQuestion.id] || ''}
          onChange={handleAnswerChange}
          status={autosaveStatus}
        />
        
        <div className="flex justify-between items-center mt-8 pt-6 border-t border-border">
          <Button 
            variant="outline" 
            onClick={handlePrev}
            disabled={currentIndex === 0}
          >
            Previous
          </Button>
          
          {currentIndex === questions.length - 1 ? (
            <Button 
              variant="primary" 
              onClick={handleSubmit}
              isLoading={isSubmitting}
            >
              Submit Assignment
            </Button>
          ) : (
            <Button onClick={handleNext}>
              Next Question
            </Button>
          )}
        </div>
      </QuestionView>
    </div>
  );
}
