// TOEFL Simulation - Shared frontend utilities
(function() {
  'use strict';

  var TOKEN_KEY = 'toefl_token';

  window.Toefl = {
    getToken: function() {
      return localStorage.getItem(TOKEN_KEY) || '';
    },

    setToken: function(token) {
      localStorage.setItem(TOKEN_KEY, token);
    },

    clearToken: function() {
      localStorage.removeItem(TOKEN_KEY);
    },

    apiHeaders: function() {
      return {
        'X-Token': this.getToken(),
        'Content-Type': 'application/json'
      };
    },

    logout: function() {
      this.clearToken();
      window.location.href = '/';
    },

    isAuthenticated: function() {
      return !!this.getToken();
    },

    escapeHtml: function(text) {
      var d = document.createElement('div');
      d.textContent = text;
      return d.innerHTML;
    },

    formatDate: function(dateStr) {
      var d = new Date(dateStr);
      return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit' });
    },

    apiFetch: function(url, options) {
      options = options || {};
      options.headers = options.headers || {};
      options.headers['X-Token'] = this.getToken();
      if (!options.headers['Content-Type'] && options.method !== 'GET') {
        options.headers['Content-Type'] = 'application/json';
      }
      return fetch(url, options).then(function(r) {
        if (r.status === 401) {
          localStorage.removeItem(TOKEN_KEY);
          window.location.href = '/';
          throw new Error('Unauthorized');
        }
        return r;
      });
    },

    checkSession: function() {
      return fetch('/api/session/resume', { headers: { 'X-Token': this.getToken() } })
        .then(function(r) { return r.json(); });
    },

    saveSession: function(section, state) {
      return fetch('/api/session/save', {
        method: 'POST',
        headers: { 'X-Token': this.getToken(), 'Content-Type': 'application/json' },
        body: JSON.stringify({ section: section, state: state })
      }).then(function(r) { return r.json(); });
    },

    clearSession: function() {
      return fetch('/api/session/clear', {
        method: 'POST',
        headers: { 'X-Token': this.getToken(), 'Content-Type': 'application/json' }
      }).then(function(r) { return r.json(); });
    }
  };

  // Auto-check auth on every page
  var page = document.body.getAttribute('data-page');
  if (page && page !== 'login') {
    var token = window.Toefl.getToken();
    if (!token) {
      window.location.href = '/';
    }
  }
})();
