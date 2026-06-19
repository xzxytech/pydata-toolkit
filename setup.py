"""Setup configuration for pydata-toolkit."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="pydata-toolkit",
    version="1.0.0",
    author="xzxytech",
    description="Lightweight Python toolkit for data analysis, cleaning, and visualization",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/xzxytech/pydata-toolkit",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pandas>=1.5.0",
        "numpy>=1.21.0",
        "matplotlib>=3.5.0",
        "openpyxl>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "pydata=pydata_toolkit.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
    keywords="data analysis pandas cleaning visualization toolkit",
)
