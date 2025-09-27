#!/usr/bin/env python3
"""
Gunahkar Casper - Telegram Bot Setup Script
Interactive setup script for configuring the Telegram bot
"""

import json
import os
import sys

def setup_telegram_bot():
    """Interactive setup for Telegram bot"""
    print("🤖 Gunahkar Casper Telegram Bot Setup")
    print("=" * 50)
    
    # Check if config file exists
    config_file = "telegram_config.json"
    
    if os.path.exists(config_file):
        print("📁 Found existing telegram_config.json")
        with open(config_file, 'r') as f:
            config = json.load(f)
    else:
        print("📝 Creating new telegram_config.json")
        config = {
            "token": "YOUR_TELEGRAM_BOT_TOKEN_HERE",
            "allowed_users": [],
            "admin_users": [],
            "settings": {
                "auto_notifications": True,
                "notification_interval": 300,
                "trade_alerts": True,
                "portfolio_alerts": True,
                "competition_alerts": True
            }
        }
    
    print("\n📋 Current Configuration:")
    print(f"Token: {config['token']}")
    print(f"Allowed Users: {config['allowed_users']}")
    print(f"Admin Users: {config['admin_users']}")
    
    print("\n🔧 Setup Options:")
    print("1. Set Telegram Bot Token")
    print("2. Add Allowed Users")
    print("3. Add Admin Users")
    print("4. Configure Settings")
    print("5. Save and Exit")
    print("6. Exit without saving")
    
    while True:
        try:
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == "1":
                print("\n📱 Setting Telegram Bot Token")
                print("To get your bot token:")
                print("1. Open Telegram and message @BotFather")
                print("2. Send /newbot")
                print("3. Follow the instructions to create your bot")
                print("4. Copy the token provided by BotFather")
                
                token = input("\nEnter your bot token: ").strip()
                if token and token != "YOUR_TELEGRAM_BOT_TOKEN_HERE":
                    config["token"] = token
                    print("✅ Token updated successfully!")
                else:
                    print("❌ Invalid token provided")
            
            elif choice == "2":
                print("\n👥 Adding Allowed Users")
                print("Enter Telegram user IDs (one per line, empty line to finish):")
                print("To get your user ID, message @userinfobot on Telegram")
                
                allowed_users = []
                while True:
                    user_id = input("User ID (or empty to finish): ").strip()
                    if not user_id:
                        break
                    try:
                        allowed_users.append(int(user_id))
                    except ValueError:
                        print("❌ Invalid user ID, must be a number")
                
                if allowed_users:
                    config["allowed_users"] = allowed_users
                    print(f"✅ Added {len(allowed_users)} allowed users")
                else:
                    print("ℹ️ No users added (bot will be public)")
            
            elif choice == "3":
                print("\n👑 Adding Admin Users")
                print("Enter admin user IDs (one per line, empty line to finish):")
                
                admin_users = []
                while True:
                    user_id = input("Admin User ID (or empty to finish): ").strip()
                    if not user_id:
                        break
                    try:
                        admin_users.append(int(user_id))
                    except ValueError:
                        print("❌ Invalid user ID, must be a number")
                
                if admin_users:
                    config["admin_users"] = admin_users
                    print(f"✅ Added {len(admin_users)} admin users")
                else:
                    print("ℹ️ No admin users added")
            
            elif choice == "4":
                print("\n⚙️ Configuring Bot Settings")
                
                # Auto notifications
                auto_notif = input("Enable auto notifications? (y/n): ").strip().lower()
                config["settings"]["auto_notifications"] = auto_notif in ['y', 'yes']
                
                # Notification interval
                try:
                    interval = int(input("Notification interval in seconds (default 300): ").strip() or "300")
                    config["settings"]["notification_interval"] = interval
                except ValueError:
                    print("❌ Invalid interval, using default 300 seconds")
                
                # Trade alerts
                trade_alerts = input("Enable trade alerts? (y/n): ").strip().lower()
                config["settings"]["trade_alerts"] = trade_alerts in ['y', 'yes']
                
                # Portfolio alerts
                portfolio_alerts = input("Enable portfolio alerts? (y/n): ").strip().lower()
                config["settings"]["portfolio_alerts"] = portfolio_alerts in ['y', 'yes']
                
                # Competition alerts
                competition_alerts = input("Enable competition alerts? (y/n): ").strip().lower()
                config["settings"]["competition_alerts"] = competition_alerts in ['y', 'yes']
                
                print("✅ Settings updated successfully!")
            
            elif choice == "5":
                # Save configuration
                with open(config_file, 'w') as f:
                    json.dump(config, f, indent=2)
                
                print("\n✅ Configuration saved successfully!")
                print("\n📋 Final Configuration:")
                print(f"Token: {config['token']}")
                print(f"Allowed Users: {config['allowed_users']}")
                print(f"Admin Users: {config['admin_users']}")
                print(f"Auto Notifications: {config['settings']['auto_notifications']}")
                print(f"Notification Interval: {config['settings']['notification_interval']} seconds")
                
                print("\n🚀 To start the Telegram bot:")
                print("python telegram_bot.py")
                
                print("\n📱 To use the bot:")
                print("1. Start the bot with the command above")
                print("2. Open Telegram and search for your bot")
                print("3. Send /start to begin")
                
                break
            
            elif choice == "6":
                print("❌ Exiting without saving changes")
                break
            
            else:
                print("❌ Invalid option, please select 1-6")
        
        except KeyboardInterrupt:
            print("\n\n❌ Setup cancelled by user")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    setup_telegram_bot()









