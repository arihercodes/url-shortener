import React, { useState, useEffect } from 'react';
import api from '../api';
import LinkForm from './LinkForm';
import AnalyticsCharts from './AnalyticsCharts';
import QRCodeModal from './QRCodeModal';

function Dashboard() {
  const [links, setLinks] = useState([]);
  const [selectedLink, setSelectedLink] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [totalClicks, setTotalClicks] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLinks();
  }, []);

  const fetchLinks = async () => {
    try {
      const res = await api.get('/links');
      setLinks(res.data);
      // Calculate total clicks
      const total = res.data.reduce((sum, link) => sum + (link.clicks_count || 0), 0);
      setTotalClicks(total);
      setLoading(false);
    } catch (err) {
      console.error(err);
      setLoading(false);
    }
  };

  const viewAnalytics = async (linkId) => {
    try {
      const res = await api.get(`/analytics/${linkId}`);
      setAnalytics(res.data);
      setSelectedLink(linkId);
    } catch (err) {
      console.error(err);
    }
  };

  const closeAnalytics = () => {
    setAnalytics(null);
    setSelectedLink(null);
  };

  // Stat cards data
  const stats = [
    { title: 'Total Links', value: links.length },
    { title: 'Total Clicks', value: totalClicks },
    { title: 'Average Clicks per Link', value: links.length ? Math.round(totalClicks / links.length) : 0 },
  ];

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>URL Shortener</h1>
        <p>Create, manage, and track your short links with powerful analytics.</p>
      </div>

      {/* Stats Cards */}
      <div className="stats-grid">
        {stats.map((stat, idx) => (
          <div key={idx} className="stat-card">
            <div className="stat-title">{stat.title}</div>
            <div className="stat-value">{stat.value}</div>
          </div>
        ))}
      </div>

      {/* Create Link Form Card */}
      <div className="card">
        <div className="card-header">
          <h2>Create New Short Link</h2>
        </div>
        <div className="card-body">
          <LinkForm onLinkCreated={fetchLinks} />
        </div>
      </div>

      {/* Recent Links Card */}
      <div className="card">
        <div className="card-header">
          <h2>Recent Links</h2>
        </div>
        <div className="card-body">
          {loading ? (
            <div className="empty-state">Loading your links...</div>
          ) : links.length === 0 ? (
            <div className="empty-state">
              No links yet. Create your first short link above.
            </div>
          ) : (
            <ul className="links-list">
              {links.map((link) => (
                <li key={link.id} className="link-item">
                  <div className="link-info">
                    <a
                      href={link.short_url}
                      target="_blank"
                      rel="noreferrer"
                      className="link-short"
                    >
                      {link.short_url}
                    </a>
                    <div className="link-original">{link.original_url}</div>
                    <div className="link-stats">
                      {link.clicks_count} clicks · created{' '}
                      {new Date(link.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  <div className="link-actions">
                    <button onClick={() => viewAnalytics(link.id)}>
                      Analytics
                    </button>
                    <QRCodeModal shortCode={link.short_code} />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* Analytics Modal */}
      {analytics && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 1000,
          }}
          onClick={closeAnalytics}
        >
          <div
            style={{
              background: 'white',
              borderRadius: '12px',
              maxWidth: '90vw',
              maxHeight: '90vh',
              overflow: 'auto',
              padding: '1.5rem',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
              <h2>Analytics for Link</h2>
              <button
                onClick={closeAnalytics}
                style={{
                  background: 'none',
                  border: 'none',
                  fontSize: '1.5rem',
                  cursor: 'pointer',
                }}
              >
                ×
              </button>
            </div>
            <AnalyticsCharts data={analytics} />
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;