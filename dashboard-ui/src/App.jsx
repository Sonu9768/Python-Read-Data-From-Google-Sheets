import React, { useState, useEffect, useMemo } from 'react';
import { 
  Play, CheckCircle2, AlertCircle, Search, 
  Terminal, LayoutGrid, Zap, Sparkles, Folder
} from 'lucide-react';
import './index.css';

function App() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [toasts, setToasts] = useState([]);
  
  const [searchQuery, setSearchQuery] = useState('');
  const [activeCategory, setActiveCategory] = useState('All');

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/projects');
      if (!response.ok) throw new Error('Failed to connect to Python backend');
      const data = await response.json();
      setProjects(data);
      setError(null);
    } catch (err) {
      setError('Cannot connect to Python Backend. Make sure api.py is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  const showToast = (message, type = 'success') => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3500);
  };

  const launchProject = async (project) => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/launch/${project.id}`, {
        method: 'POST'
      });
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Launch failed');
      }
      showToast(`Launching ${project.name}...`);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  // Categories extraction
  const allCategories = useMemo(() => {
    const cats = new Set(projects.map(p => p.category));
    return ['All', ...Array.from(cats)];
  }, [projects]);

  // Filtered Projects for the main view
  const filteredProjects = useMemo(() => {
    return projects.filter(project => {
      const matchesSearch = project.name.toLowerCase().includes(searchQuery.toLowerCase()) || 
                            project.desc.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory = activeCategory === 'All' || project.category === activeCategory;
      return matchesSearch && matchesCategory;
    });
  }, [projects, searchQuery, activeCategory]);

  if (loading) {
    return (
      <div className="app-layout" style={{justifyContent: 'center', alignItems: 'center'}}>
        <Sparkles size={48} color="#06b6d4" style={{animation: 'pulseGlow 2s infinite', borderRadius: '50%'}} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="app-layout" style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{ textAlign: 'center', padding: '4rem 3rem', background: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '24px', backdropFilter: 'blur(20px)' }}>
          <AlertCircle size={64} color="#ef4444" style={{ margin: '0 auto 1.5rem' }} />
          <h2 style={{ color: '#ef4444', marginBottom: '1rem', fontSize: '2rem' }}>Connection Failed</h2>
          <p style={{ color: '#94a3b8', fontSize: '1.1rem', maxWidth: '400px' }}>{error}</p>
          <button onClick={fetchProjects} className="launch-btn" style={{ margin: '2rem auto 0', background: '#ef4444' }}>
            <Zap size={18} /> Retry Connection
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Terminal size={24} color="#fff" />
          </div>
          <div>
            <h1>Python UI <span>Ultimate Dashboard</span></h1>
          </div>
        </div>

        <nav className="nav-menu">
          {allCategories.map((cat, idx) => {
            const count = cat === 'All' ? projects.length : projects.filter(p => p.category === cat).length;
            // Extract the first word or emoji from category to use as a basic icon alternative
            const isAll = cat === 'All';
            return (
              <div 
                key={cat} 
                className={`nav-item ${activeCategory === cat ? 'active' : ''}`}
                onClick={() => setActiveCategory(cat)}
                style={{ animationDelay: `${idx * 0.1}s`, animation: 'slideInRight 0.5s ease-out backwards' }}
              >
                {isAll ? <LayoutGrid size={18} /> : <Folder size={18} />}
                <span>{isAll ? 'All Projects' : cat.replace(/^[^\w\s]+/, '').trim()}</span>
                <span className="badge">{count}</span>
              </div>
            );
          })}
        </nav>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Sticky Topbar */}
        <header className="topbar">
          <div className="search-container">
            <Search className="search-icon" size={20} />
            <input 
              type="text" 
              className="search-input" 
              placeholder="Search by name or description..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          
          <div className="sys-status">
            <div className="status-dot"></div>
            System Online
          </div>
        </header>

        {/* Scrollable Project Grid */}
        <div className="content-scroll">
          {filteredProjects.length === 0 ? (
            <div className="empty-state">
              <Search className="icon" size={64} />
              <h3>No modules found</h3>
              <p>We couldn't locate any projects matching your query.</p>
            </div>
          ) : (
            <div className="bento-grid">
              {filteredProjects.map((project, idx) => (
                <div 
                  className="bento-card" 
                  key={project.id} 
                  style={{ animationDelay: `${idx * 0.05}s` }}
                >
                  <div className="card-header">
                    <div className="card-icon">{project.emoji}</div>
                    <div className="card-info">
                      <div className="card-category">{project.category.replace(/^[^\w\s]+/, '').trim()}</div>
                      <h3>{project.name}</h3>
                    </div>
                  </div>
                  <p className="card-desc">{project.desc}</p>
                  
                  <button 
                    className="launch-btn" 
                    onClick={() => launchProject(project)}
                  >
                    <Play className="icon" size={18} fill="currentColor" /> Initialize App
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Toast Notifications */}
      <div className="toast-container">
        {toasts.map(toast => (
          <div key={toast.id} className={`toast ${toast.type}`}>
            {toast.type === 'success' ? (
              <CheckCircle2 className="icon" size={24} />
            ) : (
              <AlertCircle className="icon" size={24} />
            )}
            <span>{toast.message}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
