"""Setup script for IPAS package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ipas",
    version="0.1.0",
    author="IPAS Team",
    description="Intelligent Pilot Advisory System - Multi-agent prototype with MATLAB integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/IPAS",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.11",
    install_requires=[
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "pydantic>=2.0.0",
        "rich>=13.0.0",
        "anthropic>=0.18.0",
        "openai>=1.0.0",
        "metar>=1.11.0",
        "python-dateutil>=2.8.2",
        "langchain>=0.1.0",
        "chromadb>=0.4.0",
        "sentence-transformers>=2.2.0",
        "faiss-cpu>=1.7.4",
        "sqlalchemy>=2.0.0",
        "alembic>=1.12.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "requests>=2.31.0",
        "aiohttp>=3.9.0",
    ],
    extras_require={
        "dev": [
            "ruff>=0.1.0",
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "mypy>=1.5.0",
            "ipython>=8.14.0",
            "jupyter>=1.0.0",
        ],
        "matlab": [
            "matlabengine",
        ],
    },
    entry_points={
        "console_scripts": [
            "ipas=src.cli:main",
        ],
    },
)
