import React from 'react';
import ChatAssistant from './ChatAssistant';

const Dashboard = ({ studentEmail }) => {
  return (
    <div style={{ maxWidth: "800px", margin: "0 auto", padding: "20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
        <h1>Student Dashboard</h1>
        <div>
          <span style={{ marginRight: "10px" }}>Welcome, {studentEmail}</span>
          <button 
            onClick={() => {
              localStorage.removeItem('token');
              window.location.href = '/';
            }}
            style={{ padding: "8px 12px", backgroundColor: "#f44336", color: "white", border: "none", borderRadius: "4px", cursor: "pointer" }}
          >
            Logout
          </button>
        </div>
      </div>
      
      <div style={{ display: "flex", height: "calc(100vh - 150px)" }}>
        <div style={{ width: "30%", padding: "15px", backgroundColor: "#f5f5f5", borderRadius: "8px", marginRight: "20px", color:'red'}}>
          <h2>Student Resources</h2>
          <ul style={{ listStyleType: "none", padding: 0 }}>
            <li style={{ padding: "10px 0", borderBottom: "1px solid #ddd" }}>Course Materials</li>
            <li style={{ padding: "10px 0", borderBottom: "1px solid #ddd" }}>Assignments</li>
            <li style={{ padding: "10px 0", borderBottom: "1px solid #ddd" }}>Grades</li>
            <li style={{ padding: "10px 0", borderBottom: "1px solid #ddd" }}>Schedule</li>
            <li style={{ padding: "10px 0" }}>Settings</li>
          </ul>
        </div>
        
        <div style={{ width: "70%", backgroundColor: "black", borderRadius: "8px", boxShadow: "0 2px 4px rgba(0,0,0,0.1)" }}>
          <div style={{ padding: "15px", borderBottom: "1px solid #eee" }}>
            <h2>AI Assistant Chat</h2>
            <p>Ask questions about your courses, assignments, or any student-related queries.</p>
          </div>
          <div style={{ height: "calc(100% - 100px)" }}>
            <ChatAssistant />
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;