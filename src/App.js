import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Login from './auth/Login';
import Navbar from './components/Navbar';
import AdminDashboard from './pages/AdminDashboard';
import DCADashboard from './pages/DCADashboard';
import Cases from './pages/Cases';
import Analytics from './pages/Analytics';
import './styles/main.css';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for existing authentication
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');
    
    if (token && userData) {
      try {
        setUser(JSON.parse(userData));
      } catch (error) {
        console.error('Error parsing user data:', error);
        localStorage.removeItem('token');
        localStorage.removeItem('user');
      }
    }
    
    setLoading(false);
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    setUser(null);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <Navbar user={user} onLogout={handleLogout} />
        
        <main className="max-w-7xl mx-auto py-6 px-4">
          <Routes>
            {/* Admin Routes */}
            {user.role === 'admin' && (
              <>
                <Route path="/admin" element={<AdminDashboard />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/" element={<Navigate to="/admin" replace />} />
              </>
            )}
            
            {/* DCA Routes */}
            {user.role === 'dca' && (
              <>
                <Route path="/dca" element={<DCADashboard />} />
                <Route path="/" element={<Navigate to="/dca" replace />} />
              </>
            )}
            
            {/* Shared Routes */}
            <Route path="/cases" element={<Cases />} />
            
            {/* Fallback */}
            <Route path="*" element={
              <Navigate to={user.role === 'admin' ? '/admin' : '/dca'} replace />
            } />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;