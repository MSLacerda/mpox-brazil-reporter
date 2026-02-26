.PHONY: help install-base install-dev install-prod run run-cron test docker-build docker-run

help: ## Show this help
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@findstr /R /C:"^[a-zA-Z_-]*:.*?## .*$$" $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install-base: ## Install base dependencies
	pip install -r requirements/base.txt

install-dev: ## Install development dependencies
	pip install -r requirements/dev.txt

install-prod: ## Install production dependencies
	pip install -r requirements/prod.txt

run: ## Run the FastAPI server natively
	uvicorn src.main:app --reload

run-cron: ## Run the cron scheduler script
	python scripts/scheduler.py

test: ## Run tests (if configured)
	pytest

docker-build: ## Build the docker image
	docker build -t mpox-brazil-reporter .

docker-run: ## Run the docker image
	docker run -p 8000:8000 -d mpox-brazil-reporter
