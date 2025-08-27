import React, { useState } from 'react';

const ChatAssistant = () => {
  const [messages, setMessages] = useState([
    { id: 1, text: 'Hello! How can I help you today?', sender: 'assistant' }
  ]);
  const [newMessage, setNewMessage] = useState('');

  const handleSendMessage = () => {
    if (newMessage.trim() === '') return;
    
    // Add user message
    const userMessage = {
      id: messages.length + 1,
      text: newMessage,
      sender: 'user'
    };
    
    setMessages([...messages, userMessage]);
    setNewMessage('');
    
    // Simulate AI response after a short delay
    setTimeout(() => {
      const assistantMessage = {
        id: messages.length + 2,
        text: getAIResponse(newMessage),
        sender: 'assistant'
      };
      
      setMessages(prevMessages => [...prevMessages, assistantMessage]);
    }, 1000);
  };

  const getAIResponse = (userMessage) => {
    // Simple response logic - in a real app, this would call an API
    const responses = [
      "I'm here to help with your student questions.",
      "That's an interesting question about your coursework.",
      "Let me check the resources for you.",
      "Is there anything else you'd like to know about your courses?",
      "I can help you with assignments, schedules, and course materials."
    ];
    
    return responses[Math.floor(Math.random() * responses.length)];
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSendMessage();
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div 
        className="chat-messages" 
        style={{ 
          flex: 1, 
          overflowY: 'auto', 
          padding: '15px',
          display: 'flex',
          flexDirection: 'column',
          gap: '10px'
        }}
      >
        {messages.map((message) => (
          <div 
            key={message.id} 
            className={`message ${message.sender}`}
            style={{
              alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start',
              backgroundColor: message.sender === 'user' ? 'black' : 'black',
              padding: '10px 15px',
              borderRadius: '18px',
              maxWidth: '70%',
              wordBreak: 'break-word'
            }}
          >
            {message.text}
          </div>
        ))}
      </div>
      
      <div 
        className="chat-input" 
        style={{ 
          display: 'flex', 
          padding: '15px', 
          borderTop: '1px solid #eee',
          // color:'black'
        }}
      >
        <input
          type="text"
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your message..."
          style={{
            flex: 1,
            padding: '10px 15px',
            borderRadius: '20px',
            border: '1px solid #ddd',
            outline: 'none',
            color:'black'
          }}
        />
        <button
          onClick={handleSendMessage}
          style={{
            marginLeft: '10px',
            padding: '10px 15px',
            backgroundColor: '#4CAF50',
            color: 'white',
            border: 'none',
            borderRadius: '20px',
            cursor: 'pointer'
          }}
        >
          Send
        </button>
      </div>
    </div>
  );
};

export default ChatAssistant;