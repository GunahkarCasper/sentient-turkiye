#!/usr/bin/env python3
"""
Gunahkar Casper - Telegram Bot Integration
Telegram bot for monitoring and controlling the trading system
"""

import asyncio
import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from portfolio_manager import PortfolioManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GunahkarCasperTelegramBot:
    """Telegram Bot for Gunahkar Casper Trading System"""
    
    def __init__(self, token: str, allowed_users: List[int] = None):
        """Initialize the Telegram Bot"""
        self.token = token
        self.allowed_users = allowed_users or []
        self.portfolio_manager = PortfolioManager()
        self.application = None
        
        # Bot commands
        self.commands = {
            'start': '🚀 Start the bot and see main menu',
            'status': '📊 Get current portfolio status',
            'trades': '📈 View recent trades',
            'competition': '🏆 Check competition status',
            'leaderboard': '📋 View competition leaderboard',
            'balance': '💰 Check token balances',
            'rebalance': '🔄 Trigger portfolio rebalancing',
            'help': '❓ Show available commands',
            'settings': '⚙️ Bot settings and configuration'
        }
        
        logger.info("🤖 Gunahkar Casper Telegram Bot initialized!")
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        welcome_text = """
🤖 **Gunahkar Casper Trading Bot**

Welcome to your personal trading assistant!

**Available Commands:**
/status - 📊 Portfolio Status
/trades - 📈 Recent Trades  
/competition - 🏆 Competition Info
/leaderboard - 📋 Leaderboard
/balance - 💰 Token Balances
/rebalance - 🔄 Rebalance Portfolio
/help - ❓ Help & Commands

**Quick Actions:**
Use the buttons below for quick access!
        """
        
        keyboard = [
            [
                InlineKeyboardButton("📊 Portfolio Status", callback_data="status"),
                InlineKeyboardButton("📈 Recent Trades", callback_data="trades")
            ],
            [
                InlineKeyboardButton("🏆 Competition", callback_data="competition"),
                InlineKeyboardButton("📋 Leaderboard", callback_data="leaderboard")
            ],
            [
                InlineKeyboardButton("💰 Balances", callback_data="balance"),
                InlineKeyboardButton("🔄 Rebalance", callback_data="rebalance")
            ],
            [
                InlineKeyboardButton("❓ Help", callback_data="help")
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            
            if not portfolio_data.get('success'):
                await update.message.reply_text("❌ Failed to get portfolio status")
                return
            
            total_value = portfolio_data.get('total_value', 0)
            tokens = portfolio_data.get('tokens', [])
            
            status_text = f"""
📊 **Portfolio Status**

💰 **Total Value:** ${total_value:,.2f}

**Token Holdings:**
"""
            
            for token in tokens:
                symbol = token.get('token', '')
                amount = token.get('amount', 0)
                price = token.get('price', 0)
                value = token.get('value', 0)
                chain = token.get('chain', '')
                allocation = token.get('allocation', 0)
                
                status_text += f"""
🔸 **{symbol}** ({chain.upper()})
   Amount: {amount:.6f}
   Price: ${price:.4f}
   Value: ${value:,.2f}
   Allocation: {allocation:.1f}%
"""
            
            status_text += f"""
⏰ **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            await update.message.reply_text(status_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            await update.message.reply_text(f"❌ Error getting portfolio status: {str(e)}")
    
    async def trades(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /trades command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            trades_data = self.portfolio_manager.get_trade_history()
            
            if not trades_data:
                await update.message.reply_text("📈 No trades found")
                return
            
            trades_text = "📈 **Recent Trades**\n\n"
            
            # Show last 10 trades
            for i, trade in enumerate(trades_data[:10]):
                symbol = trade.get('symbol', '')
                side = trade.get('side', '')
                amount = trade.get('amount', 0)
                price = trade.get('price', 0)
                timestamp = trade.get('timestamp', '')
                success = trade.get('success', False)
                
                status_emoji = "✅" if success else "❌"
                
                trades_text += f"""
{status_emoji} **{side.upper()} {symbol}**
   Amount: {amount:.6f}
   Price: ${price:.4f}
   Time: {timestamp}
"""
            
            if len(trades_data) > 10:
                trades_text += f"\n... and {len(trades_data) - 10} more trades"
            
            await update.message.reply_text(trades_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error getting trades: {e}")
            await update.message.reply_text(f"❌ Error getting trades: {str(e)}")
    
    async def competition(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /competition command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            comp_data = self.portfolio_manager.get_competition_status()
            
            if not comp_data:
                await update.message.reply_text("🏆 No competition data available")
                return
            
            comp_text = f"""
🏆 **Competition Status**

📊 **Status:** {comp_data.get('status', 'Unknown')}
👥 **Participants:** {comp_data.get('participants', 0)}
💰 **Total Prize Pool:** ${comp_data.get('prize_pool', 0):,.2f}
⏰ **End Date:** {comp_data.get('end_date', 'Unknown')}

**Your Stats:**
📈 **Rank:** {comp_data.get('rank', 'Unknown')}
💰 **Portfolio Value:** ${comp_data.get('portfolio_value', 0):,.2f}
📊 **Performance:** {comp_data.get('performance', 0):.2f}%
            """
            
            await update.message.reply_text(comp_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error getting competition data: {e}")
            await update.message.reply_text(f"❌ Error getting competition data: {str(e)}")
    
    async def leaderboard(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /leaderboard command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            leaderboard_data = self.portfolio_manager.get_leaderboard()
            
            if not leaderboard_data:
                await update.message.reply_text("📋 No leaderboard data available")
                return
            
            leaderboard_text = "📋 **Competition Leaderboard**\n\n"
            
            # Show top 10
            for i, entry in enumerate(leaderboard_data[:10]):
                rank = entry.get('rank', i + 1)
                username = entry.get('username', 'Unknown')
                portfolio_value = entry.get('portfolio_value', 0)
                performance = entry.get('performance', 0)
                
                medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
                
                leaderboard_text += f"""
{medal} **{username}**
   Portfolio: ${portfolio_value:,.2f}
   Performance: {performance:.2f}%
"""
            
            await update.message.reply_text(leaderboard_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error getting leaderboard: {e}")
            await update.message.reply_text(f"❌ Error getting leaderboard: {str(e)}")
    
    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            
            if not portfolio_data.get('success'):
                await update.message.reply_text("❌ Failed to get balance data")
                return
            
            tokens = portfolio_data.get('tokens', [])
            
            balance_text = "💰 **Token Balances**\n\n"
            
            for token in tokens:
                symbol = token.get('token', '')
                amount = token.get('amount', 0)
                value = token.get('value', 0)
                chain = token.get('chain', '')
                
                balance_text += f"""
🔸 **{symbol}** ({chain.upper()})
   Balance: {amount:.6f}
   Value: ${value:,.2f}
"""
            
            await update.message.reply_text(balance_text, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            await update.message.reply_text(f"❌ Error getting balance: {str(e)}")
    
    async def rebalance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /rebalance command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        try:
            # Get current holdings
            holdings = self.portfolio_manager.get_holdings()
            if not holdings:
                await update.message.reply_text("❌ No holdings found for rebalancing")
                return
            
            # Get rebalancing orders
            orders = self.portfolio_manager.get_rebalancing_orders(holdings)
            
            if not orders:
                await update.message.reply_text("✅ Portfolio is already balanced!")
                return
            
            # Execute rebalancing
            result = self.portfolio_manager.execute_rebalancing(orders)
            
            if result:
                await update.message.reply_text(f"✅ Portfolio rebalancing completed! {len(orders)} orders executed.")
            else:
                await update.message.reply_text("❌ Portfolio rebalancing failed")
            
        except Exception as e:
            logger.error(f"Error during rebalancing: {e}")
            await update.message.reply_text(f"❌ Error during rebalancing: {str(e)}")
    
    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        if not self._is_authorized(update.effective_user.id):
            await update.message.reply_text("❌ You are not authorized to use this bot.")
            return
        
        help_text = "❓ **Available Commands**\n\n"
        
        for command, description in self.commands.items():
            help_text += f"/{command} - {description}\n"
        
        help_text += """
**Quick Tips:**
• Use /status to check your portfolio anytime
• /trades shows your recent trading activity
• /competition keeps you updated on the competition
• /rebalance to optimize your portfolio allocation

**Need Help?**
Contact the bot administrator for support.
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        if not self._is_authorized(update.effective_user.id):
            await update.callback_query.answer("❌ You are not authorized to use this bot.")
            return
        
        query = update.callback_query
        await query.answer()
        
        if query.data == "status":
            await self._handle_status_callback(query)
        elif query.data == "trades":
            await self._handle_trades_callback(query)
        elif query.data == "competition":
            await self._handle_competition_callback(query)
        elif query.data == "leaderboard":
            await self._handle_leaderboard_callback(query)
        elif query.data == "balance":
            await self._handle_balance_callback(query)
        elif query.data == "rebalance":
            await self._handle_rebalance_callback(query)
        elif query.data == "help":
            await self._handle_help_callback(query)
    
    async def _handle_status_callback(self, query):
        """Handle status button callback"""
        try:
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            
            if not portfolio_data.get('success'):
                await query.edit_message_text("❌ Failed to get portfolio status")
                return
            
            total_value = portfolio_data.get('total_value', 0)
            
            status_text = f"""
📊 **Portfolio Status**

💰 **Total Value:** ${total_value:,.2f}

**Token Summary:**
"""
            
            tokens = portfolio_data.get('tokens', [])
            for token in tokens[:5]:  # Show first 5 tokens
                symbol = token.get('token', '')
                value = token.get('value', 0)
                allocation = token.get('allocation', 0)
                
                status_text += f"🔸 {symbol}: ${value:,.2f} ({allocation:.1f}%)\n"
            
            if len(tokens) > 5:
                status_text += f"\n... and {len(tokens) - 5} more tokens"
            
            status_text += f"\n⏰ Updated: {datetime.now().strftime('%H:%M:%S')}"
            
            keyboard = [[InlineKeyboardButton("🔄 Refresh", callback_data="status")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(status_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_trades_callback(self, query):
        """Handle trades button callback"""
        try:
            trades_data = self.portfolio_manager.get_trade_history()
            
            if not trades_data:
                await query.edit_message_text("📈 No trades found")
                return
            
            trades_text = "📈 **Recent Trades**\n\n"
            
            for i, trade in enumerate(trades_data[:5]):
                symbol = trade.get('symbol', '')
                side = trade.get('side', '')
                amount = trade.get('amount', 0)
                success = trade.get('success', False)
                
                status_emoji = "✅" if success else "❌"
                trades_text += f"{status_emoji} {side.upper()} {amount:.6f} {symbol}\n"
            
            if len(trades_data) > 5:
                trades_text += f"\n... and {len(trades_data) - 5} more"
            
            keyboard = [[InlineKeyboardButton("🔄 Refresh", callback_data="trades")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(trades_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_competition_callback(self, query):
        """Handle competition button callback"""
        try:
            comp_data = self.portfolio_manager.get_competition_status()
            
            if not comp_data:
                await query.edit_message_text("🏆 No competition data available")
                return
            
            comp_text = f"""
🏆 **Competition Status**

📊 Status: {comp_data.get('status', 'Unknown')}
👥 Participants: {comp_data.get('participants', 0)}
💰 Prize Pool: ${comp_data.get('prize_pool', 0):,.2f}

**Your Rank:** {comp_data.get('rank', 'Unknown')}
**Portfolio:** ${comp_data.get('portfolio_value', 0):,.2f}
            """
            
            keyboard = [[InlineKeyboardButton("🔄 Refresh", callback_data="competition")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(comp_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_leaderboard_callback(self, query):
        """Handle leaderboard button callback"""
        try:
            leaderboard_data = self.portfolio_manager.get_leaderboard()
            
            if not leaderboard_data:
                await query.edit_message_text("📋 No leaderboard data available")
                return
            
            leaderboard_text = "📋 **Top 10 Leaderboard**\n\n"
            
            for i, entry in enumerate(leaderboard_data[:10]):
                rank = entry.get('rank', i + 1)
                username = entry.get('username', 'Unknown')
                portfolio_value = entry.get('portfolio_value', 0)
                
                medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
                leaderboard_text += f"{medal} {username}: ${portfolio_value:,.2f}\n"
            
            keyboard = [[InlineKeyboardButton("🔄 Refresh", callback_data="leaderboard")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(leaderboard_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_balance_callback(self, query):
        """Handle balance button callback"""
        try:
            portfolio_data = self.portfolio_manager.get_portfolio_status()
            
            if not portfolio_data.get('success'):
                await query.edit_message_text("❌ Failed to get balance data")
                return
            
            tokens = portfolio_data.get('tokens', [])
            
            balance_text = "💰 **Token Balances**\n\n"
            
            for token in tokens[:5]:
                symbol = token.get('token', '')
                amount = token.get('amount', 0)
                value = token.get('value', 0)
                
                balance_text += f"🔸 {symbol}: {amount:.6f} (${value:,.2f})\n"
            
            if len(tokens) > 5:
                balance_text += f"\n... and {len(tokens) - 5} more tokens"
            
            keyboard = [[InlineKeyboardButton("🔄 Refresh", callback_data="balance")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(balance_text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_rebalance_callback(self, query):
        """Handle rebalance button callback"""
        try:
            holdings = self.portfolio_manager.get_holdings()
            if not holdings:
                await query.edit_message_text("❌ No holdings found for rebalancing")
                return
            
            orders = self.portfolio_manager.get_rebalancing_orders(holdings)
            
            if not orders:
                await query.edit_message_text("✅ Portfolio is already balanced!")
                return
            
            result = self.portfolio_manager.execute_rebalancing(orders)
            
            if result:
                await query.edit_message_text(f"✅ Rebalancing completed! {len(orders)} orders executed.")
            else:
                await query.edit_message_text("❌ Rebalancing failed")
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {str(e)}")
    
    async def _handle_help_callback(self, query):
        """Handle help button callback"""
        help_text = "❓ **Available Commands**\n\n"
        
        for command, description in self.commands.items():
            help_text += f"/{command} - {description}\n"
        
        help_text += "\nUse the buttons for quick access!"
        
        keyboard = [
            [
                InlineKeyboardButton("📊 Status", callback_data="status"),
                InlineKeyboardButton("📈 Trades", callback_data="trades")
            ],
            [
                InlineKeyboardButton("🏆 Competition", callback_data="competition"),
                InlineKeyboardButton("📋 Leaderboard", callback_data="leaderboard")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    def _is_authorized(self, user_id: int) -> bool:
        """Check if user is authorized"""
        if not self.allowed_users:
            return True  # Allow all users if no restrictions
        return user_id in self.allowed_users
    
    async def setup_handlers(self):
        """Setup bot handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("status", self.status))
        self.application.add_handler(CommandHandler("trades", self.trades))
        self.application.add_handler(CommandHandler("competition", self.competition))
        self.application.add_handler(CommandHandler("leaderboard", self.leaderboard))
        self.application.add_handler(CommandHandler("balance", self.balance))
        self.application.add_handler(CommandHandler("rebalance", self.rebalance))
        self.application.add_handler(CommandHandler("help", self.help))
        
        # Button callback handler
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Set commands for bot menu
        commands = [{"command": cmd, "description": desc} for cmd, desc in self.commands.items()]
        await self.application.bot.set_my_commands(commands)
    
    async def start_bot(self):
        """Start the Telegram bot"""
        try:
            self.application = Application.builder().token(self.token).build()
            await self.setup_handlers()
            
            logger.info("🤖 Starting Telegram bot...")
            await self.application.initialize()
            await self.application.start()
            await self.application.run_polling()
            
        except Exception as e:
            logger.error(f"❌ Error starting Telegram bot: {e}")
            raise

def load_config() -> Dict:
    """Load bot configuration"""
    config_file = "telegram_config.json"
    
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    
    # Default configuration
    default_config = {
        "token": "YOUR_TELEGRAM_BOT_TOKEN_HERE",
        "allowed_users": [],
        "admin_users": []
    }
    
    # Create config file
    with open(config_file, 'w') as f:
        json.dump(default_config, f, indent=2)
    
    return default_config

async def main():
    """Main function"""
    config = load_config()
    
    if config["token"] == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("❌ Please set your Telegram bot token in telegram_config.json")
        print("1. Create a bot with @BotFather on Telegram")
        print("2. Get the bot token")
        print("3. Update telegram_config.json with your token")
        return
    
    bot = GunahkarCasperTelegramBot(
        token=config["token"],
        allowed_users=config.get("allowed_users", [])
    )
    
    await bot.start_bot()

if __name__ == "__main__":
    asyncio.run(main())









