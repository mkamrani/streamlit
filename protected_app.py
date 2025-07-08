import streamlit as st
import pandas as pd
from datetime import datetime
import random
import time

# Configure the page
st.set_page_config(
    page_title="Marvin Chat - AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
        border: 1px solid #ddd;
        border-radius: 10px;
        background-color: #f8f9fa;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
        color: #000000;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        color: #000000;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
        color: #000000;
    }
    .system-message {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        font-style: italic;
        color: #000000;
    }
</style>
""", unsafe_allow_html=True)

def get_user_role(email):
    """Determine user role based on email"""
    if "admin" in email.lower():
        return "Administrator"
    else:
        return "User"

def show_login_page():
    """Display the login page with OIDC authentication"""
    st.markdown('<div class="main-header">🤖 Marvin AI Chat</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        
        st.markdown("### Marvin Test App")
        st.markdown("**AI Chat Assistant with Role-Based Access**")
        
        st.markdown("---")
        st.markdown("""
        **Demo Credentials & Access:**
        
        🔑 **Administrator** (Full Access):
        - `admin@company.com` / `admin123`
        - Access: Chat + Admin Panel + Usage Analytics
        
        👤 **User** (Chat Access):
        - `user@company.com` / `user123`
        - Access: Chat interface only
        
        *Any email/password combination works in demo mode*
        """)
        
        st.markdown("---")
        
        if st.button("Login with SSO", type="primary", use_container_width=True):
            st.login()
        
        st.markdown('</div>', unsafe_allow_html=True)

def simulate_ai_response(message):
    """Simulate AI responses based on the user message"""
    responses = [
        f"I understand you're asking about '{message}'. Let me help you with that.",
        f"That's an interesting question about '{message}'. Here's what I think...",
        f"Based on your message about '{message}', I can provide some insights.",
        f"Great question! Regarding '{message}', here's my analysis...",
        f"I'd be happy to help with '{message}'. Let me break this down for you."
    ]
    
    # Simulate some processing time
    time.sleep(1)
    
    return random.choice(responses)

def show_chat_interface():
    """Display the main chat interface"""
    st.markdown("## 🤖 Chat with Marvin AI")
    
    # Initialize chat history in session state
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm Marvin, your AI assistant. How can I help you today?"}
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f'<div class="chat-message user-message"><strong>You:</strong> {message["content"]}</div>', unsafe_allow_html=True)
        elif message["role"] == "assistant":
            st.markdown(f'<div class="chat-message assistant-message"><strong>Marvin:</strong> {message["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-message system-message">{message["content"]}</div>', unsafe_allow_html=True)
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Generate and add AI response
        with st.spinner("Marvin is thinking..."):
            response = simulate_ai_response(prompt)
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Rerun to display new messages
        st.rerun()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", help="Clear all messages"):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm Marvin, your AI assistant. How can I help you today?"}
        ]
        st.rerun()

def show_admin_panel():
    """Display admin panel for administrators"""
    st.markdown("## ⚙️ Admin Panel")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Usage Statistics")
        st.metric("Total Messages Today", "127")
        st.metric("Active Users", "23")
        st.metric("AI Response Time", "1.2s")
    
    with col2:
        st.markdown("### 🔧 System Controls")
        if st.button("🔄 Restart AI Service"):
            st.success("AI service restarted successfully!")
        
        if st.button("📋 Export Chat Logs"):
            st.info("Chat logs exported to admin@company.com")
        
        if st.button("🧹 Clear All Chats"):
            st.warning("This will clear all user chat histories!")
    
    st.markdown("### 📈 Recent Activity")
    activity_data = pd.DataFrame({
        'Time': ['14:32', '14:28', '14:25', '14:20', '14:15'],
        'User': ['user@company.com', 'admin@company.com', 'user@company.com', 'test@company.com', 'user@company.com'],
        'Action': ['Sent message', 'Exported logs', 'Started chat', 'Sent message', 'Cleared chat']
    })
    st.dataframe(activity_data, use_container_width=True)

def show_dashboard():
    """Display the main protected dashboard"""
    
    st.sidebar.markdown("### 🤖 Navigation")
    
    # Get user info and role
    user_email = st.user.email if hasattr(st.user, 'email') else "unknown@example.com"
    user_role = get_user_role(user_email)
    
    # Show role-based navigation
    if user_role == "Administrator":
        pages = ["💬 Chat", "⚙️ Admin Panel"]
    else:
        pages = ["💬 Chat"]
    
    page = st.sidebar.selectbox("Choose a page:", pages)
    
    # User info sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 👤 User Info")
    st.sidebar.write(f"**Email:** {user_email}")
    st.sidebar.write(f"**Role:** {user_role}")
    
    # Logout button
    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Logout"):
        st.logout()
    
    # Main content area
    if page == "💬 Chat":
        show_chat_interface()
    elif page == "⚙️ Admin Panel":
        if user_role == "Administrator":
            show_admin_panel()
        else:
            st.error("⚠️ Access Denied: Administrator privileges required")
            st.info("Please contact your administrator for access to this feature.")

def main():
    """Main application logic"""
    # Check if user is authenticated
    try:
        # If st.user exists and is not None, user is logged in
        if st.user and hasattr(st.user, 'email'):
            show_dashboard()
        else:
            show_login_page()
    except AttributeError:
        # st.user doesn't exist, show login page
        show_login_page()

if __name__ == "__main__":
    main() 