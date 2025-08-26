#!/usr/bin/env python3
import os
import json
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import subprocess

# Add the current directory to Python path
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
            <html>
            <head>
                <title>FPL AI Squad Selector</title>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        max-width: 1200px;
                        margin: 0 auto;
                        padding: 20px;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: 100vh;
                        color: #333;
                    }}
                    .container {{
                        background: white;
                        border-radius: 12px;
                        padding: 30px;
                        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                    }}
                    h1 {{
                        text-align: center;
                        color: #37003c;
                        margin-bottom: 30px;
                        font-size: 2.5em;
                    }}
                    .predict-button {{
                        display: block;
                        width: 200px;
                        margin: 20px auto;
                        padding: 15px 30px;
                        background: #37003c;
                        color: white;
                        border: none;
                        border-radius: 8px;
                        font-size: 18px;
                        cursor: pointer;
                        transition: background 0.3s;
                    }}
                    .predict-button:hover {{
                        background: #2d0030;
                    }}
                    .predict-button:disabled {{
                        background: #ccc;
                        cursor: not-allowed;
                    }}
                    .results {{
                        margin-top: 30px;
                        padding: 20px;
                        background: #f8f9fa;
                        border-radius: 8px;
                        white-space: pre-wrap;
                        font-family: monospace;
                        display: none;
                    }}
                    .loading {{
                        text-align: center;
                        color: #666;
                        font-style: italic;
                    }}
                    .error {{
                        color: #dc3545;
                        background: #f8d7da;
                        border: 1px solid #f5c6cb;
                        padding: 10px;
                        border-radius: 4px;
                        margin-top: 10px;
                    }}
                    .info {{
                        background: #d1ecf1;
                        border: 1px solid #bee5eb;
                        color: #0c5460;
                        padding: 15px;
                        border-radius: 8px;
                        margin-bottom: 20px;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>��� FPL AI Squad Selector</h1>
                    
                    <div class="info">
                        <strong>About:</strong> This AI-powered tool analyzes Fantasy Premier League data to suggest the optimal 15-player squad based on form, predicted points, fixture difficulty, and value.
                    </div>
                    
                    <button class="predict-button" onclick="generatePrediction()">
                        Generate Squad Prediction
                    </button>
                    
                    <div id="results" class="results"></div>
                </div>
                
                <script>
                    async function generatePrediction() {{
                        const button = document.querySelector('.predict-button');
                        const results = document.getElementById('results');
                        
                        button.disabled = true;
                        button.textContent = 'Generating...';
                        results.style.display = 'block';
                        results.innerHTML = '<div class="loading">🔄 Fetching live FPL data and generating predictions...</div>';
                        
                        try {{
                            const response = await fetch('/predict');
                            const data = await response.text();
                            
                            if (response.ok) {{
                                results.innerHTML = data;
                            }} else {{
                                results.innerHTML = '<div class="error">Error: ' + data + '</div>';
                            }}
                        }} catch (error) {{
                            results.innerHTML = '<div class="error">Failed to generate prediction: ' + error.message + '</div>';
                        }} finally {{
                            button.disabled = false;
                            button.textContent = 'Generate Squad Prediction';
                        }}
                    }}
                </script>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
            
        elif parsed.path == '/predict':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            
            try:
                # Try to run the safe prediction script
                result = subprocess.run([sys.executable, 'predict_safe.py'],
                                      capture_output=True,
                                      text=True,
                                      timeout=30)
                
                if result.returncode == 0:
                    self.wfile.write(result.stdout.encode())
                else:
                    error_msg = f"Prediction failed:\\nError: {{result.stderr}}\\nReturn code: {{result.returncode}}"
                    self.wfile.write(error_msg.encode())
                    
            except subprocess.TimeoutExpired:
                self.wfile.write(b"Prediction timed out. Please try again.")
            except Exception as e:
                error_msg = f"Failed to run prediction: {{str(e)}}"
                self.wfile.write(error_msg.encode())
        else:
            super().do_GET()

def run_server(port=3000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, FPLHandler)
    print(f"FPL AI Server running on http://localhost:{{port}}")
    print("Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\\nServer stopped.")
        httpd.server_close()

if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    run_server(port)
