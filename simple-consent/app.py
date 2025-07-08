#!/usr/bin/env python3
"""
Simple Login/Consent Provider for Ory Hydra
Accepts any username/password combination and always grants consent.
"""

from flask import Flask, request, render_template_string, redirect, jsonify
import requests
import os
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Hydra Admin URL
HYDRA_ADMIN_URL = os.environ.get('HYDRA_ADMIN_URL', 'http://hydra:4445')

# Simple HTML templates
LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Login - Ory Hydra Demo</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 400px; margin: 100px auto; padding: 20px; }
        .form-group { margin: 15px 0; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
        button { background: #007bff; color: white; padding: 12px 20px; border: none; border-radius: 4px; cursor: pointer; width: 100%; }
        button:hover { background: #0056b3; }
        .info { background: #e7f3ff; padding: 15px; border-radius: 4px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <h2>🔐 Ory Hydra Demo Login</h2>
    <div class="info">
        <strong>Demo Mode:</strong> Enter any username and password to login.
        <br><em>Admin: admin@company.com / admin123</em>
        <br><em>User: user@company.com / user123</em>
    </div>
    <form method="post">
        <div class="form-group">
            <label for="username">Email:</label>
            <input type="email" id="username" name="username" required placeholder="user@example.com">
        </div>
        <div class="form-group">
            <label for="password">Password:</label>
            <input type="password" id="password" name="password" required placeholder="any password">
        </div>
        <button type="submit">Login</button>
    </form>
</body>
</html>
"""

CONSENT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Consent - Ory Hydra Demo</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 500px; margin: 100px auto; padding: 20px; }
        .app-info { background: #f8f9fa; padding: 15px; border-radius: 4px; margin-bottom: 20px; }
        .scopes { margin: 15px 0; }
        .scope { background: #e7f3ff; padding: 8px; margin: 5px 0; border-radius: 4px; }
        .buttons { margin-top: 20px; }
        button { padding: 12px 20px; margin: 5px; border: none; border-radius: 4px; cursor: pointer; }
        .allow { background: #28a745; color: white; }
        .deny { background: #dc3545; color: white; }
    </style>
</head>
<body>
    <h2>🔐 Application Authorization</h2>
    <div class="app-info">
        <strong>{{ client_name or "Unknown Application" }}</strong> is requesting access to your account.
    </div>
    
    <h3>Requested Permissions:</h3>
    <div class="scopes">
        {% for scope in scopes %}
        <div class="scope">
            <strong>{{ scope }}</strong>
            {% if scope == 'openid' %}
            - Verify your identity
            {% elif scope == 'profile' %}
            - Access your profile information
            {% elif scope == 'email' %}
            - Access your email address
            {% else %}
            - {{ scope }} access
            {% endif %}
        </div>
        {% endfor %}
    </div>
    
    <div class="buttons">
        <form method="post" style="display: inline;">
            <input type="hidden" name="consent" value="allow">
            <button type="submit" class="allow">✅ Allow Access</button>
        </form>
        <form method="post" style="display: inline;">
            <input type="hidden" name="consent" value="deny">
            <button type="submit" class="deny">❌ Deny Access</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return "🔐 Simple Ory Hydra Login/Consent Provider - Ready!"

@app.route('/health')
def health():
    return jsonify({"status": "healthy"})

@app.route('/login', methods=['GET', 'POST'])
def login():
    login_challenge = request.args.get('login_challenge')
    
    if not login_challenge:
        return "Missing login_challenge parameter", 400
    
    if request.method == 'GET':
        # Show login form
        return render_template_string(LOGIN_TEMPLATE)
    
    # Process login form submission
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        return render_template_string(LOGIN_TEMPLATE + "<p style='color:red;'>Please fill in all fields.</p>")
    
    # Accept any username/password combination
    app.logger.info(f"Login attempt: {username}")
    
    # Accept the login request
    try:
        response = requests.put(
            f"{HYDRA_ADMIN_URL}/admin/oauth2/auth/requests/login/accept",
            params={'login_challenge': login_challenge},
            json={
                'subject': username,
                'remember': False,
                'remember_for': 0,
                'acr': '0'
            },
            timeout=10
        )
        
        if response.status_code == 200:
            redirect_to = response.json()['redirect_to']
            
            # Fix Streamlit compatibility: Remove problematic prompt parameter
            if 'prompt=select_account' in redirect_to:
                redirect_to = redirect_to.replace('prompt=select_account', 'prompt=login')
                app.logger.info(f"Fixed prompt parameter in redirect URL")
            
            app.logger.info(f"Login accepted, redirecting to: {redirect_to}")
            return redirect(redirect_to)
        else:
            app.logger.error(f"Failed to accept login: {response.status_code} {response.text}")
            return f"Login acceptance failed: {response.text}", 500
            
    except Exception as e:
        app.logger.error(f"Error accepting login: {str(e)}")
        return f"Error processing login: {str(e)}", 500

@app.route('/consent', methods=['GET', 'POST'])
def consent():
    consent_challenge = request.args.get('consent_challenge')
    
    if not consent_challenge:
        return "Missing consent_challenge parameter", 400
    
    if request.method == 'GET':
        # Get consent request information
        try:
            response = requests.get(
                f"{HYDRA_ADMIN_URL}/admin/oauth2/auth/requests/consent",
                params={'consent_challenge': consent_challenge},
                timeout=10
            )
            
            if response.status_code != 200:
                return f"Failed to get consent request: {response.text}", 500
                
            consent_request = response.json()
            
            return render_template_string(
                CONSENT_TEMPLATE,
                client_name=consent_request.get('client', {}).get('client_name', 'Unknown Application'),
                scopes=consent_request.get('requested_scope', [])
            )
            
        except Exception as e:
            app.logger.error(f"Error getting consent request: {str(e)}")
            return f"Error getting consent request: {str(e)}", 500
    
    # Process consent form submission
    consent_decision = request.form.get('consent')
    
    if consent_decision == 'allow':
        # Grant consent
        try:
            # Get the original consent request to know what scopes were requested
            response = requests.get(
                f"{HYDRA_ADMIN_URL}/admin/oauth2/auth/requests/consent",
                params={'consent_challenge': consent_challenge},
                timeout=10
            )
            
            if response.status_code != 200:
                return f"Failed to get consent request: {response.text}", 500
                
            consent_request = response.json()
            requested_scopes = consent_request.get('requested_scope', [])
            
            # Accept consent
            response = requests.put(
                f"{HYDRA_ADMIN_URL}/admin/oauth2/auth/requests/consent/accept",
                params={'consent_challenge': consent_challenge},
                json={
                    'grant_scope': requested_scopes,
                    'grant_access_token_audience': consent_request.get('requested_access_token_audience', []),
                    'session': {
                        'id_token': {
                            'email': consent_request.get('subject', 'user@example.com'),
                            'name': consent_request.get('subject', 'Demo User'),
                            'preferred_username': consent_request.get('subject', 'user')
                        }
                    }
                },
                timeout=10
            )
            
            if response.status_code == 200:
                redirect_to = response.json()['redirect_to']
                
                # Fix Streamlit compatibility: Remove problematic prompt parameter
                if 'prompt=select_account' in redirect_to:
                    redirect_to = redirect_to.replace('prompt=select_account', 'prompt=login')
                    app.logger.info(f"Fixed prompt parameter in consent redirect URL")
                
                app.logger.info(f"Consent accepted, redirecting to: {redirect_to}")
                return redirect(redirect_to)
            else:
                app.logger.error(f"Failed to accept consent: {response.status_code} {response.text}")
                return f"Consent acceptance failed: {response.text}", 500
                
        except Exception as e:
            app.logger.error(f"Error accepting consent: {str(e)}")
            return f"Error processing consent: {str(e)}", 500
    
    else:
        # Deny consent
        try:
            response = requests.put(
                f"{HYDRA_ADMIN_URL}/admin/oauth2/auth/requests/consent/reject",
                params={'consent_challenge': consent_challenge},
                json={
                    'error': 'access_denied',
                    'error_description': 'User denied access'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                redirect_to = response.json()['redirect_to']
                return redirect(redirect_to)
            else:
                return f"Consent rejection failed: {response.text}", 500
                
        except Exception as e:
            app.logger.error(f"Error rejecting consent: {str(e)}")
            return f"Error processing consent: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True) 