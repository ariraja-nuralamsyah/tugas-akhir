import { Bot, User } from 'lucide-react';
import { formatDate } from '../../utils/formatters';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const ChatMessage = ({ message, role, timestamp }) => {
  const isUser = role === 'user';

  return (
    <div className={`flex gap-3 mb-4 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
        isUser ? 'bg-blue-500' : 'bg-purple-500'
      }`}>
        {isUser ? (
          <User className="w-5 h-5 text-white" />
        ) : (
          <Bot className="w-5 h-5 text-white" />
        )}
      </div>

      {/* Message Bubble */}
      <div className={`flex flex-col max-w-[70%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`rounded-2xl px-4 py-3 ${
          isUser 
            ? 'bg-blue-500 text-white rounded-tr-none' 
            : 'bg-white border border-gray-200 text-gray-900 rounded-tl-none shadow-sm'
        }`}>
          {isUser ? (
            // User messages: plain text
            <p className="text-sm whitespace-pre-wrap break-words leading-relaxed">
              {message}
            </p>
          ) : (
            // AI messages: render markdown
            <div className="text-sm prose prose-sm max-w-none">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  // Customize markdown rendering
                  p: ({ children }) => (
                    <p className="mb-2 last:mb-0 leading-relaxed text-gray-900">
                      {children}
                    </p>
                  ),
                  strong: ({ children }) => (
                    <strong className="font-bold text-gray-900">
                      {children}
                    </strong>
                  ),
                  em: ({ children }) => (
                    <em className="italic text-gray-800">
                      {children}
                    </em>
                  ),
                  ul: ({ children }) => (
                    <ul className="list-disc list-inside mb-2 space-y-1">
                      {children}
                    </ul>
                  ),
                  ol: ({ children }) => (
                    <ol className="list-decimal mb-2 space-y-1 pl-5">
                      {children}
                    </ol>
                  ),
                  li: ({ children }) => {
                    return (
                      <li className="text-gray-900 leading-relaxed" style={{ display: 'list-item' }}>
                        {children}
                      </li>
                    );
                  },
                  hr: () => (
                    <hr className="my-3 border-gray-300" />
                  ),
                  blockquote: ({ children }) => (
                    <blockquote className="border-l-4 border-purple-500 pl-3 py-1 my-2 italic text-gray-700">
                      {children}
                    </blockquote>
                  ),
                  code: ({ inline, children }) => (
                    inline ? (
                      <code className="bg-gray-100 text-purple-600 px-1.5 py-0.5 rounded text-xs font-mono">
                        {children}
                      </code>
                    ) : (
                      <code className="block bg-gray-100 text-gray-800 p-2 rounded text-xs font-mono overflow-x-auto my-2">
                        {children}
                      </code>
                    )
                  ),
                  a: ({ href, children }) => (
                    <a 
                      href={href} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-purple-600 hover:text-purple-700 underline"
                    >
                      {children}
                    </a>
                  ),
                }}
              >
                {message}
              </ReactMarkdown>
            </div>
          )}
        </div>
        
        {/* Timestamp */}
        {timestamp && (
          <span className="text-xs text-gray-400 mt-1 px-2">
            {formatDate(timestamp, 'time')}
          </span>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;
