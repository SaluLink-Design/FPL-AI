#!/usr/bin/env python3
"""
FPL AI Suggestion Generator - Web UI
Comprehensive web interface for Fantasy Premier League predictions
"""

import sys
import os
import subprocess
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

class FPLHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        
        if parsed.path == '/' or parsed.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>FPL AI Squad Selector</title>
                <style>
                    * {{
                        box-sizing: border-box;
                    }}
                    
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        margin: 0;
                        padding: 20px;
                        background: linear-gradient(135deg, #37003c 0%, #00ff87 100%);
                        min-height: 100vh;
                        color: #333;
                    }}
                    
                    .container {{
                        max-width: 1200px;
                        margin: 0 auto;
                        background: white;
                        border-radius: 16px;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.15);
                        overflow: hidden;
                    }}
                    
                    .header {{
                        background: linear-gradient(135deg, #37003c 0%, #2d0030 100%);
                        color: white;
                        padding: 40px 30px;
                        text-align: center;
                    }}
                    
                    .header h1 {{
                        margin: 0;
                        font-size: 3em;
                        font-weight: 700;
                        margin-bottom: 10px;
                    }}
                    
                    .header .subtitle {{
                        font-size: 1.2em;
                        opacity: 0.9;
                        margin: 0;
                    }}
                    
                    .content {{
                        padding: 40px 30px;
                    }}
                    
                    .info-section {{
                        background: linear-gradient(135deg, #e8f5e8 0%, #f0f9ff 100%);
                        border-radius: 12px;
                        padding: 25px;
                        margin-bottom: 30px;
                        border-left: 5px solid #37003c;
                    }}
                    
                    .info-section h3 {{
                        margin: 0 0 15px 0;
                        color: #37003c;
                        font-size: 1.3em;
                    }}
                    
                    .features {{
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                        gap: 20px;
                        margin-bottom: 30px;
                    }}
                    
                    .feature-card {{
                        background: #f8f9fa;
                        padding: 20px;
                        border-radius: 10px;
                        border: 2px solid transparent;
                        transition: all 0.3s ease;
                    }}
                    
                    .feature-card:hover {{
                        border-color: #37003c;
                        transform: translateY(-2px);
                    }}
                    
                    .feature-card .icon {{
                        font-size: 2em;
                        margin-bottom: 10px;
                    }}
                    
                    .feature-card h4 {{
                        margin: 0 0 10px 0;
                        color: #37003c;
                    }}
                    
                    .predict-section {{
                        text-align: center;
                        margin: 40px 0;
                    }}
                    
                    .predict-button {{
                        background: linear-gradient(135deg, #37003c 0%, #2d0030 100%);
                        color: white;
                        border: none;
                        padding: 20px 40px;
                        font-size: 1.3em;
                        font-weight: 600;
                        border-radius: 50px;
                        cursor: pointer;
                        transition: all 0.3s ease;
                        box-shadow: 0 8px 25px rgba(55, 0, 60, 0.3);
                        min-width: 280px;
                    }}
                    
                    .predict-button:hover {{
                        transform: translateY(-3px);
                        box-shadow: 0 12px 35px rgba(55, 0, 60, 0.4);
                    }}
                    
                    .predict-button:disabled {{
                        background: #ccc;
                        cursor: not-allowed;
                        transform: none;
                        box-shadow: none;
                    }}
                    
                    .results {{
                        margin-top: 30px;
                        padding: 30px;
                        background: #f8f9fa;
                        border-radius: 12px;
                        border: 2px solid #e9ecef;
                        display: none;
                        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
                        font-size: 0.95em;
                        line-height: 1.6;
                        white-space: pre-wrap;
                        overflow-x: auto;
                    }}
                    
                    .results.success {{
                        border-color: #28a745;
                        background: linear-gradient(135deg, #f8fff8 0%, #f0f9ff 100%);
                    }}
                    
                    .loading {{
                        text-align: center;
                        color: #37003c;
                        font-style: italic;
                        font-size: 1.1em;
                    }}
                    
                    .loading .spinner {{
                        display: inline-block;
                        width: 20px;
                        height: 20px;
                        border: 3px solid #37003c;
                        border-radius: 50%;
                        border-top-color: transparent;
                        animation: spin 1s ease-in-out infinite;
                        margin-right: 10px;
                    }}
                    
                    @keyframes spin {{
                        to {{ transform: rotate(360deg); }}
                    }}
                    
                    .error {{
                        color: #dc3545;
                        background: linear-gradient(135deg, #fff5f5 0%, #fef2f2 100%);
                        border: 2px solid #f5c6cb;
                        padding: 20px;
                        border-radius: 8px;
                        margin-top: 20px;
                    }}
                    
                    .weights-section {{
                        background: #fff;
                        padding: 25px;
                        border-radius: 10px;
                        border: 1px solid #e9ecef;
                        margin-bottom: 20px;
                    }}
                    
                    .weights-title {{
                        color: #37003c;
                        margin: 0 0 15px 0;
                        font-size: 1.2em;
                        font-weight: 600;
                    }}
                    
                    .weights-grid {{
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                        gap: 15px;
                    }}
                    
                    .weight-item {{
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        padding: 10px;
                        background: #f8f9fa;
                        border-radius: 6px;
                    }}
                    
                    .weight-label {{
                        font-weight: 500;
                    }}
                    
                    .weight-value {{
                        color: #37003c;
                        font-weight: 600;
                    }}
                    
                    @media (max-width: 768px) {{
                        body {{
                            padding: 10px;
                        }}
                        
                        .header {{
                            padding: 30px 20px;
                        }}
                        
                        .header h1 {{
                            font-size: 2.2em;
                        }}
                        
                        .content {{
                            padding: 30px 20px;
                        }}
                        
                        .features {{
                            grid-template-columns: 1fr;
                        }}
                        
                        .predict-button {{
                            padding: 18px 30px;
                            font-size: 1.1em;
                        }}
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🏆 FPL AI Squad Selector</h1>
                        <p class="subtitle">Powered by Advanced Analytics & Machine Learning</p>
                    </div>
                    
                    <div class="content">
                        <div class="info-section">
                            <h3>🎯 About This Tool</h3>
                            <p>Our AI analyzes live Fantasy Premier League data to suggest the optimal 15-player squad for <strong>each specific gameweek</strong>. Using the official FPL API (<code>bootstrap-static</code>), the system automatically detects the current/next gameweek and considers player form, predicted points, fixture difficulty, and value to build the best possible team within FPL constraints.</p>
                        </div>
                        
                        <div class="features">
                            <div class="feature-card">
                                <div class="icon">📊</div>
                                <h4>Live Data Analysis</h4>
                                <p>Fetches real-time player stats, form, and fixture data from the official FPL API</p>
                            </div>
                            <div class="feature-card">
                                <div class="icon">🤖</div>
                                <h4>AI-Powered Scoring</h4>
                                <p>Uses weighted machine learning model to rank players based on multiple factors</p>
                            </div>
                            <div class="feature-card">
                                <div class="icon">⚖️</div>
                                <h4>FPL Rule Compliance</h4>
                                <p>Respects all FPL constraints: budget, team limits, and formation requirements</p>
                            </div>
                            <div class="feature-card">
                                <div class="icon">🔄</div>
                                <h4>Transfer Suggestions</h4>
                                <p>Recommends optimal players to bring in and transfer out each gameweek</p>
                            </div>
                        </div>
                        
                        <div class="weights-section">
                            <h3 class="weights-title">📈 Scoring Model Weights</h3>
                            <div class="weights-grid">
                                <div class="weight-item">
                                    <span class="weight-label">Predicted Points</span>
                                    <span class="weight-value">45%</span>
                                </div>
                                <div class="weight-item">
                                    <span class="weight-label">Fixture Difficulty</span>
                                    <span class="weight-value">20%</span>
                                </div>
                                <div class="weight-item">
                                    <span class="weight-label">Value per Million</span>
                                    <span class="weight-value">15%</span>
                                </div>
                                <div class="weight-item">
                                    <span class="weight-label">Minutes Security</span>
                                    <span class="weight-value">15%</span>
                                </div>
                                <div class="weight-item">
                                    <span class="weight-label">Player Form</span>
                                    <span class="weight-value">5%</span>
                                </div>
                            </div>
                        </div>
                        
                        <div class="api-info" style="background: #e8f5e8; padding: 20px; border-radius: 10px; margin-bottom: 20px; font-family: monospace;">
                            <h4 style="margin: 0 0 10px 0; color: #37003c;">📡 Live API Data Sources</h4>
                            <div style="color: #666;">
                                <div>🔗 <strong>bootstrap-static:</strong> https://fantasy.premierleague.com/api/bootstrap-static/</div>
                                <div>⚽ <strong>fixtures:</strong> https://fantasy.premierleague.com/api/fixtures/</div>
                                <div style="margin-top: 10px; font-size: 0.9em;">💾 Data cached for 6 hours for optimal performance</div>
                            </div>
                        </div>

                        <div class="predict-section">
                            <button class="predict-button" onclick="generatePrediction()">
                                🚀 Generate Squad Prediction
                            </button>
                        </div>
                        
                        <div id="results" class="results"></div>
                    </div>
                </div>
                
                <script>
                    async function generatePrediction() {{
                        const button = document.querySelector('.predict-button');
                        const results = document.getElementById('results');
                        
                        // Update button state
                        button.disabled = true;
                        button.innerHTML = '🔄 Generating Predictions...';
                        
                        // Show loading state
                        results.style.display = 'block';
                        results.className = 'results';
                        results.innerHTML = '<div class="loading"><div class="spinner"></div>Fetching live FPL data and generating AI predictions...</div>';
                        
                        try {{
                            const response = await fetch('/predict');
                            const data = await response.text();
                            
                            if (response.ok) {{
                                results.className = 'results success';
                                results.innerHTML = data;
                            }} else {{
                                results.className = 'results';
                                results.innerHTML = '<div class="error">❌ Prediction failed: ' + data + '</div>';
                            }}
                        }} catch (error) {{
                            results.className = 'results';
                            results.innerHTML = '<div class="error">❌ Network error: ' + error.message + '<br><br>💡 Please check your internet connection and try again.</div>';
                        }} finally {{
                            // Reset button
                            button.disabled = false;
                            button.innerHTML = '🚀 Generate Squad Prediction';
                        }}
                    }}
                    
                    // Auto-focus on page load
                    window.addEventListener('load', function() {{
                        document.querySelector('.predict-button').focus();
                    }});
                </script>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
            
        elif parsed.path == '/api-status':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()

            try:
                import urllib.request
                import json
                from datetime import datetime

                # Fetch fresh data directly from FPL API
                req = urllib.request.Request("https://fantasy.premierleague.com/api/bootstrap-static/")
                req.add_header('User-Agent', 'FPL-Debug/1.0')

                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json.loads(response.read().decode('utf-8'))

                events = data.get("events", [])

                output = []
                output.append("=== LIVE FPL API STATUS ===")
                output.append(f"Fetched at: {datetime.now().isoformat()}")
                output.append(f"Total gameweeks: {len(events)}")
                output.append("")

                # Check first 6 gameweeks
                for event in events[:6]:
                    gw_id = event.get("id", "N/A")
                    name = event.get("name", "N/A")
                    finished = event.get("finished", False)
                    is_current = event.get("is_current", False)
                    is_next = event.get("is_next", False)
                    deadline = event.get("deadline_time", "N/A")

                    status = []
                    if finished: status.append("FINISHED")
                    if is_current: status.append("CURRENT")
                    if is_next: status.append("NEXT")
                    if not status: status.append("PENDING")

                    output.append(f"GW{gw_id}: {name}")
                    output.append(f"  API Status: {', '.join(status)}")
                    output.append(f"  Deadline: {deadline}")
                    output.append(f"  Finished: {finished}")
                    output.append("")

                # Count finished
                finished_count = sum(1 for e in events if e.get("finished", False))
                output.append(f"Finished gameweeks: {finished_count}/{len(events)}")

                # Show what our logic would pick
                current_gw = None
                next_gw = None

                for event in events:
                    if event.get("is_current", False):
                        current_gw = event
                    elif event.get("is_next", False):
                        next_gw = event

                output.append("")
                output.append("=== OUR DETECTION LOGIC ===")
                if current_gw:
                    output.append(f"Would target: GW{current_gw['id']} (Current)")
                elif next_gw:
                    output.append(f"Would target: GW{next_gw['id']} (Next)")
                else:
                    output.append("No current/next gameweek found")

                self.wfile.write("\\n".join(output).encode('utf-8'))

            except Exception as e:
                error_msg = f"API Status Error: {str(e)}"
                self.wfile.write(error_msg.encode('utf-8'))

        elif parsed.path == '/predict':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            
            try:
                # Import and use the new FPL core system
                from fpl_core import FPLPredictor
                
                predictor = FPLPredictor()
                predictions = predictor.generate_predictions()
                formatted_output = predictor.format_predictions(predictions)
                
                self.wfile.write(formatted_output.encode('utf-8'))
                
            except ImportError as e:
                error_msg = f"❌ System Error: Missing FPL core module\\n\\n💡 This usually means the prediction system isn't properly set up.\\nError: {{str(e)}}"
                self.wfile.write(error_msg.encode('utf-8'))
                
            except Exception as e:
                error_msg = f"❌ Prediction Error: {{str(e)}}\\n\\n💡 This might be due to network issues or FPL API being temporarily unavailable.\\nPlease try again in a few moments."
                self.wfile.write(error_msg.encode('utf-8'))
        else:
            super().do_GET()

def run_server(port=3000):
    """Run the FPL web server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, FPLHandler)
    
    print(f"🏆 FPL AI Server running on http://localhost:{{port}}")
    print("🔗 Open the link above to access the web interface")
    print("⚡ Press Ctrl+C to stop the server")
    print()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\\n🛑 Server stopped.")
        httpd.server_close()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    run_server(port)
