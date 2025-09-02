.PHONY: help up down status clients api-start api-stop api-status api-test token dev-all dev-stop

help: ## Show available commands
	@echo "🔧 Ory Hydra OIDC Server + FastAPI"
	@echo ""
	@echo "Core commands:"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo ""
	@echo "🚀 Quick start: make dev-all"

up: ## Start Hydra services
	@docker-compose up -d
	@sleep 8
	@echo "✅ Hydra services started at:"
	@echo "  Hydra:  http://127.0.0.1:4444"
	@echo "  Admin:  http://127.0.0.1:4445" 
	@echo "  UI:     http://127.0.0.1:3000"

down: ## Stop Hydra services
	@docker-compose down
	@echo "✅ Hydra services stopped"

status: ## Check service health
	@docker-compose ps
	@echo ""
	@curl -s http://127.0.0.1:4444/.well-known/openid-configuration > /dev/null && echo "✅ Hydra: Healthy" || echo "❌ Hydra: Not ready"
	@curl -s http://127.0.0.1:8000/health > /dev/null && echo "✅ API: Healthy" || echo "❌ API: Not ready"

clients: ## Create OAuth2 clients
	@chmod +x scripts/create-clients.sh && ./scripts/create-clients.sh

api-start: ## Start FastAPI server
	@echo "🚀 Starting FastAPI server..."
	@mkdir -p ../logs
	@cd ../api && nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../logs/api.log 2>&1 & echo $$! > ../logs/api.pid
	@sleep 2
	@if curl -s http://127.0.0.1:8000/health > /dev/null; then \
		echo "✅ FastAPI started at http://127.0.0.1:8000"; \
		echo "📚 API Docs: http://127.0.0.1:8000/docs"; \
	else \
		echo "❌ FastAPI failed to start"; \
	fi

api-stop: ## Stop FastAPI server
	@if [ -f ../logs/api.pid ]; then \
		PID=$$(cat ../logs/api.pid); \
		if kill -0 $$PID 2>/dev/null; then \
			kill $$PID && echo "✅ FastAPI stopped"; \
		else \
			echo "❌ FastAPI process not found"; \
		fi; \
		rm -f ../logs/api.pid; \
	else \
		echo "❌ FastAPI PID file not found"; \
	fi

api-status: ## Check FastAPI status
	@if [ -f ../logs/api.pid ]; then \
		PID=$$(cat ../logs/api.pid); \
		if kill -0 $$PID 2>/dev/null; then \
			echo "✅ FastAPI running (PID: $$PID)"; \
			curl -s http://127.0.0.1:8000/health | python3 -m json.tool 2>/dev/null || echo "API not responding"; \
		else \
			echo "❌ FastAPI not running"; \
		fi; \
	else \
		echo "❌ FastAPI not started"; \
	fi

api-test: ## Test FastAPI endpoints
	@echo "🧪 Testing FastAPI endpoints..."
	@cd ../api && python3 test_client.py

token: ## Get access token for API testing
	@echo "🔑 Getting access token..."
	@curl -s -X POST http://127.0.0.1:4444/oauth2/token \
		-H "Authorization: Basic bWFjaGluZS1jbGllbnQ6bWFjaGluZS1zZWNyZXQ=" \
		-d 'grant_type=client_credentials&scope=read write' > /tmp/token_response.json
	@if [ -s /tmp/token_response.json ]; then \
		TOKEN=$$(cat /tmp/token_response.json | jq -r '.access_token' 2>/dev/null); \
		if [ -n "$$TOKEN" ] && [ "$$TOKEN" != "null" ]; then \
			echo "✅ Token: $$TOKEN"; \
			echo ""; \
			echo "💡 Usage examples:"; \
			echo "  export TOKEN=$$TOKEN"; \
			echo "  curl -H \"Authorization: Bearer \$$TOKEN\" http://127.0.0.1:8000/protected"; \
			echo "  curl -H \"Authorization: Bearer \$$TOKEN\" http://127.0.0.1:8000/user/profile"; \
			echo "  cd ../api && python3 test_client.py \$$TOKEN"; \
		else \
			echo "❌ Invalid token response:"; \
			cat /tmp/token_response.json; \
		fi; \
	else \
		echo "❌ Failed to get token. Is Hydra running?"; \
		echo "💡 Try: make status"; \
	fi
	@rm -f /tmp/token_response.json

dev-all: ## Start everything (Hydra + API)
	@echo "🚀 Starting complete development environment..."
	@mkdir -p ../logs
	@make up
	@make clients
	@make api-start
	@echo ""
	@echo "🎉 Development environment ready!"
	@echo "  Hydra:     http://127.0.0.1:4444"
	@echo "  API:       http://127.0.0.1:8000"
	@echo "  API Docs:  http://127.0.0.1:8000/docs"

dev-stop: ## Stop everything
	@echo "🛑 Stopping development environment..."
	@make api-stop
	@make down
	@echo "✅ Development environment stopped"