#!/usr/bin/env python3
"""Setup script for Claude Code Prompt Manager."""

from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements/base.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="ccpm",
    version="1.0.0",
    author="CCPM Team",
    author_email="ccpm@example.com",
    description="Claude Code Prompt Manager - CLI tool for managing Claude Code prompts with WhatsApp notifications",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ccpm/claude-prompt-manager",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "ccpm=ccpm.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)