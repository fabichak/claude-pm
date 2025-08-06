#!/bin/bash
# Code formatting and linting script

set -e

echo "Formatting code with Black..."
black ccpm tests --line-length 100

echo "Running Ruff linting..."
ruff check ccpm tests --fix

echo "Code formatting complete!"