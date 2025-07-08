#!/bin/bash

set -e

echo "🔧 Creating OAuth2 clients..."

# Wait for Hydra to be ready
echo "⏳ Waiting for Hydra to be ready..."
while ! curl -s http://127.0.0.1:4445/health/ready > /dev/null; do
    sleep 2
done

echo "✅ Hydra is ready!"

# Create a client for authorization code flow
echo "📱 Creating Authorization Code Flow client..."
CLIENT_RESPONSE=$(curl -s -X POST \
  http://127.0.0.1:4445/admin/clients \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "test-client",
    "client_name": "Test Application",
    "grant_types": ["authorization_code", "refresh_token"],
    "redirect_uris": ["http://127.0.0.1:5555/callback"],
    "response_types": ["code", "id_token"],
    "scope": "openid profile email offline_access",
    "token_endpoint_auth_method": "none"
  }')

echo "✅ Authorization Code client created:"
echo "$CLIENT_RESPONSE" | jq .

# Create a client for client credentials flow
echo "🔧 Creating Client Credentials Flow client..."
CLIENT_CREDENTIALS_RESPONSE=$(curl -s -X POST \
  http://127.0.0.1:4445/admin/clients \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "machine-client",
    "client_secret": "machine-secret",
    "client_name": "Machine to Machine Client",
    "grant_types": ["client_credentials"],
    "scope": "read write"
  }')

echo "✅ Client Credentials client created:"
echo "$CLIENT_CREDENTIALS_RESPONSE" | jq .

# Create a client for Streamlit application
echo "🎯 Creating Streamlit Application client..."
STREAMLIT_RESPONSE=$(curl -s -X POST \
  http://127.0.0.1:4445/admin/clients \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "0a968aa3-ad5c-4523-947f-2c34455ce735",
    "client_secret": "streamlit-secret",
    "client_name": "Streamlit Application",
    "grant_types": ["authorization_code", "refresh_token"],
    "redirect_uris": ["http://localhost:8501/oauth2callback"],
    "response_types": ["code", "id_token"],
    "scope": "openid profile email offline_access",
    "token_endpoint_auth_method": "client_secret_basic"
  }')

echo "✅ Streamlit client created:"
echo "$STREAMLIT_RESPONSE" | jq .

echo ""
echo "🎉 Clients created successfully!"
echo ""
echo "Authorization Code Flow:"
echo "  Client ID: test-client"
echo "  Redirect URI: http://127.0.0.1:5555/callback"
echo "  Scopes: openid profile email offline_access"
echo ""
echo "Client Credentials Flow:"
echo "  Client ID: machine-client"
echo "  Client Secret: machine-secret"
echo "  Scopes: read write"
echo ""
echo "Streamlit Application:"
echo "  Client ID: 0a968aa3-ad5c-4523-947f-2c34455ce735"
echo "  Client Secret: streamlit-secret"
echo "  Redirect URI: http://localhost:8501/oauth2callback"
echo "  Scopes: openid profile email offline_access"
echo ""
echo "🌐 Access URLs:"
echo "  Hydra Public: http://127.0.0.1:4444"
echo "  Hydra Admin: http://127.0.0.1:4445"
echo "  Login/Consent UI: http://127.0.0.1:3000"
echo "  Authorization URL: http://127.0.0.1:4444/oauth2/auth?client_id=test-client&redirect_uri=http%3A%2F%2F127.0.0.1%3A5555%2Fcallback&response_type=code&scope=openid%20profile%20email&state=random-state"
