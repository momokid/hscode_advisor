import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import Skeleton from "../common/Skeleton";
import "./Login.css";

const Login: React.FC = () => {
  const [username, setUsername] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await fetch("http://127.0.0.1:8000/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        // FastAPI OAuth2 password flow expects form data
        body: new URLSearchParams({
          username: username, // or whatever your state variable is
          password: password,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        // Store the token we verified in the last step
        localStorage.setItem("token", data.access_token);
        // Redirect to your dashboard or update context
        window.location.href = "/dashboard";
      } else {
        alert("Login failed. Please check your credentials.");
      }
    } catch (error) {
      console.error("Error logging in:", error);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append("username", username);
    formData.append("password", password);

    try {
      const response = await axios.post(
        "http://localhost:8000/auth/token",
        formData,
      );
      localStorage.setItem("token", response.data.access_token);
      navigate("/dashboard");
    } catch (err) {
      setError("Invalid credentials. Please contact your administrator.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="auth-wrapper">
        <div className="auth-card">
          <Skeleton type="text" width="40%" height="24px" className="mb-20" />
          <Skeleton type="rect" height="45px" className="mb-15" />
          <Skeleton type="rect" height="45px" className="mb-15" />
          <Skeleton type="rect" height="50px" />
        </div>
      </div>
    );
  }

  return (
    <div className="auth-wrapper">
      <div className="auth-card">
        <header className="auth-header">
          <h1>
            HSCODE<span>ADVISOR</span>
          </h1>
          <p>Enterprise Compliance Portal</p>
        </header>

        <form onSubmit={handleLogin} className="auth-form">
          <div className="form-group">
            <label>Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. j.doe@logistics.com"
              required
            />
          </div>

          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>

          {error && <div className="error-banner">{error}</div>}

          <button type="submit" className="login-btn">
            Secure Sign In
          </button>
        </form>

        <footer className="auth-footer">
          <p>HS Code Advisor v1.0 — Logistics Classification System</p>
        </footer>
      </div>
    </div>
  );
};

export default Login;
