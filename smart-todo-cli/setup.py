"""
setup.py
========
Package setup for Smart CLI To-Do Manager.
Allows installing the project as a package with: pip install -e .
"""

from setuptools import setup, find_packages

setup(
    name="smart-todo-cli",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A production-ready CLI To-Do Manager with priorities, categories, and JSON storage",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/YOUR_USERNAME/smart-todo-cli",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "colorama==0.4.6",
    ],
    entry_points={
        "console_scripts": [
            "todo=main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Topic :: Utilities",
    ],
)