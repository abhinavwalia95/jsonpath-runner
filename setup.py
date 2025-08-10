import os
from setuptools import setup, find_namespace_packages

setup(
    name="jsonpath-runner",
    version="1.0.0",
    author="Abhinav Walia",
    description="A Python library for running JSONPath-based workflows compatible with AWS Step Functions",
    long_description_content_type="text/markdown",
    url="https://github.com/abhinavwalia95/jsonpath-runner",
    project_urls={
        "Bug Tracker": "https://github.com/abhinavwalia95/jsonpath-runner/issues",
        "Documentation": "https://github.com/abhinavwalia95/jsonpath-runner#readme",
        "Source Code": "https://github.com/abhinavwalia95/jsonpath-runner",
    },
    packages=find_namespace_packages(include=["jsonpath_runner", "jsonpath_runner.*"]),
    package_data={
        "jsonpath_runner.schemas": ["*.json"],
    },
    include_package_data=True,
    python_requires=">=3.7",
    install_requires=[
        "jsonpath-ng>=1.5.0",
        "jsonschema>=3.2.0",
        "python-dateutil>=2.8.0",
        "typing-extensions>=4.0.0; python_version<'3.8'",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.0.0",
            "black>=22.0.0",
            "isort>=5.0.0",
            "flake8>=3.9.0",
            "mypy>=0.900",
            "tox>=3.24.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "jsonpath-runner=jsonpath_runner.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
        "Typing :: Typed",
    ],
    keywords="jsonpath, workflow, state-machine, aws-step-functions",
)