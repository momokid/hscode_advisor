import React from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import Login from "./components/auth/Login";

// A simple helper to check if we have a token
const isAuthenticated = () => {
  const token = localStorage.getItem("token");
  // In a real enterprise app, you'd also check if the token is expired here
  return !!token;
};

// Protected Route Wrapper
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

const App: React.FC = () => {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />

        {/* Dashboard will be protected */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <div style={{ padding: "20px" }}>
                <h1>Dashboard</h1>
                <p>Welcome to the Maersk/DHL Logistics Portal</p>
              </div>
            </ProtectedRoute>
          }
        />

        <Route path="/" element={<Navigate to="/login" replace />} />
      </Routes>
    </Router>
  );
};

export default App;
