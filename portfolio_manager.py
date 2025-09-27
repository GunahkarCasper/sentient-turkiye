#!/usr/bin/env python3
"""
Portfolio Manager - Manages portfolio rebalancing and AI adjustments
"""

import time
import logging
from recall_client import RecallClient

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PortfolioManager:
    """Manages portfolio rebalancing and AI adjustments"""
    
    def __init__(self):
        self.client = RecallClient()
        self.recall_client = self.client  # For web interface compatibility
        
        # USDC için sabit fiyat tanımla
        self.TOKEN_MAP = {
            "USDC_arbitrum": "usd-coin",
            "USDC_base": "usd-coin", 
            "USDC_eth": "usd-coin",
            "USDC_optimism": "usd-coin",
            "USDC_polygon": "usd-coin",
            "USDC_svm": "usd-coin",
            "USDbC": "usd-coin",  # Base chain USDC
            "WETH": "weth",
            "WBTC": "wrapped-bitcoin",
            "SOL": "solana"
        }
        
        # CoinGecko ID mapping
        self.COINGECKO_IDS = {
            "USDC": "usd-coin",
            "USDbC": "usd-coin",
            "WETH": "weth",
            "WBTC": "wrapped-bitcoin",
            "SOL": "solana",
            "MASA": "masa",
            "ELX": "elixir",
            "YBR": "yield-protocol",
            "SYNT": "synthetix-network-token",
            "AIXCB": "aixcb",
            "EMP": "empyreal",
            "BONK": "bonk",
            "XEN": "xen-crypto",
            "GMX": "gmx"
        }
        
        # Load configuration from portfolio_config.json
        try:
            import json
            with open('portfolio_config.json', 'r') as f:
                config = json.load(f)
                self.TARGET_ALLOCATIONS = config.get('targetAllocations', {
                    "USDC": 0.40,
                    "WETH": 0.20,
                    "WBTC": 0.10,
                    "SOL": 0.15,
                    "USDbC": 0.15
                })
                self.RISK_MANAGEMENT = config.get('riskManagement', {
                    "maxDailyTrades": 12,
                    "cooldownSeconds": 90,
                    "stopLossPercent": 5,
                    "takeProfitPercent": 10,
                    "maxTokenExposure": 25,
                    "minProfitPercent": 3,
                    "maxSlippagePercent": 2
                })
                self.STRATEGY = config.get('strategy', {
                    "emaPeriod": 21,
                    "momentumPeriod": 10,
                    "portfolioAllocation": {
                        "stable": 40,
                        "majors": 30,
                        "opportunities": 30
                    },
                    "chains": ["Ethereum", "Arbitrum", "Base", "SVM"]
                })
                self.AGENT_NAME = config.get('agentName', 'Gunahkar Casper')
                self.TICK_INTERVAL = config.get('tickIntervalSeconds', 60)
        except FileNotFoundError:
            logger.warning("portfolio_config.json not found, using default allocations")
            self.TARGET_ALLOCATIONS = {
                "USDC": 0.40,
                "WETH": 0.20,
                "WBTC": 0.10,
                "SOL": 0.15,
                "USDbC": 0.15
            }
            self.RISK_MANAGEMENT = {
                "maxDailyTrades": 12,
                "cooldownSeconds": 90,
                "stopLossPercent": 5,
                "takeProfitPercent": 10,
                "maxTokenExposure": 25,
                "minProfitPercent": 3,
                "maxSlippagePercent": 2
            }
            self.STRATEGY = {
                "emaPeriod": 21,
                "momentumPeriod": 10,
                "portfolioAllocation": {
                    "stable": 40,
                    "majors": 30,
                    "opportunities": 30
                },
                "chains": ["Ethereum", "Arbitrum", "Base", "SVM"]
            }
            self.AGENT_NAME = 'Gunahkar Casper'
            self.TICK_INTERVAL = 60
        
        # Price cache
        self.price_cache = {}
        self.last_price_update = 0
        self.price_cache_duration = 60  # 1 minute
        
        # Rebalancing settings
        self.rebalance_threshold = 0.05  # 5% deviation threshold
        self.min_trade_amount = 0.001
        
        # Trading state
        self.daily_trades = 0
        self.last_trade_time = 0
        self.trade_history = []
    
    def get_token_price(self, symbol):
        """Get token price - USDC için sabit fiyat, diğerleri için API"""
        try:
            # USDC için sabit fiyat
            if self.TOKEN_MAP.get(symbol) == "usd-coin":
                return 1.0
            
            # Cache kontrolü
            current_time = time.time()
            if (symbol in self.price_cache and 
                current_time - self.last_price_update < self.price_cache_duration):
                return self.price_cache[symbol]
            
            # CoinGecko'dan fiyat çek
            coingecko_id = self.COINGECKO_IDS.get(symbol)
            if not coingecko_id:
                logger.warning(f"No CoinGecko ID found for {symbol}")
                return 1.0
            
            import requests
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coingecko_id}&vs_currencies=usd"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                price = data.get(coingecko_id, {}).get('usd', 1.0)
                
                # Cache'e kaydet
                self.price_cache[symbol] = price
                self.last_price_update = current_time
                
                return price
            else:
                logger.warning(f"Failed to fetch price for {symbol}: {response.status_code}")
                return self.price_cache.get(symbol, 1.0)
                
        except Exception as e:
            logger.warning(f"Error fetching price for {symbol}: {e}")
            return self.price_cache.get(symbol, 1.0)
    
    def get_current_holdings(self):
        """Get current portfolio holdings with chain information"""
        try:
            portfolio = self.client.get_portfolio()
            if not portfolio.get('success'):
                logger.error("Failed to get portfolio")
                return {}
            
            balances = portfolio.get('balances', [])
            holdings = {}
            
            for balance in balances:
                symbol = balance.get('symbol', '')
                amount = balance.get('amount', 0)
                chain = balance.get('specificChain', 'unknown')
                value = balance.get('value', 0)
                
                # Chain bilgisi ile key oluştur
                key = f"{symbol}_{chain}"
                
                # USDC için sabit fiyat kullan
                if symbol in ["USDC", "USDbC"]:
                    price = 1.0
                    value = amount * price
                else:
                    price = self.get_token_price(symbol)
                    value = amount * price
                
                holdings[key] = {
                    'amount': amount,
                    'price': price,
                    'value': value,
                    'chain': chain,
                    'symbol': symbol
                }
            
            return holdings
            
        except Exception as e:
            logger.error(f"Error getting holdings: {e}")
            return {}
    
    def calculate_allocations(self, holdings):
        """Calculate current allocations"""
        if not holdings:
            return {}
        
        total_value = sum(hold['value'] for hold in holdings.values())
        if total_value == 0:
            return {}
        
        allocations = {}
        for key, hold in holdings.items():
            symbol = hold['symbol']
            allocation = (hold['value'] / total_value) * 100
            allocations[symbol] = allocation
        
        return allocations
    
    def get_rebalancing_orders(self, holdings):
        """Get rebalancing orders based on Gunahkar Casper strategy"""
        if not holdings:
            return []
        
        # Risk management check
        current_time = time.time()
        if (self.daily_trades >= self.RISK_MANAGEMENT['maxDailyTrades'] or 
            current_time - self.last_trade_time < self.RISK_MANAGEMENT['cooldownSeconds']):
            logger.info(f"Risk management: Daily trades ({self.daily_trades}/{self.RISK_MANAGEMENT['maxDailyTrades']}) or cooldown active")
            return []
        
        total_value = sum(hold['value'] for hold in holdings.values())
        if total_value == 0:
            return []
        
        orders = []
        
        # Calculate current allocations
        current_allocations = {}
        for key, hold in holdings.items():
            symbol = hold['symbol']
            allocation = hold['value'] / total_value
            current_allocations[symbol] = current_allocations.get(symbol, 0) + allocation
        
        logger.info(f"Current allocations: {current_allocations}")
        
        # USDC bakiyesini kontrol et
        usdc_balance = 0
        for key, hold in holdings.items():
            if hold['symbol'] == 'USDC':
                usdc_balance += hold['value']
        
        logger.info(f"Available USDC balance: ${usdc_balance:.2f}")
        
        # USDbC bakiyesini kontrol et
        usdbc_balance = 0
        for key, hold in holdings.items():
            if hold['symbol'] == 'USDbC':
                usdbc_balance += hold['value']
        
        logger.info(f"Available USDbC balance: ${usdbc_balance:.2f}")
        
        # Gunahkar Casper Strategy: Smart rebalancing with risk management
        
        # Strategy 1: Stablecoin rebalancing (40% target)
        stable_target = self.STRATEGY['portfolioAllocation']['stable'] / 100
        stable_current = current_allocations.get('USDC', 0) + current_allocations.get('USDbC', 0)
        
        if stable_current < stable_target * 0.9:  # 10% below target
            # Need more stablecoins
            if usdc_balance > 1:
                orders.append({
                    'type': 'buy_usdc_small',
                    'symbol': 'USDC',
                    'amount_usd': 0.0001
                })
                logger.info(f"✅ Buy USDC for stablecoin rebalancing: $0.0001")
        
        # Strategy 2: Major tokens rebalancing (30% target)
        majors_target = self.STRATEGY['portfolioAllocation']['majors'] / 100
        majors_current = current_allocations.get('WETH', 0) + current_allocations.get('WBTC', 0)
        
        if majors_current < majors_target * 0.9:  # 10% below target
            # Need more major tokens
            if usdc_balance > 1:
                orders.append({
                    'type': 'buy_usdc_small',
                    'symbol': 'WETH',
                    'amount_usd': 0.0001
                })
                logger.info(f"✅ Buy WETH for majors rebalancing: $0.0001")
        
        # Strategy 3: Opportunity tokens (35% target) - New tokens included
        opportunities_target = self.STRATEGY['portfolioAllocation']['opportunities'] / 100
        new_tokens = ['SOL', 'MASA', 'ELX', 'YBR', 'SYNT', 'AIXCB', 'EMP', 'BONK', 'XEN', 'GMX']
        opportunities_current = sum(current_allocations.get(token, 0) for token in new_tokens)
        
        if opportunities_current < opportunities_target * 0.9:  # 10% below target
            # Need more opportunity tokens - prioritize based on target allocations
            if usdc_balance > 1:
                # Check which new tokens need more allocation
                for token in new_tokens:
                    target_allocation = self.TARGET_ALLOCATIONS.get(token, 0)
                    current_allocation = current_allocations.get(token, 0)
                    
                    if current_allocation < target_allocation * 0.8:  # 20% below target
                        orders.append({
                            'type': 'buy_usdc_small',
                            'symbol': token,
                            'amount_usd': 0.0001
                        })
                        logger.info(f"✅ Buy {token} for opportunities rebalancing: $0.0001")
                        break  # Only add one token per rebalancing cycle
        
        # Strategy 4: Cross-chain diversification (USDbC → WETH)
        if usdbc_balance > 1:
            orders.append({
                'type': 'buy_usdbc',
                'symbol': 'WETH',
                'amount_usd': 0.0001
            })
            logger.info(f"✅ Buy WETH with USDbC for cross-chain diversification: $0.0001")
        
        return orders
    
    def execute_rebalancing(self, orders):
        """Execute rebalancing orders with Gunahkar Casper risk management"""
        if not orders:
            logger.info("No rebalancing orders")
            return
        
        logger.info(f"Executing {len(orders)} rebalancing orders...")
        
        successful_trades = 0
        failed_trades = 0
        
        for i, order in enumerate(orders, 1):
            try:
                # Risk management check
                current_time = time.time()
                if (self.daily_trades >= self.RISK_MANAGEMENT['maxDailyTrades'] or 
                    current_time - self.last_trade_time < self.RISK_MANAGEMENT['cooldownSeconds']):
                    logger.info(f"Risk management: Skipping trade {i} - daily limit or cooldown active")
                    continue
                
                logger.info(f"Processing trade {i}/{len(orders)}: {order['type']} {order.get('symbol', '')}")
                
                if order['type'] == 'stablecoin_swap':
                    result = self._execute_stablecoin_swap(order)
                elif order['type'] == 'buy_usdbc':
                    result = self._execute_buy_usdbc_order(order)
                elif order['type'] == 'buy_usdc_small':
                    result = self._execute_buy_usdc_small_order(order)
                elif order['type'] == 'buy_usdbc_same_chain':
                    result = self._execute_buy_usdbc_same_chain_order(order)
                elif order['type'] == 'buy_usdc_same_chain':
                    result = self._execute_buy_usdc_same_chain_order(order)
                elif order['type'] == 'stablecoin_swap_same_chain':
                    result = self._execute_stablecoin_swap_same_chain_order(order)
                elif order['type'] == 'buy':
                    result = self._execute_buy_order(order)
                else:
                    result = self._execute_sell_order(order)
                
                if result:
                    successful_trades += 1
                    self.daily_trades += 1
                    self.last_trade_time = current_time
                    
                    # Track trade history
                    trade_record = {
                        'timestamp': current_time,
                        'type': order['type'],
                        'symbol': order.get('symbol', ''),
                        'amount': order.get('amount_usd', 0),
                        'success': True
                    }
                    self.trade_history.append(trade_record)
                    
                    logger.info(f"✅ Trade {i} successful")
                else:
                    failed_trades += 1
                    logger.warning(f"❌ Trade {i} failed")
                
                # Cooldown between trades
                time.sleep(self.RISK_MANAGEMENT['cooldownSeconds'])
                    
            except Exception as e:
                failed_trades += 1
                logger.error(f"❌ Trade {i} failed with exception: {e}")
        
        logger.info(f"Rebalancing complete: {successful_trades}/{len(orders)} trades successful, {failed_trades} failed")
        logger.info(f"Daily trades: {self.daily_trades}/{self.RISK_MANAGEMENT['maxDailyTrades']}")
        
        if successful_trades > 0:
            logger.info("🎉 Some trades were successful!")
        else:
            logger.warning("⚠️ No trades were successful")
    
    def _execute_buy_order(self, order):
        """Execute buy order with multiple chain attempts"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            # Çok küçük amount'lar kullan
            if amount_usd > 1:
                amount_usd = 0.001  # 0.001 USDC
            
            logger.info(f"Attempting to buy {symbol} for ${amount_usd:.6f}")
            
            # Farklı USDC chain'lerini dene
            usdc_chains = [
                ("arbitrum", "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"),
                ("optimism", "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"),
                ("eth", "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")
            ]
            
            for chain_name, usdc_address in usdc_chains:
                try:
                    logger.info(f"Trying {chain_name} chain for {symbol}")
                    
                    if symbol == "WETH":
                        result = self.client.execute_trade(
                            from_token=usdc_address,  # USDC
                            to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                            amount=str(int(amount_usd * 1e6)),  # Convert to base units
                            reason=f"Buy {symbol} for rebalancing",
                            from_specific_chain=chain_name,
                            to_specific_chain="eth"
                        )
                    elif symbol == "WBTC":
                        result = self.client.execute_trade(
                            from_token=usdc_address,  # USDC
                            to_token="0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",   # WBTC
                            amount=str(int(amount_usd * 1e6)),
                            reason=f"Buy {symbol} for rebalancing",
                            from_specific_chain=chain_name,
                            to_specific_chain="eth"
                        )
                    elif symbol == "SOL":
                        result = self.client.execute_trade(
                            from_token=usdc_address,  # USDC
                            to_token="So11111111111111111111111111111111111111112",  # SOL
                            amount=str(int(amount_usd * 1e6)),
                            reason=f"Buy {symbol} for rebalancing",
                            from_specific_chain=chain_name,
                            to_specific_chain="svm"
                        )
                    else:
                        logger.warning(f"Unknown symbol for buy: {symbol}")
                        return False
                    
                    if result.get('success'):
                        logger.info(f"✅ Buy {symbol} successful on {chain_name}: ${amount_usd:.6f}")
                        return True
                    else:
                        error_msg = result.get('error', 'Unknown error')
                        logger.warning(f"❌ Buy {symbol} failed on {chain_name}: {error_msg}")
                        
                except Exception as e:
                    logger.warning(f"Error on {chain_name} chain: {e}")
                    continue
            
            logger.error(f"❌ Buy {symbol} failed on all chains")
            return False
                
        except Exception as e:
            logger.error(f"Error in buy order: {e}")
            return False
    
    def _execute_stablecoin_swap(self, order):
        """Execute stablecoin swap - USDbC ↔ USDC"""
        try:
            from_token = order['from']
            to_token = order['to']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting stablecoin swap: {from_token} → {to_token} for ${amount_usd:.2f}")
            
            if from_token == "USDbC" and to_token == "USDC":
                # USDbC'den USDC'ye - aynı chain'de
                result = self.client.execute_trade(
                    from_token="0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # USDbC
                    to_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    amount=str(int(amount_usd * 1e6)),  # USDbC has 6 decimals
                    reason=f"Swap USDbC to USDC for rebalancing",
                    from_specific_chain="base",
                    to_specific_chain="base"  # Aynı chain
                )
            else:
                logger.warning(f"Unknown stablecoin swap: {from_token} → {to_token}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Stablecoin swap successful: {from_token} → {to_token} ${amount_usd:.2f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Stablecoin swap failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in stablecoin swap: {e}")
            return False
    
    def _execute_buy_usdbc_order(self, order):
        """Execute buy order with USDbC"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            # Çok küçük amount kullan
            if amount_usd > 0.1:
                amount_usd = 0.001  # 0.001 USDbC
            
            logger.info(f"Attempting to buy {symbol} with USDbC for ${amount_usd:.6f}")
            
            if symbol == "WETH":
                result = self.client.execute_trade(
                    from_token="0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # USDbC
                    to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                    amount=str(int(amount_usd * 1e6)),  # USDbC has 6 decimals
                    reason=f"Buy {symbol} with USDbC for rebalancing",
                    from_specific_chain="base",
                    to_specific_chain="eth"
                )
            else:
                logger.warning(f"Unknown symbol for USDbC buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDbC successful: ${amount_usd:.2f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDbC failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDbC buy order: {e}")
            return False
    
    def _execute_buy_usdc_order(self, order):
        """Execute buy order with USDC from Arbitrum"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting to buy {symbol} with USDC (Arbitrum) for ${amount_usd:.6f}")
            
            if symbol == "WBTC":
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",   # WBTC
                    amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                    reason=f"Buy {symbol} with USDC for rebalancing",
                    from_specific_chain="arbitrum",
                    to_specific_chain="eth"
                )
            else:
                logger.warning(f"Unknown symbol for USDC buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDC successful: ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDC failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDC buy order: {e}")
            return False
    
    def _execute_buy_usdc_sol_order(self, order):
        """Execute buy order with USDC from Optimism to SOL"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting to buy {symbol} with USDC (Optimism) for ${amount_usd:.6f}")
            
            if symbol == "SOL":
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="So11111111111111111111111111111111111111112",  # SOL
                    amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                    reason=f"Buy {symbol} with USDC for rebalancing",
                    from_specific_chain="optimism",
                    to_specific_chain="svm"
                )
            else:
                logger.warning(f"Unknown symbol for USDC-SOL buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDC successful: ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDC failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDC-SOL buy order: {e}")
            return False
    
    def _execute_buy_usdbc_same_chain_order(self, order):
        """Execute buy order with USDbC on same chain (Base → Base)"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting to buy {symbol} with USDbC (Base → Base) for ${amount_usd:.6f}")
            
            if symbol == "WETH":
                result = self.client.execute_trade(
                    from_token="0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # USDbC
                    to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                    amount=str(int(amount_usd * 1e6)),  # USDbC has 6 decimals
                    reason=f"Buy {symbol} with USDbC for rebalancing",
                    from_specific_chain="base",
                    to_specific_chain="base"  # Aynı chain
                )
            else:
                logger.warning(f"Unknown symbol for USDbC same chain buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDbC (same chain) successful: ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDbC (same chain) failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDbC same chain buy order: {e}")
            return False
    
    def _execute_buy_usdc_small_order(self, order):
        """Execute buy order with USDC (küçük tutarlar)"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting to buy {symbol} with USDC for ${amount_usd:.6f}")
            
            if symbol == "WETH":
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                    amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                    reason=f"Buy {symbol} with USDC for Gunahkar Casper strategy",
                    from_specific_chain="arbitrum",
                    to_specific_chain="eth"
                )
            elif symbol == "SOL":
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="So11111111111111111111111111111111111111112",  # SOL
                    amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                    reason=f"Buy {symbol} with USDC for Gunahkar Casper strategy",
                    from_specific_chain="optimism",
                    to_specific_chain="svm"
                )
            elif symbol == "USDC":
                # USDC'yi USDC'ye çevirmek mantıksız, bu durumu atla
                logger.info(f"Skipping USDC to USDC trade")
                return True
            elif symbol in ["MASA", "ELX", "YBR", "SYNT", "AIXCB", "EMP", "BONK", "XEN", "GMX"]:
                # New tokens - use Ethereum mainnet
                token_address = self.client.TOKEN_MAP.get(symbol)
                if token_address:
                    result = self.client.execute_trade(
                        from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                        to_token=token_address,  # New token
                        amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                        reason=f"Buy {symbol} with USDC for Gunahkar Casper strategy",
                        from_specific_chain="eth",
                        to_specific_chain="eth"
                    )
                else:
                    logger.warning(f"Token address not found for {symbol}")
                    return False
            else:
                logger.warning(f"Unknown symbol for USDC small buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDC successful: ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDC failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDC small buy order: {e}")
            return False
    
    def _execute_buy_usdc_same_chain_order(self, order):
        """Execute buy order with USDC on same chain (Arbitrum → Arbitrum)"""
        try:
            symbol = order['symbol']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting to buy {symbol} with USDC (Arbitrum → Arbitrum) for ${amount_usd:.6f}")
            
            if symbol == "WETH":
                result = self.client.execute_trade(
                    from_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    to_token="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",   # WETH
                    amount=str(int(amount_usd * 1e6)),  # USDC has 6 decimals
                    reason=f"Buy {symbol} with USDC for rebalancing",
                    from_specific_chain="arbitrum",
                    to_specific_chain="arbitrum"  # Aynı chain
                )
            else:
                logger.warning(f"Unknown symbol for USDC same chain buy: {symbol}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Buy {symbol} with USDC (same chain) successful: ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Buy {symbol} with USDC (same chain) failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in USDC same chain buy order: {e}")
            return False
    
    def _execute_stablecoin_swap_same_chain_order(self, order):
        """Execute stablecoin swap on same chain (Base → Base)"""
        try:
            from_token = order['from']
            to_token = order['to']
            amount_usd = order['amount_usd']
            
            logger.info(f"Attempting stablecoin swap: {from_token} → {to_token} (Base → Base) for ${amount_usd:.6f}")
            
            if from_token == "USDbC" and to_token == "USDC":
                result = self.client.execute_trade(
                    from_token="0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # USDbC
                    to_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
                    amount=str(int(amount_usd * 1e6)),  # USDbC has 6 decimals
                    reason=f"Swap USDbC to USDC for rebalancing",
                    from_specific_chain="base",
                    to_specific_chain="base"  # Aynı chain
                )
            else:
                logger.warning(f"Unknown stablecoin swap: {from_token} → {to_token}")
                return False
            
            if result.get('success'):
                logger.info(f"✅ Stablecoin swap (same chain) successful: {from_token} → {to_token} ${amount_usd:.6f}")
                return True
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"❌ Stablecoin swap (same chain) failed: {error_msg}")
                return False
                
        except Exception as e:
            logger.error(f"Error in stablecoin swap same chain: {e}")
            return False
    
    def _execute_sell_order(self, order):
        """Execute sell order"""
        # Similar to buy but reverse
        return self._execute_buy_order(order)  # Simplified for now
    
    def run_rebalancing(self):
        """Run portfolio rebalancing"""
        logger.info("Starting portfolio rebalancing...")
        
        # Get current holdings
        holdings = self.get_current_holdings()
        if not holdings:
            logger.warning("No holdings found")
            return
        
        # Calculate total portfolio value
        total_value = sum(hold['value'] for hold in holdings.values())
        logger.info(f"Portfolio value: ${total_value:,.2f}")
        
        # Calculate current allocations
        allocations = self.calculate_allocations(holdings)
        logger.info(f"Current allocations: {allocations}")
        
        # Get rebalancing orders
        orders = self.get_rebalancing_orders(holdings)
        if not orders:
            logger.info("No rebalancing needed")
            return
        
        logger.info(f"Executing {len(orders)} rebalancing orders...")
        
        # Execute orders
        self.execute_rebalancing(orders)
    
    def get_portfolio_status(self):
        """Get portfolio status for web interface"""
        try:
            from datetime import datetime
            
            holdings = self.get_current_holdings()
            if not holdings:
                return {"error": "No holdings found"}
            
            total_value = 0
            token_data = []
            
            # Calculate values
            for token_chain, hold_data in holdings.items():
                amount = hold_data['amount']
                if amount <= 0:
                    continue
                
                symbol = hold_data['symbol']
                chain = hold_data['chain']
                price = hold_data['price']
                value = hold_data['value']
                total_value += value
                
                token_data.append({
                    "token": symbol,
                    "chain": chain,
                    "amount": round(amount, 6),
                    "price": round(price, 2),
                    "value": round(value, 2),
                    "allocation": round((value / total_value * 100) if total_value > 0 else 0, 2)
                })
            
            return {
                "success": True,
                "total_value": round(total_value, 2),
                "tokens": token_data,
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting portfolio status: {e}")
            return {"error": str(e)}
    
    def print_portfolio_summary(self):
        """Print detailed portfolio summary"""
        holdings = self.get_current_holdings()
        if not holdings:
            print("❌ No portfolio data found")
            return
        
        total_value = sum(hold['value'] for hold in holdings.values())
        allocations = self.calculate_allocations(holdings)
        
        print("\n📊 PORTFOLIO SUMMARY")
        print("=" * 60)
        print(f"{'Token':<15} {'Chain':<12} {'Amount':<12} {'Price':<8} {'Value':<12} {'Allocation':<12}")
        print("-" * 60)
        
        for key, hold in holdings.items():
            symbol = hold['symbol']
            chain = hold['chain']
            amount = hold['amount']
            price = hold['price']
            value = hold['value']
            allocation = allocations.get(symbol, 0)
            
            print(f"{symbol:<15} {chain:<12} {amount:<12.2f} ${price:<7.2f} ${value:<11.2f} {allocation:<11.2f}%")
        
        print("-" * 60)
        print(f"{'TOTAL':<15} {'':<12} {'':<12} {'':<8} ${total_value:<11.2f} {'100.00':<12}%")
        print("=" * 60)
    
    def rebalance_portfolio(self):
        """Simple rebalancing method for aggressive strategy"""
        try:
            logger.info("Starting portfolio rebalancing...")
            
            # Get current holdings
            holdings = self.get_current_holdings()
            if not holdings:
                logger.warning("No holdings found for rebalancing")
                return
            
            # Calculate current portfolio value
            total_value = sum(hold['value'] for hold in holdings.values())
            logger.info(f"Portfolio value: ${total_value:,.2f}")
            
            # Calculate current allocations
            current_allocations = {}
            for key, hold in holdings.items():
                symbol = hold['symbol']
                value = hold['value']
                allocation = value / total_value if total_value > 0 else 0
                current_allocations[symbol] = allocation
            
            logger.info(f"Current allocations: {current_allocations}")
            
            # Execute rebalancing orders
            orders = self.get_rebalancing_orders(holdings)
            if orders:
                logger.info(f"Executing {len(orders)} rebalancing orders...")
                self.execute_rebalancing(orders)
            else:
                logger.info("No rebalancing needed")
                
        except Exception as e:
            logger.error(f"Rebalancing failed: {e}")

if __name__ == "__main__":
    manager = PortfolioManager()
    
    # Test connection
    if manager.client.health_check():
        print("✅ Connected to Recall API")
        
        # Run initial rebalancing
        manager.run_rebalancing()
        
        # Start scheduled rebalancing
        # manager.run_scheduled_rebalancing()
    else:
        print("❌ Failed to connect to Recall API")
        print("Please check your API key and network connection")
