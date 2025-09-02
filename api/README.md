# Protected FastAPI Application

A FastAPI application secured with Ory Hydra OIDC tokens, featuring role-based access control and token introspection.

## 🚀 Quick Start

### Prerequisites
- Ory Hydra running (see main README.md)
- Python virtual environment activated
- Dependencies installed: `pip install -r requirements.txt`

### Start the API
```bash
# From the project root
cd api
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- **API**: http://127.0.0.1:8000
- **Interactive Docs**: http://127.0.0.1:8000/docs
- **OpenAPI Spec**: http://127.0.0.1:8000/openapi.json

## 🔐 Authentication

### Token Requirements
All protected endpoints require a valid Bearer token in the `Authorization` header:

```bash
Authorization: Bearer <your-access-token>
```

### Getting a Token
1. **Via Streamlit App**: Login to the Streamlit app and extract the token from the browser developer tools
2. **Manual OAuth Flow**: Use curl or Postman to perform the Authorization Code flow
3. **Client Credentials**: Use machine-to-machine client for backend services

### Test Users
Same as the Streamlit app:
- **Admin**: `admin@example.com` / `password` (Role: Administrator)
- **User**: `user@example.com` / `password` (Role: User)
- **Test User**: `test@example.com` / `password` (Role: User)

## 📋 API Endpoints

### Public Endpoints
- `GET /` - Welcome message (no auth required)
- `GET /health` - Health check (no auth required)
- `GET /docs` - Interactive API documentation

### Protected Endpoints (Requires Auth)
- `GET /protected` - Basic protected endpoint
- `GET /user/profile` - Current user's profile information
- `GET /data/users` - User data (available to all authenticated users)

### Admin-Only Endpoints (Requires Administrator Role)
- `GET /admin/dashboard` - Admin dashboard with system stats
- `POST /admin/users/{user_id}/permissions` - Update user permissions
- `DELETE /admin/users/{user_id}` - Delete user

## 🧪 Testing the API

### 1. Test Public Endpoints
```bash
# Health check
curl http://127.0.0.1:8000/health

# Welcome message
curl http://127.0.0.1:8000/
```

### 2. Get an Access Token
First, get a token using the Streamlit app or manual OAuth flow.

### 3. Test Protected Endpoints
```bash
# Replace YOUR_TOKEN with actual token
export TOKEN="YOUR_ACCESS_TOKEN_HERE"

# Test basic protected endpoint
curl -H "Authorization: Bearer $TOKEN" \
     http://127.0.0.1:8000/protected

# Get user profile
curl -H "Authorization: Bearer $TOKEN" \
     http://127.0.0.1:8000/user/profile

# Get users data
curl -H "Authorization: Bearer $TOKEN" \
     http://127.0.0.1:8000/data/users
```

### 4. Test Admin Endpoints (Admin User Only)
```bash
# Admin dashboard (requires admin@example.com token)
curl -H "Authorization: Bearer $TOKEN" \
     http://127.0.0.1:8000/admin/dashboard

# Update user permissions
curl -X POST \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"read": true, "write": false, "admin": false}' \
     http://127.0.0.1:8000/admin/users/123/permissions
```

## 🔍 How It Works

### Token Validation
1. **Bearer Token Extraction**: Extract token from Authorization header
2. **Token Introspection**: Validate token with Hydra's introspection endpoint
3. **User Mapping**: Map token claims to user object with roles
4. **Authorization**: Check user roles for endpoint access

### Role-Based Access Control
- **User Role**: Access to `/protected`, `/user/profile`, `/data/users`
- **Administrator Role**: Access to all endpoints including `/admin/*`

### Security Features
- ✅ **Token Introspection**: Validates tokens with Hydra
- ✅ **Role-Based Access**: Different access levels for users/admins
- ✅ **CORS Support**: Configured for Streamlit integration
- ✅ **Error Handling**: Proper HTTP status codes and error messages
- ✅ **Logging**: Request and error logging
- ✅ **Type Safety**: Full type hints with Pydantic models

### Architecture
```
Client Request
     ↓
FastAPI Middleware
     ↓
Bearer Token Extraction
     ↓
Hydra Token Introspection
     ↓ 
User Object Creation
     ↓
Role-Based Authorization
     ↓
Protected Endpoint
```

## 🛠️ Development

### Running in Development Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Environment Variables
The API automatically connects to:
- **Hydra Public**: `http://127.0.0.1:4444`
- **Hydra Admin**: `http://127.0.0.1:4445` (for introspection)

### Customization
- **Roles**: Modify role mapping in `get_current_user()` function
- **Endpoints**: Add new protected endpoints with appropriate dependencies
- **Token Validation**: Extend validation logic as needed

## 🔗 Integration with Streamlit

The API is designed to work seamlessly with the Streamlit app:

1. **Same Authentication**: Uses the same Hydra OIDC provider
2. **Same Users**: Recognizes the same test users and roles
3. **CORS Enabled**: Allows requests from Streamlit origin
4. **Token Compatibility**: Accepts tokens issued for the Streamlit client

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Ory Hydra Documentation](https://www.ory.sh/docs/hydra/)
- [OAuth 2.0 Token Introspection](https://tools.ietf.org/html/rfc7662)
- [OpenID Connect Specification](https://openid.net/connect/) 