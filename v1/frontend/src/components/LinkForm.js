import React, { useState } from 'react';
import api from '../api';

function LinkForm({ onLinkCreated }) {
  const [originalUrl, setOriginalUrl] = useState('');
  const [customSlug, setCustomSlug] = useState('');
  const [expiresAt, setExpiresAt] = useState('');
  const [maxClicks, setMaxClicks] = useState('');
  const [password, setPassword] = useState('');
  const [abTestVariants, setAbTestVariants] = useState([]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      // Format expiresAt to ISO string if present
      let formattedExpiry = expiresAt;
      if (expiresAt) {
        const date = new Date(expiresAt);
        if (!isNaN(date.getTime())) {
          formattedExpiry = date.toISOString();
        }
      }

      const payload = {
        original_url: originalUrl,
        custom_slug: customSlug || undefined,
        expires_at: formattedExpiry || undefined,
        max_clicks: maxClicks ? parseInt(maxClicks) : undefined,
        password: password || undefined,
        ab_test_variants: abTestVariants,
      };

      await api.post('/links', payload);
      onLinkCreated(); // refresh parent list

      // Reset form
      setOriginalUrl('');
      setCustomSlug('');
      setExpiresAt('');
      setMaxClicks('');
      setPassword('');
      setAbTestVariants([]);
    } catch (err) {
      console.error(err);
      alert('Error creating link: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div>
        <input
          type="url"
          placeholder="Original URL"
          value={originalUrl}
          onChange={e => setOriginalUrl(e.target.value)}
          required
        />
      </div>
      <div>
        <input
          type="text"
          placeholder="Custom slug (optional)"
          value={customSlug}
          onChange={e => setCustomSlug(e.target.value)}
        />
      </div>
      <div>
        <input
          type="datetime-local"
          placeholder="Expires at"
          value={expiresAt}
          onChange={e => setExpiresAt(e.target.value)}
        />
      </div>
      <div>
        <input
          type="number"
          placeholder="Max clicks"
          value={maxClicks}
          onChange={e => setMaxClicks(e.target.value)}
        />
      </div>
      <div>
        <input
          type="password"
          placeholder="Password protection"
          value={password}
          onChange={e => setPassword(e.target.value)}
        />
      </div>
      {/* AB Test variants can be added here later */}
      <button type="submit">Create Short Link</button>
    </form>
  );
}

export default LinkForm;