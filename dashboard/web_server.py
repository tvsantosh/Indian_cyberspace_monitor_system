"""
Web server for the dashboard.
"""

import json
import asyncio
from typing import Dict, Any
import aiohttp
from aiohttp import web

from models import CyberIncident
from manager.incident_manager import IncidentManager
from manager.scraper_factory import ScraperFactory
from config import Config


class CyberIncidentDashboard:
    """Web dashboard for cyber incident monitoring."""

    def __init__(self, monitor):
        self.monitor = monitor
        self.app = web.Application()
        self.setup_routes()

    def setup_routes(self):
        """Setup all routes."""
        # API endpoints
        self.app.router.add_get('/api/incidents', self.api_incidents)
        self.app.router.add_get('/api/incidents/recent', self.api_recent_incidents)
        self.app.router.add_get('/api/incidents/indian', self.api_indian_incidents)
        self.app.router.add_get('/api/incidents/category/{category}', self.api_category)
        self.app.router.add_get('/api/incidents/severity/{severity}', self.api_severity)
        self.app.router.add_get('/api/incidents/source/{source}', self.api_source)
        self.app.router.add_get('/api/search', self.api_search)
        self.app.router.add_get('/api/stats', self.api_stats)
        self.app.router.add_get('/api/status', self.api_status)
        self.app.router.add_get('/api/stream', self.api_stream)

        # Web pages
        self.app.router.add_get('/', self.dashboard)
        self.app.router.add_get('/incidents', self.incidents_page)
        self.app.router.add_get('/analytics', self.analytics_page)
        self.app.router.add_get('/sources', self.sources_page)

    # ==================== API ENDPOINTS ====================

    async def api_incidents(self, request):
        """Get all incidents."""
        limit = int(request.query.get('limit', '100'))
        incidents = list(self.monitor.incident_manager.incidents.values())
        incidents.sort(key=lambda x: x.timestamp, reverse=True)
        incidents = incidents[:limit]

        return web.json_response({
            "count": len(incidents),
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_recent_incidents(self, request):
        """Get recent incidents."""
        hours = int(request.query.get('hours', '24'))
        limit = int(request.query.get('limit', '50'))

        incidents = self.monitor.incident_manager.get_recent_incidents(hours, limit)

        return web.json_response({
            "count": len(incidents),
            "hours": hours,
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_indian_incidents(self, request):
        """Get Indian incidents."""
        incidents = self.monitor.incident_manager.get_indian_incidents()
        limit = int(request.query.get('limit', '50'))
        incidents = incidents[:limit]

        return web.json_response({
            "count": len(incidents),
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_category(self, request):
        """Get incidents by category."""
        category = request.match_info['category']
        incidents = self.monitor.incident_manager.get_incidents_by_category(category)

        return web.json_response({
            "count": len(incidents),
            "category": category,
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_severity(self, request):
        """Get incidents by severity."""
        severity = request.match_info['severity']
        incidents = self.monitor.incident_manager.get_incidents_by_severity(severity)

        return web.json_response({
            "count": len(incidents),
            "severity": severity,
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_source(self, request):
        """Get incidents by source."""
        source = request.match_info['source']
        incidents = self.monitor.incident_manager.get_incidents_by_source(source)

        return web.json_response({
            "count": len(incidents),
            "source": source,
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_search(self, request):
        """Search incidents."""
        query = request.query.get('q', '')
        if not query:
            return web.json_response({"error": "Query parameter 'q' is required"}, status=400)

        incidents = self.monitor.incident_manager.search_incidents(query)

        return web.json_response({
            "count": len(incidents),
            "query": query,
            "incidents": [incident.to_dict() for incident in incidents]
        })

    async def api_stats(self, request):
        """Get statistics."""
        return web.json_response(self.monitor.incident_manager.get_stats())

    async def api_status(self, request):
        """Get monitor status."""
        return web.json_response(self.monitor.get_status())

    async def api_stream(self, request):
        """SSE stream for real-time updates."""
        response = web.StreamResponse()
        response.headers['Content-Type'] = 'text/event-stream'
        response.headers['Cache-Control'] = 'no-cache'
        response.headers['Connection'] = 'keep-alive'

        await response.prepare(request)

        try:
            async for incident in self.monitor.stream_incidents():
                if incident is None:
                    continue

                await response.write(
                    f"data: {json.dumps(incident.to_dict())}\n\n".encode()
                )
        except (asyncio.CancelledError, ConnectionError):
            pass
        finally:
            await response.write_eof()

        return response


    # ==================== WEB PAGES ====================

    async def dashboard(self, request):
        """Main dashboard page."""
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Indian Cyberspace Cyber Incident Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.8.1/font/bootstrap-icons.css">
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            <style>
                body {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                }
                .dashboard-container {
                    background: rgba(255, 255, 255, 0.95);
                    border-radius: 20px;
                    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                    overflow: hidden;
                }
                .stat-card {
                    border-radius: 15px;
                    border: none;
                    transition: transform 0.3s;
                    color: white;
                }
                .stat-card:hover {
                    transform: translateY(-5px);
                }
                .stat-card.total { background: linear-gradient(135deg, #667eea, #764ba2); }
                .stat-card.critical { background: linear-gradient(135deg, #ff6b6b, #ee5a52); }
                .stat-card.high { background: linear-gradient(135deg, #ffa726, #ff9800); }
                .stat-card.medium { background: linear-gradient(135deg, #42a5f5, #2196f3); }
                .stat-card.low { background: linear-gradient(135deg, #66bb6a, #4caf50); }
                .incident-card {
                    border-radius: 12px;
                    border: none;
                    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
                    transition: all 0.3s;
                    margin-bottom: 15px;
                }
                .incident-card:hover {
                    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
                    transform: translateY(-2px);
                }
                .incident-card.critical { border-left: 6px solid #ff6b6b; }
                .incident-card.high { border-left: 6px solid #ffa726; }
                .incident-card.medium { border-left: 6px solid #42a5f5; }
                .incident-card.low { border-left: 6px solid #66bb6a; }
                .severity-badge {
                    padding: 5px 12px;
                    border-radius: 20px;
                    font-size: 0.85em;
                    font-weight: 600;
                    color: white;
                }
                .badge-critical { background: #ff6b6b; }
                .badge-high { background: #ffa726; }
                .badge-medium { background: #42a5f5; }
                .badge-low { background: #66bb6a; }
                .category-badge {
                    padding: 4px 10px;
                    border-radius: 15px;
                    font-size: 0.8em;
                    background: #e3f2fd;
                    color: #1565c0;
                }
                .chart-container {
                    background: white;
                    border-radius: 15px;
                    padding: 20px;
                    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
                }
            </style>
        </head>
        <body>
            <nav class="navbar navbar-expand-lg navbar-dark" style="background: linear-gradient(135deg, #1a237e 0%, #283593 100%);">
                <div class="container-fluid">
                    <a class="navbar-brand" href="#">
                        <i class="bi bi-shield-fill-exclamation me-2"></i>
                        <strong>Indian Cyber Incident Monitor</strong>
                    </a>
                    <div class="d-flex align-items-center">
                        <span class="realtime-indicator bg-success" style="width: 12px; height: 12px; border-radius: 50%; display: inline-block; margin-right: 5px; animation: pulse 2s infinite;"></span>
                        <span class="text-light me-3">Live</span>
                        <div class="text-light">
                            <i class="bi bi-clock me-1"></i>
                            <span id="current-time">--:--:--</span>
                        </div>
                    </div>
                </div>
            </nav>
            
            <div class="container-fluid py-4">
                <div class="row">
                    <div class="col-lg-12">
                        <div class="dashboard-container p-4">
                            <div class="row mb-4">
                                <div class="col">
                                    <h3 class="mb-0"><i class="bi bi-speedometer2 me-2"></i>Dashboard Overview</h3>
                                    <p class="text-muted">Real-time monitoring of cyber incidents from multiple news sources</p>
                                </div>
                                <div class="col-auto">
                                    <div class="input-group">
                                        <input type="text" class="form-control" placeholder="Search incidents..." id="search-input">
                                        <button class="btn btn-primary" onclick="searchIncidents()">
                                            <i class="bi bi-search"></i>
                                        </button>
                                    </div>
                                </div>
                            </div>
                            
                            <!-- Stats Cards -->
                            <div class="row mb-4">
                                <div class="col-md-2">
                                    <div class="stat-card total p-3">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">TOTAL</h6>
                                                <h2 id="total-count">0</h2>
                                            </div>
                                            <i class="bi bi-shield-check fs-1"></i>
                                        </div>
                                        <small>All incidents</small>
                                    </div>
                                </div>
                                <div class="col-md-2">
                                    <div class="stat-card critical p-3">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">CRITICAL</h6>
                                                <h2 id="critical-count">0</h2>
                                            </div>
                                            <i class="bi bi-exclamation-triangle-fill fs-1"></i>
                                        </div>
                                        <small>Urgent attention</small>
                                    </div>
                                </div>
                                <div class="col-md-2">
                                    <div class="stat-card high p-3">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">HIGH</h6>
                                                <h2 id="high-count">0</h2>
                                            </div>
                                            <i class="bi bi-exclamation-circle-fill fs-1"></i>
                                        </div>
                                        <small>Investigate</small>
                                    </div>
                                </div>
                                <div class="col-md-2">
                                    <div class="stat-card medium p-3">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">MEDIUM</h6>
                                                <h2 id="medium-count">0</h2>
                                            </div>
                                            <i class="bi bi-info-circle-fill fs-1"></i>
                                        </div>
                                        <small>Monitor</small>
                                    </div>
                                </div>
                                <div class="col-md-2">
                                    <div class="stat-card low p-3">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">LOW</h6>
                                                <h2 id="low-count">0</h2>
                                            </div>
                                            <i class="bi bi-check-circle-fill fs-1"></i>
                                        </div>
                                        <small>Informational</small>
                                    </div>
                                </div>
                                <div class="col-md-2">
                                    <div class="stat-card p-3" style="background: linear-gradient(135deg, #ab47bc, #8e24aa); color: white;">
                                        <div class="d-flex justify-content-between align-items-center">
                                            <div>
                                                <h6 class="mb-1">INDIAN</h6>
                                                <h2 id="indian-count">0</h2>
                                            </div>
                                            <i class="bi bi-geo-alt-fill fs-1"></i>
                                        </div>
                                        <small>India-related</small>
                                    </div>
                                </div>
                            </div>
                            
                            <!-- Charts Row -->
                            <div class="row mb-4">
                                <div class="col-md-6">
                                    <div class="chart-container">
                                        <h5>Incidents by Category</h5>
                                        <canvas id="categoryChart" height="250"></canvas>
                                    </div>
                                </div>
                                <div class="col-md-6">
                                    <div class="chart-container">
                                        <h5>Incidents by Source</h5>
                                        <canvas id="sourceChart" height="250"></canvas>
                                    </div>
                                </div>
                            </div>
                            
                            <!-- Recent Incidents -->
                            <div class="row">
                                <div class="col-12">
                                    <div class="chart-container">
                                        <div class="d-flex justify-content-between align-items-center mb-3">
                                            <h5 class="mb-0">Recent Incidents</h5>
                                            <small class="text-muted">Real-time updates</small>
                                        </div>
                                        <div id="recent-incidents" style="max-height: 400px; overflow-y: auto;">
                                            <div class="text-center py-5">
                                                <div class="spinner-border text-primary" role="status">
                                                    <span class="visually-hidden">Loading...</span>
                                                </div>
                                                <p class="mt-2 text-muted">Loading incidents...</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <script>
                // Global variables
                let categoryChart, sourceChart;
                let eventSource;
                
                // Initialize dashboard
                document.addEventListener('DOMContentLoaded', function() {
                    updateTime();
                    setInterval(updateTime, 1000);
                    
                    // Initialize charts
                    initializeCharts();
                    
                    // Connect to SSE stream
                    connectToStream();
                    
                    // Load initial data
                    loadDashboardData();
                    
                    // Set up search input
                    document.getElementById('search-input').addEventListener('keypress', function(e) {
                        if (e.key === 'Enter') {
                            searchIncidents();
                        }
                    });
                });
                
                // Update current time
                function updateTime() {
                    const now = new Date();
                    document.getElementById('current-time').textContent = 
                        now.toLocaleTimeString('en-IN', { hour12: false });
                }
                
                // Connect to SSE stream
                function connectToStream() {
                    eventSource = new EventSource('/api/stream');
                    
                    eventSource.addEventListener('message', function(event) {
                        const incident = JSON.parse(event.data);
                        addRecentIncident(incident);
                        updateStats();
                    });
                    
                    eventSource.onerror = function() {
                        console.log('SSE connection error, reconnecting...');
                        setTimeout(connectToStream, 5000);
                    };
                }
                
                // Initialize charts
                function initializeCharts() {
                    // Category chart
                    const categoryCtx = document.getElementById('categoryChart').getContext('2d');
                    categoryChart = new Chart(categoryCtx, {
                        type: 'doughnut',
                        data: {
                            labels: [],
                            datasets: [{
                                data: [],
                                backgroundColor: [
                                    '#ff6b6b', '#ffa726', '#42a5f5', '#66bb6a',
                                    '#ab47bc', '#26c6da', '#78909c', '#8d6e63'
                                ]
                            }]
                        },
                        options: {
                            responsive: true,
                            plugins: {
                                legend: {
                                    position: 'right',
                                }
                            }
                        }
                    });
                    
                    // Source chart
                    const sourceCtx = document.getElementById('sourceChart').getContext('2d');
                    sourceChart = new Chart(sourceCtx, {
                        type: 'pie',
                        data: {
                            labels: [],
                            datasets: [{
                                data: [],
                                backgroundColor: [
                                    '#1a237e', '#283593', '#3949ab', '#5c6bc0',
                                    '#7986cb', '#9fa8da', '#c5cae9'
                                ]
                            }]
                        },
                        options: {
                            responsive: true
                        }
                    });
                }
                
                // Load dashboard data
                async function loadDashboardData() {
                    try {
                        const statsResponse = await fetch('/api/stats');
                        const stats = await statsResponse.json();
                        updateStatsDisplay(stats);
                        
                        const incidentsResponse = await fetch('/api/incidents/recent?hours=24&limit=10');
                        const incidentsData = await incidentsResponse.json();
                        displayRecentIncidents(incidentsData.incidents);
                    } catch (error) {
                        console.error('Error loading dashboard data:', error);
                    }
                }
                
                // Update stats display
                function updateStatsDisplay(stats) {
                    document.getElementById('total-count').textContent = stats.total_incidents;
                    document.getElementById('critical-count').textContent = stats.severities.critical || 0;
                    document.getElementById('high-count').textContent = stats.severities.high || 0;
                    document.getElementById('medium-count').textContent = stats.severities.medium || 0;
                    document.getElementById('low-count').textContent = stats.severities.low || 0;
                    document.getElementById('indian-count').textContent = stats.geographic_distribution.india || 0;
                    
                    // Update charts
                    updateCategoryChart(stats.categories);
                    updateSourceChart(stats.sources);
                }
                
                // Update category chart
                function updateCategoryChart(categories) {
                    const labels = Object.keys(categories);
                    const data = Object.values(categories);
                    
                    categoryChart.data.labels = labels;
                    categoryChart.data.datasets[0].data = data;
                    categoryChart.update();
                }
                
                // Update source chart
                function updateSourceChart(sources) {
                    const labels = Object.keys(sources);
                    const data = Object.values(sources);
                    
                    sourceChart.data.labels = labels;
                    sourceChart.data.datasets[0].data = data;
                    sourceChart.update();
                }
                
                // Display recent incidents
                function displayRecentIncidents(incidents) {
                    const container = document.getElementById('recent-incidents');
                    if (incidents.length === 0) {
                        container.innerHTML = `
                            <div class="text-center py-5">
                                <i class="bi bi-shield-check fs-1 text-muted"></i>
                                <p class="mt-2 text-muted">No incidents in the last 24 hours</p>
                            </div>
                        `;
                        return;
                    }
                    
                    let html = '';
                    incidents.forEach(incident => {
                        html += createIncidentCard(incident);
                    });
                    
                    container.innerHTML = html;
                }
                
                // Create incident card HTML
                function createIncidentCard(incident) {
                    const time = new Date(incident.timestamp).toLocaleTimeString('en-IN', {
                        hour: '2-digit',
                        minute: '2-digit'
                    });
                    
                    return `
                        <div class="incident-card ${incident.severity} p-3">
                            <div class="d-flex justify-content-between align-items-start">
                                <div>
                                    <h6 class="mb-1">${incident.title}</h6>
                                    <p class="text-muted small mb-2">${incident.description.substring(0, 150)}...</p>
                                    <div class="d-flex flex-wrap gap-2 align-items-center">
                                        <span class="severity-badge badge-${incident.severity}">
                                            ${incident.severity.toUpperCase()}
                                        </span>
                                        <span class="category-badge">${incident.category.replace('_', ' ')}</span>
                                        <small class="text-muted">
                                            <i class="bi bi-clock me-1"></i>${time}
                                        </small>
                                        <small class="text-muted">
                                            <i class="bi bi-newspaper me-1"></i>${incident.source}
                                        </small>
                                        ${incident.country === 'IN' ? '<span class="badge bg-danger">INDIA</span>' : ''}
                                    </div>
                                </div>
                                <a href="${incident.source_url}" target="_blank" class="btn btn-sm btn-outline-primary">
                                    <i class="bi bi-box-arrow-up-right"></i>
                                </a>
                            </div>
                            ${incident.affected_entities && incident.affected_entities.length > 0 ? `
                            <div class="mt-2">
                                <small class="text-muted">Affected:</small>
                                <small class="ms-2">${incident.affected_entities.join(', ')}</small>
                            </div>
                            ` : ''}
                        </div>
                    `;
                }
                
                // Add recent incident
                function addRecentIncident(incident) {
                    const container = document.getElementById('recent-incidents');
                    const firstChild = container.firstChild;
                    
                    if (firstChild && firstChild.classList.contains('text-center')) {
                        container.innerHTML = createIncidentCard(incident);
                    } else {
                        container.insertAdjacentHTML('afterbegin', createIncidentCard(incident));
                        
                        // Limit to 10 incidents
                        const incidents = container.children;
                        if (incidents.length > 10) {
                            incidents[incidents.length - 1].remove();
                        }
                    }
                    
                    // Update stats
                    updateStats();
                }
                
                // Update stats
                async function updateStats() {
                    try {
                        const response = await fetch('/api/stats');
                        const stats = await response.json();
                        updateStatsDisplay(stats);
                    } catch (error) {
                        console.error('Error updating stats:', error);
                    }
                }
                
                // Search incidents
                async function searchIncidents() {
                    const query = document.getElementById('search-input').value.trim();
                    if (!query) return;
                    
                    try {
                        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
                        const data = await response.json();
                        
                        if (data.incidents.length > 0) {
                            const container = document.getElementById('recent-incidents');
                            let html = `<h6 class="mb-3">Search Results for "${query}" (${data.count} found):</h6>`;
                            data.incidents.slice(0, 10).forEach(incident => {
                                html += createIncidentCard(incident);
                            });
                            container.innerHTML = html;
                        }
                    } catch (error) {
                        console.error('Error searching incidents:', error);
                    }
                }
            </script>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')

    async def incidents_page(self, request):
        """Incidents list page."""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>All Incidents - Indian Cyber Incident Monitor</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body { padding: 20px; background: #f5f5f5; }
                .incident-card { margin-bottom: 15px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1 class="mb-4">All Cyber Incidents</h1>
                <div id="incidents-container"></div>
            </div>
            <script>
                async function loadIncidents() {
                    const response = await fetch('/api/incidents');
                    const data = await response.json();
                    
                    const container = document.getElementById('incidents-container');
                    let html = '';
                    
                    data.incidents.forEach(incident => {
                        const time = new Date(incident.timestamp).toLocaleString();
                        html += `
                            <div class="card incident-card">
                                <div class="card-body">
                                    <h5 class="card-title">${incident.title}</h5>
                                    <p class="card-text">${incident.description}</p>
                                    <div class="d-flex flex-wrap gap-2">
                                        <span class="badge bg-${incident.severity === 'critical' ? 'danger' : incident.severity === 'high' ? 'warning' : 'info'}">
                                            ${incident.severity.toUpperCase()}
                                        </span>
                                        <span class="badge bg-secondary">${incident.category}</span>
                                        <span class="badge bg-light text-dark">${incident.source}</span>
                                        <small class="text-muted">${time}</small>
                                    </div>
                                    <a href="${incident.source_url}" target="_blank" class="btn btn-sm btn-outline-primary mt-2">
                                        View Source
                                    </a>
                                </div>
                            </div>
                        `;
                    });
                    
                    container.innerHTML = html;
                }
                
                loadIncidents();
            </script>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')

    async def analytics_page(self, request):
        """Analytics page."""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Analytics - Indian Cyber Incident Monitor</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>Analytics Dashboard</h1>
                <p>Detailed statistics and analytics will be displayed here.</p>
            </div>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')

    async def sources_page(self, request):
        """Sources monitoring page."""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Sources - Indian Cyber Incident Monitor</title>
            <link href="https://cdn.jsdelivr/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h1>News Sources</h1>
                <p>Status of all monitored news sources will be displayed here.</p>
            </div>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')