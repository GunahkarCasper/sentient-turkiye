# Recall Trading Agent 🤖

AI-powered portfolio management and trading agent for the Recall Network competition.

## 🚀 Features

- **AI-Powered Trading**: OpenAI integration for intelligent trading decisions
- **Portfolio Rebalancing**: Automatic portfolio rebalancing with configurable thresholds
- **Web Dashboard**: Real-time portfolio monitoring and manual trading interface
- **Competition Integration**: Full Recall Network competition support
- **Multi-Chain Support**: Ethereum and Solana token trading
- **Real-time Monitoring**: Live portfolio status and trade history

## 📊 Dashboard Features

- **Portfolio Overview**: Real-time holdings, values, and allocations
- **Interactive Charts**: Doughnut charts showing portfolio distribution
- **Manual Trading**: Execute buy/sell orders for supported tokens
- **Competition Status**: View rankings and participant information
- **Trade History**: Track all executed trades with success/failure status
- **Auto-refresh**: Dashboard updates every 30 seconds

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- Recall Network API key
- OpenAI API key (optional, for AI features)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/GunahkarCasper/recallgunahkar.git
   cd recallgunahkar
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   # Copy example config files
   cp env_config.example.py env_config.py
   cp portfolio_config.example.json portfolio_config.json
   
   # Edit env_config.py with your API keys
   nano env_config.py
   ```

4. **Configure portfolio allocations**
   ```bash
   # Edit portfolio_config.json with your target allocations
   nano portfolio_config.json
   ```

## ⚙️ Configuration

### Environment Variables (env_config.py)

```python
# Recall Network API Configuration
RECALL_API_KEY = "your_recall_api_key_here"
RECALL_API_URL = "https://api.recall.network"

# OpenAI API Configuration (for AI-powered trading)
OPENAI_API_KEY = "your_openai_api_key_here"

# Trading Parameters
DRIFT_THRESHOLD = 0.02  # 2% drift threshold for rebalancing
MAX_TRADE_SIZE = 1000   # Maximum trade size in USD
MIN_TRADE_SIZE = 10     # Minimum trade size in USD
REBALANCE_TIME = "09:00"  # Daily rebalancing time
```

### Portfolio Configuration (portfolio_config.json)

```json
{
  "USDC": 0.25,
  "WETH": 0.4,
  "WBTC": 0.2,
  "SOL": 0.15
}
```

## 🚀 Usage

### Start Web Dashboard

```bash
python web_interface.py
```

Dashboard will be available at: http://localhost:5000

### Run Trading Agent

```bash
python portfolio_manager.py
```

## 🤖 Gunahkar Casper Bot

### Advanced Trading Bot with Indicators

The `gunahkar_casper_bot.py` provides advanced trading capabilities with:

- **EMA (Exponential Moving Average)** - 21 period
- **Momentum Indicators** - 10 period
- **Risk Management** - Daily limits, cooldowns, exposure limits
- **Signal Generation** - Based on technical indicators
- **Portfolio Rebalancing** - Automatic after trades

### Start the Advanced Bot:

```bash
python gunahkar_casper_bot.py
```

### Bot Features:

- **Smart Signal Generation**: Combines EMA and momentum indicators
- **Risk Management**: 
  - Max 12 daily trades
  - 90-second cooldown between trades
  - 25% max token exposure
  - Stop loss and take profit levels
- **Portfolio Optimization**: Automatic rebalancing
- **Cross-chain Trading**: Supports Ethereum, Arbitrum, Base, SVM
- **Real-time Monitoring**: Continuous market analysis

## 🚀 Gunahkar Casper Cursor Ready Bot

### Cursor Integration Ready Bot

The `gunahkar_casper_cursor_ready.py` provides a complete Cursor-ready implementation with:

- **Integrated JSON Config + Prompt**: All configuration embedded in the code
- **runTick + TradeExecutor**: Single function for Cursor integration
- **Advanced Indicators**: EMA21 + Momentum10 with rationale generation
- **Risk Management**: Complete risk controls and validation
- **Portfolio Rebalancing**: Automatic after trades

### Start the Cursor Ready Bot:

```bash
python gunahkar_casper_cursor_ready.py
```

### Cursor Integration Features:

- **Export Function**: `runTick()` function for Cursor integration
- **Embedded Config**: No external config files needed
- **Prompt Integration**: Trading strategy embedded in code
- **Rationale Generation**: Detailed explanations for each trade
- **Market Data Provider**: Integrated with portfolio manager
- **Trade Executor**: Direct execution through portfolio manager

## 📈 Gunahkar Casper EMA + Momentum Bot

### Advanced Technical Indicators Bot

The `gunahkar_casper_ema_momentum.py` provides professional trading capabilities with:

- **Technical Indicators Library**: Professional EMA and Momentum calculations
- **Advanced Signal Generation**: Trend + Momentum logic with detailed rationale
- **Data Quality Checks**: Minimum 30 data points for reliable indicators
- **Enhanced Logging**: Detailed signal analysis and execution tracking
- **Portfolio Rebalancing**: Automatic after trades

### Start the EMA + Momentum Bot:

```bash
python gunahkar_casper_ema_momentum.py
```

### Technical Features:

- **EMA Calculation**: Professional Exponential Moving Average with 21-period default
- **Momentum Calculation**: 10-period momentum indicator with percentage change
- **Signal Logic**: Price > EMA + Positive Momentum = BUY, Price < EMA + Negative Momentum = SELL
- **Data Validation**: Ensures sufficient price history (30+ data points)
- **Enhanced Monitoring**: Tracks price history length, EMA values count, momentum values count
- **Conservative Mode**: Skips SELL orders for safety

## 🏭 Gunahkar Casper Production Ready Bot

### Full Production Trading Bot

The `gunahkar_casper_production.py` provides complete production-ready trading capabilities with:

- **Position Management**: Full position tracking and management
- **Stop Loss & Take Profit**: Automatic exit conditions monitoring
- **Position Size Calculation**: Dynamic position sizing based on risk management
- **Portfolio Tracking**: Real-time position monitoring and updates
- **Advanced Risk Controls**: Complete risk management system

### Start the Production Ready Bot:

```bash
python gunahkar_casper_production.py
```

### Production Features:

- **Position Tracking**: `symbol -> {size, entry_price, entry_time, chain}`
- **Stop Loss Control**: Automatic exit at -5% loss (configurable)
- **Take Profit Control**: Automatic exit at +10% profit (configurable)
- **Position Size Calculation**: Based on available USDC and maxTokenExposure
- **Active Position Monitoring**: Real-time tracking of all open positions
- **Exit Condition Checking**: Continuous monitoring of SL/TP conditions
- **Portfolio Rebalancing**: Automatic after trades
- **Enhanced Logging**: Detailed position and trade tracking

## 🌐 Gunahkar Casper Cross-Chain Bot

### Cross-Chain Arbitrage Trading Bot

The `gunahkar_casper_cross_chain.py` provides advanced cross-chain trading capabilities with:

- **Cross-Chain Price Tracking**: Real-time price monitoring across all supported chains
- **Arbitrage Detection**: Automatic identification of price differences between chains
- **Cross-Chain Execution**: Trade execution on optimal chains for best prices
- **Multi-Chain Position Management**: Position tracking across different chains
- **Arbitrage Risk Management**: Specialized risk controls for arbitrage trades

### Start the Cross-Chain Bot:

```bash
python gunahkar_casper_cross_chain.py
```

### Cross-Chain Features:

- **Cross-Chain Price Monitoring**: `symbol -> {chain -> price}` tracking
- **Arbitrage Detection**: Minimum 3% profit threshold (configurable)
- **Optimal Chain Selection**: Buy on lower price chain, sell on higher price chain
- **Arbitrage Position Sizing**: Specialized $100 base allocation for arbitrage trades
- **Multi-Chain Portfolio Tracking**: Position tracking with chain information
- **Cross-Chain Signal Processing**: Chain-aware signal generation and execution
- **Arbitrage Risk Controls**: Conservative position sizing for arbitrage opportunities
- **Real-Time Price Comparison**: Continuous monitoring of price differences across chains

## 🤖 Gunahkar Casper Full Automation Bot

### Complete Trading Bot with Analytics & Optimization

The `gunahkar_casper_full_automation.py` provides the most advanced trading capabilities with:

- **Comprehensive Logging System**: Real-time event logging with automatic file saving
- **Performance Analytics**: Detailed PnL tracking and success rate monitoring
- **Strategy Optimization**: AI-powered suggestions for parameter tuning
- **Cross-Chain Arbitrage**: Advanced arbitrage detection and execution
- **Daily Performance Reports**: Automated daily performance summaries
- **Risk Management**: Complete risk controls with real-time monitoring

### Start the Full Automation Bot:

```bash
python gunahkar_casper_full_automation.py
```

### Full Automation Features:

- **Advanced Logging**: `logs_YYYY-MM-DD.txt` files with timestamped events
- **Performance Tracking**: Total PnL, success rate, arbitrage opportunities
- **Strategy Optimization**: Automatic suggestions based on performance metrics
- **Daily Reports**: 24-hour automated performance reports and optimization tips
- **Cross-Chain Analytics**: Arbitrage opportunity detection and success rate tracking
- **Real-Time Monitoring**: Live position tracking and PnL calculation
- **Risk Analytics**: Exposure monitoring and trade frequency analysis
- **Automated Optimization**: Suggestions for EMA/Momentum periods, cooldowns, and thresholds
- **Threading Support**: Background daily report generation
- **Comprehensive Error Handling**: Robust error logging and recovery

## 📱 Gunahkar Casper Telegram Bot

### Mobile Trading Bot Interface

The `telegram_bot.py` provides a complete mobile interface for monitoring and controlling your trading bot through Telegram:

- **Real-time Portfolio Monitoring**: Check portfolio status, balances, and performance
- **Trade History**: View recent trades and execution status
- **Competition Tracking**: Monitor competition status and leaderboard
- **Portfolio Control**: Trigger rebalancing and manage positions
- **Interactive Buttons**: Quick access to all features via inline buttons
- **User Authorization**: Secure access control for authorized users only

### Setup Telegram Bot:

1. **Create a Telegram Bot:**
   ```bash
   # Message @BotFather on Telegram
   # Send: /newbot
   # Follow instructions to create your bot
   # Save the bot token
   ```

2. **Configure the Bot:**
   ```bash
   # Edit telegram_config.json
   # Replace "YOUR_TELEGRAM_BOT_TOKEN_HERE" with your actual token
   ```

3. **Start the Telegram Bot:**
   ```bash
   python telegram_bot.py
   ```

### Telegram Bot Features:

- **📊 Portfolio Status**: Real-time portfolio value and token holdings
- **📈 Trade History**: Recent trades with success/failure status
- **🏆 Competition Info**: Current competition status and rankings
- **📋 Leaderboard**: Top participants and performance metrics
- **💰 Token Balances**: Detailed balance information for all tokens
- **🔄 Portfolio Rebalancing**: Trigger automatic portfolio rebalancing
- **❓ Help System**: Complete command reference and tips
- **🔐 Security**: User authorization and access control
- **📱 Mobile Interface**: Optimized for mobile Telegram app
- **⚡ Real-time Updates**: Live data from your trading system

### Telegram Commands:

- `/start` - 🚀 Start the bot and see main menu
- `/status` - 📊 Get current portfolio status
- `/trades` - 📈 View recent trades
- `/competition` - 🏆 Check competition status
- `/leaderboard` - 📋 View competition leaderboard
- `/balance` - 💰 Check token balances
- `/rebalance` - 🔄 Trigger portfolio rebalancing
- `/help` - ❓ Show available commands

```bash
python run_agent.py
```

### Manual Portfolio Rebalancing

```bash
python portfolio_manager.py
```

## 📁 Project Structure

```
recallgunahkar/
├── web_interface.py          # Flask web dashboard
├── portfolio_manager.py      # Main portfolio management logic
├── recall_client.py          # Recall Network API client
├── run_agent.py             # Agent runner script
├── env_config.py            # Environment configuration (create from example)
├── portfolio_config.json    # Portfolio allocations (create from example)
├── requirements.txt         # Python dependencies
├── templates/
│   └── index.html          # Dashboard HTML template
└── README.md               # This file
```

## 🔧 API Endpoints

### Web Dashboard API

- `GET /` - Main dashboard page
- `GET /api/status` - Portfolio status
- `POST /api/rebalance` - Trigger manual rebalancing
- `POST /api/trade` - Execute manual trade
- `GET /api/competition/status` - Competition status
- `GET /api/competition/leaderboard` - Leaderboard
- `GET /api/trades` - Trade history
- `GET /api/health` - Health check

### Manual Trade Format

```json
{
  "symbol": "WETH",
  "side": "buy",
  "amount": 100.0,
  "reason": "Manual trade"
}
```

## 🎯 Supported Tokens

- **USDC** - USD Coin
- **WETH** - Wrapped Ethereum
- **WBTC** - Wrapped Bitcoin
- **SOL** - Solana
- **USDbC** - Recall Network USD Base Coin

## 🔒 Security

- API keys are stored in `env_config.py` (not committed to git)
- Sensitive files are excluded via `.gitignore`
- All API communications use HTTPS
- Rate limiting implemented for API calls

## 🤖 AI Features

The agent uses OpenAI's GPT models for:
- Market sentiment analysis
- Dynamic target allocation adjustment
- Trade timing optimization
- Risk assessment

## 📈 Performance Monitoring

- Real-time portfolio value tracking
- Trade success rate monitoring
- Competition ranking updates
- Performance analytics

## 🐛 Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Check your Recall API key in `env_config.py`
   - Verify network connectivity
   - Ensure API endpoint is correct

2. **Portfolio Not Loading**
   - Verify portfolio configuration
   - Check API permissions
   - Review error logs

3. **Trades Not Executing**
   - Check minimum trade size settings
   - Verify sufficient balance
   - Review trade parameters

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

---

**Made with ❤️ for the Recall Network Competition**
