#!/bin/bash
# Test runner with coverage

set -e

echo "Running CCPM tests with coverage..."

# Run pytest with coverage
pytest --cov=ccpm --cov-report=term-missing --cov-report=html --cov-branch

# Run type checking
echo "Running type checking..."
mypy ccpm

# Run security scanning
echo "Running security scan..."
bandit -r ccpm

echo "Test run complete! Coverage report available in htmlcov/index.html"