import os
import requests
import json
import time
from typing import Dict, List, Optional, Any
from decimal import Decimal, ROUND_DOWN
import logging

class RecallClient:
    """Recall Network Trading API Client"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        # Use config if no parameters provided
        if api_key is None or base_url is None:
            from env_config import RECALL_API_KEY, RECALL_API_URL
            self.api_key = api_key or RECALL_API_KEY
            self.base_url = base_url or RECALL_API_URL
        else:
            self.api_key = api_key
            self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        
        # Token mappings - Using actual portfolio addresses
        self.TOKEN_MAP = {
            # Existing tokens
            "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # Ethereum USDC
            "USDbC": "0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA",  # Base USDC
            "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # Wrapped ETH (Ethereum)
            "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",  # Wrapped BTC (Ethereum)
            "SOL": "So11111111111111111111111111111111111111112",   # Solana SOL
            
            # New tokens - Ethereum mainnet
            "MASA": "0x944824290CC12F31ae18Df512b8F34E36b5b9Ca0",   # Masa Token
            "ELX": "0x9048c33c7bae0bbe9ad702b17b4453a83900d154",    # Elixir Token
            "YBR": "0x4674a4f24c5f63d53f22490fb3a08eaaad739ff8",    # YIELD Token
            "SYNT": "0x0f2d719407fdbeff09d87557abb7232601fd9f29",   # Synthetix Token
            "AIXCB": "0x2e9a6df78e42a30712c10a9dc4b1c86586f1e8ca", # AIXCB Token
            "EMP": "0x3b96d491f067912d18563d56858ba7d6ec67a6fa",    # Empyreal Token
            "BONK": "0x1151cb3d861920e07a38e03eead12c32178533f4",   # Bonk Token (Ethereum)
            "XEN": "0x06450dee7fd2fb8e39061434babcfc05599a6fb8",    # XEN Token
            "GMX": "0xfc5a1a6eb076a2c7ad06ed22c90d7e710e35ad0a",    # GMX Token
        }
        
        self.DECIMALS = {
            # Existing tokens
            "USDC": 6,
            "USDbC": 6,
            "WETH": 18,
            "WBTC": 8,
            "SOL": 9,
            
            # New tokens - Standard ERC20 decimals
            "MASA": 18,
            "ELX": 18,
            "YBR": 18,
            "SYNT": 18,
            "AIXCB": 18,
            "EMP": 18,
            "BONK": 5,   # Bonk has 5 decimals
            "XEN": 18,
            "GMX": 18,
        }
        
        self.logger = logging.getLogger(__name__)
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make HTTP request to Recall API with rate limiting and retry logic"""
        url = f"{self.base_url}/api{endpoint}"
        
        # Rate limiting: 30 requests/minute for balance/portfolio checks
        if "/agent/balances" in endpoint:
            time.sleep(2)  # 2 second delay for balance checks
        
        max_retries = 3
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                if method.upper() == "GET":
                    response = self.session.get(url, timeout=180)  # Increased timeout
                elif method.upper() == "POST":
                    response = self.session.post(url, json=data, timeout=180)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Rate limit hit
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.warning(f"Rate limit hit, waiting {wait_time}s before retry {attempt + 1}/{max_retries}")
                    time.sleep(wait_time)
                    continue
                else:
                    self.logger.error(f"HTTP error: {e}")
                    raise
                    
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)
                    self.logger.warning(f"Request failed, retrying in {wait_time}s: {e}")
                    time.sleep(wait_time)
                    continue
                else:
                    self.logger.error(f"API request failed after {max_retries} attempts: {e}")
                    raise
        
        raise Exception(f"Failed after {max_retries} retry attempts")
    
    def get_agent_profile(self) -> Dict:
        """Get authenticated agent profile"""
        return self._make_request("GET", "/agent/profile")
    
    def get_portfolio(self) -> Dict:
        """Get agent portfolio balances"""
        return self._make_request("GET", "/agent/balances")
    
    def get_trade_history(self) -> Dict:
        """Get agent trade history"""
        return self._make_request("GET", "/agent/trades")
    
    def get_token_price(self, token_address: str, chain: str = "evm", specific_chain: str = "eth") -> Dict:
        """Get current token price"""
        params = {
            "token": token_address,
            "chain": chain,
            "specificChain": specific_chain
        }
        url = f"{self.base_url}/api/price"
        response = self.session.get(url, params=params, timeout=60)
        response.raise_for_status()
        return response.json()
    
    def get_trade_quote(self, from_token: str, to_token: str, amount: str, 
                       from_chain: str = "evm", to_chain: str = "evm",
                       from_specific_chain: str = "eth", to_specific_chain: str = "eth") -> Dict:
        """Get trade quote"""
        params = {
            "fromToken": from_token,
            "toToken": to_token,
            "amount": amount,
            "fromChain": from_chain,
            "toChain": to_chain,
            "fromSpecificChain": from_specific_chain,
            "toSpecificChain": to_specific_chain
        }
        url = f"{self.base_url}/api/trade/quote"
        response = self.session.get(url, params=params, timeout=60)
        response.raise_for_status()
        return response.json()
    
    def execute_trade(self, from_token: str, to_token: str, amount: str, 
                     reason: str = "Portfolio rebalancing",
                     slippage_tolerance: str = "0.5",
                     from_chain: str = "evm", to_chain: str = "evm",
                     from_specific_chain: str = "eth", to_specific_chain: str = "eth") -> Dict:
        """Execute a trade"""
        trade_data = {
            "fromToken": from_token,
            "toToken": to_token,
            "amount": amount,
            "reason": reason,
            "slippageTolerance": slippage_tolerance,
            "fromChain": from_chain,
            "toChain": to_chain,
            "fromSpecificChain": from_specific_chain,
            "toSpecificChain": to_specific_chain
        }
        
        # Production API uses direct URL for trade execution
        url = f"{self.base_url}/api/trade/execute"
        
        try:
            response = self.session.post(url, json=trade_data, timeout=60)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 403:
                error_data = response.json()
                if "No active competition" in error_data.get("error", ""):
                    self.logger.warning("No active competition - trade execution not available")
                    return {"success": False, "error": "No active competition", "message": "Yarışma henüz başlamadı"}
                else:
                    self.logger.error(f"Authentication error: {error_data}")
                    return {"success": False, "error": "Authentication failed"}
            elif response.status_code == 400:
                try:
                    error_data = response.json()
                    self.logger.error(f"Bad request error: {error_data}")
                    return {"success": False, "error": "Bad request", "details": error_data}
                except:
                    self.logger.error(f"Bad request error: {response.text}")
                    return {"success": False, "error": "Bad request", "details": response.text}
            else:
                self.logger.error(f"Trade execution failed: {e}")
                return {"success": False, "error": str(e)}
        except Exception as e:
            self.logger.error(f"Trade execution exception: {e}")
            return {"success": False, "error": str(e)}
    
    def get_competition_status(self) -> Dict:
        """Get current competition status"""
        return self._make_request("GET", "/competitions/status")
    
    def get_leaderboard(self, competition_id: Optional[str] = None) -> Dict:
        """Get competition leaderboard"""
        try:
            params = {}
            if competition_id:
                params["competitionId"] = competition_id
            
            url = f"{self.base_url}/api/competitions/leaderboard"
            response = self.session.get(url, params=params, timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self.logger.warning(f"Leaderboard endpoint not available: {e}")
            return {"entries": [], "message": "Leaderboard not available"}
    
    def get_competition_rules(self) -> Dict:
        """Get competition rules"""
        return self._make_request("GET", "/competitions/rules")
    
    def to_base_units(self, amount_float: float, decimals: int) -> str:
        """Convert human units to integer string that Recall expects"""
        scaled = Decimal(str(amount_float)) * (10 ** decimals)
        return str(int(scaled.quantize(Decimal("1"), rounding=ROUND_DOWN)))
    
    def health_check(self) -> bool:
        """Check if API is accessible"""
        try:
            self.get_agent_profile()
            return True
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
