#!/usr/bin/env python3
"""
Test client for the Protected FastAPI application
Demonstrates how to interact with the secured API endpoints
"""

import httpx
import json
import sys
from typing import Optional

class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.client = httpx.Client(timeout=10.0)
    
    def set_token(self, token: str):
        """Set the authentication token"""
        self.token = token
        self.client.headers["Authorization"] = f"Bearer {token}"
    
    def get_headers(self):
        """Get headers with authentication if token is set"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def test_public_endpoints(self):
        """Test public endpoints that don't require authentication"""
        print("🌐 Testing Public Endpoints")
        print("-" * 40)
        
        # Test root endpoint
        try:
            response = self.client.get(f"{self.base_url}/")
            print(f"✅ GET /: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Message: {data.get('message', 'N/A')}")
        except Exception as e:
            print(f"❌ GET /: Error - {e}")
        
        # Test health endpoint
        try:
            response = self.client.get(f"{self.base_url}/health")
            print(f"✅ GET /health: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Status: {data.get('status', 'N/A')}")
        except Exception as e:
            print(f"❌ GET /health: Error - {e}")
        
        print()
    
    def test_protected_endpoints(self):
        """Test endpoints that require authentication"""
        if not self.token:
            print("❌ No token set. Cannot test protected endpoints.")
            return
        
        print("🔒 Testing Protected Endpoints")
        print("-" * 40)
        
        endpoints = [
            ("/protected", "GET"),
            ("/user/profile", "GET"),
            ("/data/users", "GET")
        ]
        
        for endpoint, method in endpoints:
            try:
                if method == "GET":
                    response = self.client.get(f"{self.base_url}{endpoint}")
                    print(f"✅ {method} {endpoint}: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        # Print relevant info based on endpoint
                        if endpoint == "/protected":
                            user = data.get("user", {})
                            print(f"   User: {user.get('email', 'N/A')} ({user.get('roles', [])})")
                        elif endpoint == "/user/profile":
                            profile = data.get("profile", {})
                            print(f"   Email: {profile.get('email', 'N/A')}")
                            print(f"   Roles: {profile.get('roles', [])}")
                        elif endpoint == "/data/users":
                            users = data.get("users", [])
                            print(f"   Found {len(users)} users")
                    elif response.status_code == 401:
                        print(f"   ❌ Unauthorized - Invalid token")
                    elif response.status_code == 403:
                        print(f"   ❌ Forbidden - Insufficient permissions")
                        
            except Exception as e:
                print(f"❌ {method} {endpoint}: Error - {e}")
        
        print()
    
    def test_admin_endpoints(self):
        """Test admin-only endpoints"""
        if not self.token:
            print("❌ No token set. Cannot test admin endpoints.")
            return
        
        print("👑 Testing Admin Endpoints")
        print("-" * 40)
        
        # Test admin dashboard
        try:
            response = self.client.get(f"{self.base_url}/admin/dashboard")
            print(f"✅ GET /admin/dashboard: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                stats = data.get("system_stats", {})
                print(f"   Active Users: {stats.get('active_users', 'N/A')}")
                print(f"   System Health: {stats.get('system_health', 'N/A')}")
            elif response.status_code == 403:
                print(f"   ❌ Forbidden - Admin role required")
            elif response.status_code == 401:
                print(f"   ❌ Unauthorized - Invalid token")
                
        except Exception as e:
            print(f"❌ GET /admin/dashboard: Error - {e}")
        
        # Test admin user permissions update
        try:
            test_permissions = {
                "read": True,
                "write": False,
                "admin": False
            }
            response = self.client.post(
                f"{self.base_url}/admin/users/123/permissions",
                json=test_permissions
            )
            print(f"✅ POST /admin/users/123/permissions: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   Updated by: {data.get('updated_by', 'N/A')}")
            elif response.status_code == 403:
                print(f"   ❌ Forbidden - Admin role required")
                
        except Exception as e:
            print(f"❌ POST /admin/users/123/permissions: Error - {e}")
        
        print()
    
    def run_full_test(self):
        """Run all tests"""
        print("🧪 FastAPI Protected Endpoints Test")
        print("=" * 50)
        print()
        
        # Test public endpoints first
        self.test_public_endpoints()
        
        if self.token:
            # Test protected endpoints
            self.test_protected_endpoints()
            
            # Test admin endpoints
            self.test_admin_endpoints()
        else:
            print("ℹ️  To test protected endpoints, set a token with:")
            print("   client.set_token('your-access-token-here')")
            print()
            print("💡 Get a token by:")
            print("   1. Login to Streamlit app and check browser dev tools")
            print("   2. Use OAuth2 Authorization Code flow manually")
            print("   3. Use client credentials flow for machine clients")

def main():
    """Main function to run the test client"""
    client = APIClient()
    
    # Check for token in command line arguments
    if len(sys.argv) > 1:
        token = sys.argv[1]
        client.set_token(token)
        print(f"🔑 Using provided token: {token[:20]}...")
        print()
    
    client.run_full_test()

if __name__ == "__main__":
    main() 