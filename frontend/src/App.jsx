import React, { useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import Dashboard from "./components/Dashboard";

function App() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [studentEmail, setStudentEmail] = useState("");
  
  // Check if user is already authenticated on component mount
  useEffect(() => {
    const token = localStorage.getItem("token");
    const storedEmail = localStorage.getItem("studentEmail");
    if (token) {
      setIsAuthenticated(true);
      setStudentEmail(storedEmail || "");
    }
  }, []);

  const handleLogin = async (e) => {
    e.preventDefault();

    try {
      const response = await axios.post("http://127.0.0.1:8000/login", {
        email,
        password,
      });

      console.log('Login response:', response.data);
      if (response.data && response.data.access_token) {
        // Store JWT token and email in localStorage for future API requests
        localStorage.setItem("token", response.data.access_token);
        localStorage.setItem("studentEmail", response.data.email);
        setStudentEmail(response.data.email);
        setIsAuthenticated(true);
        setMessage(`Login successful! Welcome ${response.data.email}`);
      } else {
        setMessage("Login failed. No access token received.");
      }
    } catch (error) {
      console.error(error);
      setMessage("Login failed. Check server or credentials.");
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      handleLogin(e);
    }
  };

  const LoginForm = () => (
    <div style={{ maxWidth: "400px", margin: "50px auto", textAlign: "center", padding: "20px", backgroundColor: "#f5f5f5", borderRadius: "8px", boxShadow: "0 2px 10px rgba(0,0,0,0.1)" }}>
      <h2>Student Portal Login</h2>
      <form onSubmit={handleLogin}>
        <div style={{ marginBottom: "15px" }}>
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            onKeyDown={handleKeyDown}
            required
            style={{ 
              width: "100%", 
              padding: "12px", 
              borderRadius: "4px", 
              border: "1px solid #ccc",
              boxSizing: "border-box",
              fontSize: "16px"
            }}
          />
        </div>
        <div style={{ marginBottom: "20px" }}>
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            onKeyDown={handleKeyDown}
            required
            style={{ 
              width: "100%", 
              padding: "12px", 
              borderRadius: "4px", 
              border: "1px solid #ccc",
              boxSizing: "border-box",
              fontSize: "16px"
            }}
          />
        </div>
        <button 
          type="submit" 
          style={{ 
            padding: "12px 24px", 
            backgroundColor: "#4CAF50", 
            color: "white", 
            border: "none", 
            borderRadius: "4px", 
            cursor: "pointer",
            fontSize: "16px",
            width: "100%"
          }}
        >
          Login
        </button>
      </form>
      {message && <p style={{ marginTop: "15px", color: message.includes("failed") ? "#f44336" : "#4CAF50" }}>{message}</p>}
    </div>
  );

  return (
    <Router>
      <Routes>
        <Route path="/" element={isAuthenticated ? <Navigate to="/dashboard" /> : <LoginForm />} />
        <Route path="/dashboard" element={isAuthenticated ? <Dashboard studentEmail={studentEmail} /> : <Navigate to="/" />} />
      </Routes>
    </Router>
  );
}

export default App;
