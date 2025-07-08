.PHONY: up down status clients

up: ## Start all services
	@docker-compose up -d
	@sleep 8
	@echo "✅ Services started at:"
	@echo "  Hydra:  http://127.0.0.1:4444"
	@echo "  Admin:  http://127.0.0.1:4445" 
	@echo "  UI:     http://127.0.0.1:3000"

down: ## Stop all services
	@docker-compose down
	@echo "✅ Services stopped"

status: ## Check service health
	@docker-compose ps
	@echo ""
	@curl -s http://127.0.0.1:4444/.well-known/openid-configuration > /dev/null && echo "✅ Hydra: Healthy" || echo "❌ Hydra: Not ready"

clients: ## Create OAuth2 clients
	@chmod +x scripts/create-clients.sh && ./scripts/create-clients.sh