import { api } from './api.js';

export function normalizeProjectUrl(value) {
  const input = String(value || '').trim();
  if (!input) throw new Error('Project URL is required');
  const candidate = /^[a-z][a-z\d+.-]*:\/\//i.test(input) ? input : `https://${input}`;
  let url;
  try { url = new URL(candidate); } catch { throw new Error('Enter a valid project URL'); }
  if (!['http:', 'https:'].includes(url.protocol) || !url.hostname) {
    throw new Error('Enter a valid HTTP or HTTPS URL');
  }
  return url.href;
}

export async function getProjects(params = {}) {
  const query = new URLSearchParams(params).toString();
  const endpoint = query ? `/projects?${query}` : '/projects';
  return api.get(endpoint);
}

export async function getMyProjects() {
  return api.get('/projects/my');
}

export async function getProject(id) {
  return api.get(`/projects/${id}`);
}

export async function createProject(data) {
  return api.post('/projects', data);
}

export async function updateProject(id, data) {
  return api.patch(`/projects/${id}`, data);
}

export async function deleteProject(id) {
  return api.delete(`/projects/${id}`);
}
