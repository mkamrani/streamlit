from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
import httpx
import jwt
from jwt.exceptions import InvalidTokenError
import json
from typing import Optional, Dict, Any
import asyncio
from functools import lru_cache
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Protected API",
    description="FastAPI application secured with Ory Hydra OIDC tokens",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],  # Streamlit origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security scheme
security = HTTPBearer()

# Configuration
HYDRA_BASE_URL = "http://127.0.0.1:4444"
HYDRA_ADMIN_URL = "http://127.0.0.1:4445"
JWKS_URL = f"{HYDRA_BASE_URL}/.well-known/jwks.json"
INTROSPECT_URL = f"{HYDRA_ADMIN_URL}/admin/oauth2/introspect"

# Cache for JWKS keys (refresh every 5 minutes)
@lru_cache(maxsize=1)
def get_jwks_cache_key():
    return asyncio.get_event_loop().time() // 300  # 5-minute buckets

async def get_jwks() -> Dict[str, Any]:
    """Fetch JWKS from Hydra"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(JWKS_URL, timeout=10.0)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        logger.error(f"Failed to fetch JWKS: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch signing keys"
        )

async def introspect_token(token: str) -> Dict[str, Any]:
    """Introspect token with Hydra (for opaque tokens)"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                INTROSPECT_URL,
                data={"token": token},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    except Exception as e:
        logger.error(f"Token introspection failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token validation failed"
        )

class User:
    def __init__(self, sub: str, email: str, roles: list = None):
        self.sub = sub
        self.email = email
        self.roles = roles or []
        self.is_admin = "admin" in [role.lower() for role in self.roles] or "administrator" in [role.lower() for role in self.roles]

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """
    Validate JWT token and extract user information
    Supports both JWT tokens and opaque tokens via introspection
    """
    token = credentials.credentials
    
    try:
        # First, try to decode as JWT (though Hydra uses opaque tokens by default)
        try:
            # Get JWKS for JWT validation
            jwks_data = await get_jwks()
            # For demonstration, we'll primarily use introspection since Hydra uses opaque tokens
            raise jwt.InvalidTokenError("Using introspection for opaque tokens")
            
        except jwt.InvalidTokenError:
            # Use introspection for opaque tokens (Hydra's default)
            introspection_result = await introspect_token(token)
            
            if not introspection_result.get("active", False):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired token"
                )
            
            # Extract user information from introspection
            sub = introspection_result.get("sub", "")
            email = introspection_result.get("email", "")
            
            # Map email to roles (same logic as Streamlit app)
            roles = []
            if email == "admin@example.com":
                roles = ["Administrator"]
            elif email in ["user@example.com", "test@example.com"]:
                roles = ["User"]
            
            return User(sub=sub, email=email, roles=roles)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

def require_admin(user: User = Depends(get_current_user)) -> User:
    """Dependency that requires admin role"""
    if not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )
    return user

# Public endpoints
@app.get("/")
async def root():
    """Public endpoint - no authentication required"""
    return {
        "message": "Welcome to the Protected API",
        "status": "running",
        "auth_required": "Use Bearer token in Authorization header for protected endpoints"
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "protected-api"}

# Protected endpoints
@app.get("/protected")
async def protected_endpoint(user: User = Depends(get_current_user)):
    """Basic protected endpoint - requires valid token"""
    return {
        "message": "You have successfully accessed a protected endpoint!",
        "user": {
            "email": user.email,
            "roles": user.roles,
            "is_admin": user.is_admin
        }
    }

@app.get("/user/profile")
async def get_user_profile(user: User = Depends(get_current_user)):
    """Get current user's profile"""
    return {
        "profile": {
            "subject": user.sub,
            "email": user.email,
            "roles": user.roles,
            "permissions": {
                "can_access_admin": user.is_admin,
                "can_view_profile": True,
                "can_access_user_data": True
            }
        }
    }

@app.get("/data/users")
async def list_users(user: User = Depends(get_current_user)):
    """Get user data - available to all authenticated users"""
    sample_data = [
        {"id": 1, "name": "John Doe", "department": "Engineering"},
        {"id": 2, "name": "Jane Smith", "department": "Marketing"},
        {"id": 3, "name": "Bob Johnson", "department": "Sales"}
    ]
    
    return {
        "users": sample_data,
        "accessed_by": user.email,
        "user_role": user.roles
    }

# Admin-only endpoints
@app.get("/admin/dashboard")
async def admin_dashboard(admin_user: User = Depends(require_admin)):
    """Admin-only dashboard endpoint"""
    return {
        "message": "Welcome to the admin dashboard!",
        "admin": admin_user.email,
        "system_stats": {
            "active_users": 125,
            "total_requests": 1547,
            "system_health": "excellent"
        },
        "admin_actions": [
            "view_all_users",
            "manage_permissions",
            "system_configuration",
            "audit_logs"
        ]
    }

@app.post("/admin/users/{user_id}/permissions")
async def update_user_permissions(
    user_id: int,
    permissions: Dict[str, bool],
    admin_user: User = Depends(require_admin)
):
    """Admin-only endpoint to update user permissions"""
    return {
        "message": f"Permissions updated for user {user_id}",
        "updated_by": admin_user.email,
        "new_permissions": permissions,
        "timestamp": "2024-01-15T10:30:00Z"
    }

@app.delete("/admin/users/{user_id}")
async def delete_user(user_id: int, admin_user: User = Depends(require_admin)):
    """Admin-only endpoint to delete users"""
    return {
        "message": f"User {user_id} has been deleted",
        "deleted_by": admin_user.email,
        "timestamp": "2024-01-15T10:30:00Z"
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "type": "authentication_error" if exc.status_code in [401, 403] else "http_error"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 