#!/bin/bash
# Package building script

set -e

echo "Building CCPM release package..."

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info

# Run tests first
echo "Running tests..."
./scripts/run_tests.sh

# Build source distribution and wheel
echo "Building distribution packages..."
python -m build

echo "Build complete! Packages available in dist/"
echo "To upload to PyPI: twine upload dist/*"