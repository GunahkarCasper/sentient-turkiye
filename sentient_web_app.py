from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import json
import os
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """SentientResearchAgent ana sayfa"""
    return render_template('sentient/index.html')

@app.route('/installation-guide')
def installation_guide():
    """SentientResearchAgent kurulum kılavuzu"""
    return render_template('sentient/installation_guide.html')

@app.route('/features')
def features():
    """SentientResearchAgent özellikler sayfası"""
    return render_template('sentient/features.html')

@app.route('/documentation')
def documentation():
    """SentientResearchAgent dokümantasyon sayfası"""
    return render_template('sentient/documentation.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Sentient Research Agent Web Interface",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Sentient Research Agent Web Interface...")
    print("📊 Website available at: http://localhost:3000")
    print("🔧 API endpoints available at: http://localhost:3000/api/")
    
    app.run(debug=True, host='0.0.0.0', port=3000)
