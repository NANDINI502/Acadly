import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { api } from '../../api/client';
import { ResultsView } from '../../components/student/ResultsView';
import { Modal } from '../../components/ui/Modal';
import { DisputeChat } from '../../components/student/DisputeChat';

export default function ResultsPage() {
  const { token } = useParams<{ token: string }>();
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  
  const [disputeModalOpen, setDisputeModalOpen] = useState(false);
  const [activeDisputeQId, setActiveDisputeQId] = useState<string | null>(null);
  const [disputeThread, setDisputeThread] = useState<any>(null);

  useEffect(() => {
    if (!token) return;
    const fetchResults = async () => {
      try {
        const res = await api.student.getResults(token);
        setResults(res.data);
      } catch (err) {
        console.error("Failed to fetch results", err);
      } finally {
        setLoading(false);
      }
    };
    fetchResults();
  }, [token]);

  const handleOpenDispute = async (questionId: string) => {
    setActiveDisputeQId(questionId);
    setDisputeModalOpen(true);
    
    if (token) {
      try {
        const res = await api.student.getDisputeThread(token, questionId);
        setDisputeThread(res.data);
      } catch (err) {
        // Might be 404 if no thread exists yet
        setDisputeThread({ status: 'open', messages: [] });
      }
    }
  };

  const handleSendMessage = async (content: string) => {
    if (!token || !activeDisputeQId) return;
    
    // Optimistic update
    const newMessage = {
      id: Date.now().toString(),
      sender: 'student',
      content,
      timestamp: new Date().toISOString()
    };
    
    setDisputeThread((prev: any) => ({
      ...prev,
      messages: [...(prev?.messages || []), newMessage]
    }));
    
    try {
      await api.student.submitDispute(token, {
        questionId: activeDisputeQId,
        content
      });
    } catch (err) {
      console.error("Failed to send dispute message", err);
      // Revert optimistic update here in a real app
    }
  };

  if (loading) return <div className="h-full flex items-center justify-center">Loading results...</div>;
  if (!results) return <div className="h-full flex items-center justify-center">Results not found.</div>;

  return (
    <div className="w-full max-w-4xl mx-auto py-8">
      <div className="mb-12 text-center">
        <h1 className="text-3xl font-display font-bold text-text-primary mb-2">Your Results</h1>
        <p className="text-text-secondary">Assignment has been graded by AI.</p>
      </div>

      <ResultsView 
        totalScore={results.totalScore}
        maxTotalScore={results.maxTotalScore}
        answers={results.answers}
        onDispute={handleOpenDispute}
      />

      <Modal
        isOpen={disputeModalOpen}
        onClose={() => setDisputeModalOpen(false)}
        title="Dispute Grade"
        className="max-w-2xl"
      >
        <div className="mb-4 text-sm text-text-secondary">
          <p>You can chat directly with the professor regarding this specific question's grade. The AI's feedback has already been attached to this thread.</p>
        </div>
        
        {disputeThread ? (
          <DisputeChat 
            messages={disputeThread.messages || []}
            status={disputeThread.status || 'open'}
            onSendMessage={handleSendMessage}
          />
        ) : (
          <div className="h-64 flex items-center justify-center">Loading chat...</div>
        )}
      </Modal>
    </div>
  );
}
