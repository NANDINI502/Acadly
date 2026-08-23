import { useState, useRef, useEffect } from 'react';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import clsx from '../../utils/clsx';

interface Message {
  id: string;
  sender: 'student' | 'professor' | 'system';
  content: string;
  timestamp: string;
}

interface DisputeChatProps {
  messages: Message[];
  onSendMessage: (content: string) => void;
  status: 'open' | 'resolved';
}

export function DisputeChat({ messages, onSendMessage, status }: DisputeChatProps) {
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim()) {
      onSendMessage(inputValue.trim());
      setInputValue('');
    }
  };

  return (
    <div className="flex flex-col h-[500px] bg-surface-raised border border-border rounded-lg overflow-hidden">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center text-text-muted">
            No messages yet. Start the dispute below.
          </div>
        ) : (
          messages.map((msg) => (
            <div 
              key={msg.id} 
              className={clsx(
                'flex flex-col max-w-[80%]',
                msg.sender === 'student' ? 'ml-auto items-end' : 'mr-auto items-start'
              )}
            >
              <div 
                className={clsx(
                  'px-4 py-2 rounded-2xl',
                  msg.sender === 'student' ? 'bg-accent text-white rounded-br-none' : 
                  msg.sender === 'professor' ? 'bg-surface-sunken text-text-primary rounded-bl-none' :
                  'bg-warning/10 text-warning text-sm w-full text-center rounded-lg max-w-full italic'
                )}
              >
                {msg.content}
              </div>
              <span className="text-xs text-text-muted mt-1 px-1">
                {msg.sender === 'student' ? 'You' : msg.sender === 'professor' ? 'Professor' : 'System'} • {new Date(msg.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
              </span>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>
      
      {status === 'open' ? (
        <form onSubmit={handleSubmit} className="p-4 border-t border-border bg-surface flex gap-2">
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Type your message..."
            className="flex-1"
          />
          <Button type="submit" disabled={!inputValue.trim()}>Send</Button>
        </form>
      ) : (
        <div className="p-4 border-t border-border bg-surface-sunken text-center text-text-secondary text-sm">
          This dispute has been resolved.
        </div>
      )}
    </div>
  );
}
