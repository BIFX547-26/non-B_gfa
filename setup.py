from setuptools import setup, find_packages, Extension
import os
import sys

# Read long description from README
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# C extensions for motif detection (optional for now - will be built separately)
# We'll use ctypes to load compiled shared libraries instead of building extensions here
# This keeps the setup simpler and more cross-platform compatible

setup(
    name="nonb-dna",
    version="1.0.0",
    author="NCI-Frederick/Frederick National Lab",
    description="Python package for detecting non-B DNA forming motifs in genomic sequences",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://nonb-abcc.ncifcrf.gov/apps/site/default",
    packages=find_packages(exclude=["tests", "tests.*", "docs"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
    ],
    python_requires=">=3.8",
    install_requires=[
        "biopython>=1.79",
        "numpy>=1.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=3.0",
            "black>=22.0",
            "flake8>=4.0",
        ],
        "docs": [
            "sphinx>=4.0",
            "sphinx-rtd-theme>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "nonb-dna=nonb_dna.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "nonb_dna": ["*.so", "*.dll", "*.dylib"],
    },
    zip_safe=False,
)
