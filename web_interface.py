from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import json
import time
import threading
from datetime import datetime
import logging

from portfolio_manager import PortfolioManager

app = Flask(__name__)
CORS(app)

# Initialize portfolio manager
manager = None
try:
    manager = PortfolioManager()
    print("✅ Portfolio manager initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize portfolio manager: {e}")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/installation-guide')
def installation_guide():
    """SentientResearchAgent installation guide page"""
    return render_template('installation_guide.html')

@app.route('/api/status')
def get_status():
    """Get portfolio status"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        status = manager.get_portfolio_status()
        return jsonify(status)
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/rebalance', methods=['POST'])
def rebalance():
    """Trigger manual rebalancing"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        success = manager.rebalance_portfolio()
        return jsonify({"success": success})
    except Exception as e:
        logger.error(f"Error during rebalancing: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/trade', methods=['POST'])
def execute_trade():
    """Execute a manual trade"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        data = request.get_json()
        symbol = data.get('symbol')
        side = data.get('side')  # 'buy' or 'sell'
        amount = float(data.get('amount', 0))
        reason = data.get('reason', 'Manual trade')
        
        if not symbol or not side or amount <= 0:
            return jsonify({"error": "Invalid trade parameters"}), 400
        
        # Create order based on symbol and side
        if side == "buy":
            order = {
                "type": "buy_usdc_small",
                "symbol": symbol,
                "amount_usd": amount,
                "reason": reason
            }
        else:
            order = {
                "type": "sell",
                "symbol": symbol,
                "amount_usd": amount,
                "reason": reason
            }
        
        # Execute the trade using portfolio manager's execution method
        if side == "buy":
            success = manager._execute_buy_usdc_small_order(order)
        else:
            success = manager._execute_sell_order(order)
        
        return jsonify({"success": success})
        
    except Exception as e:
        logger.error(f"Error executing trade: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/competition/status')
def get_competition_status():
    """Get competition status"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        status = manager.recall_client.get_competition_status()
        return jsonify(status)
    except Exception as e:
        logger.error(f"Error getting competition status: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/competition/leaderboard')
def get_leaderboard():
    """Get competition leaderboard"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        leaderboard = manager.recall_client.get_leaderboard()
        return jsonify(leaderboard)
    except Exception as e:
        logger.error(f"Error getting leaderboard: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/trades')
def get_trades():
    """Get trade history"""
    if not manager:
        return jsonify({"error": "Portfolio manager not initialized"}), 500
    
    try:
        trades = manager.recall_client.get_trade_history()
        return jsonify(trades)
    except Exception as e:
        logger.error(f"Error getting trades: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/config', methods=['GET', 'PUT'])
def config():
    """Get or update configuration"""
    if request.method == 'GET':
        try:
            with open('portfolio_config.json', 'r') as f:
                config = json.load(f)
            return jsonify(config)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    elif request.method == 'PUT':
        try:
            data = request.get_json()
            with open('portfolio_config.json', 'w') as f:
                json.dump(data, f, indent=2)
            
            # Reload configuration
            manager.target_allocations = manager.load_target_allocations()
            return jsonify({"success": True})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    if not manager:
        return jsonify({"status": "error", "message": "Portfolio manager not initialized"}), 500
    
    try:
        is_healthy = manager.recall_client.health_check()
        return jsonify({
            "status": "healthy" if is_healthy else "unhealthy",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Recall Trading Agent Web Interface...")
    print("📊 Dashboard available at: http://localhost:5000")
    print("🔧 API endpoints available at: http://localhost:5000/api/")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
