"""
Medical Imaging Dataset - Setup Script
=======================================

Project: Medical Imaging Dataset
Website: https://rskworld.in
Contact: help@rskworld.in, support@rskworld.in
Phone: +91 93305 39277
Founder: Molla Samser
Designer & Tester: Rima Khatun

Setup script for the Medical Imaging Dataset package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="medical-imaging-dataset",
    version="1.0.0",
    author="RSK World",
    author_email="help@rskworld.in",
    description="Medical image dataset with X-rays, CT scans, and MRI images with diagnostic labels",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://rskworld.in",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Education",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
        "Topic :: Scientific/Engineering :: Image Processing",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: MIT License",
    ],
    python_requires=">=3.7",
    install_requires=[
        "numpy>=1.21.0",
        "Pillow>=8.3.0",
        "opencv-python>=4.5.0",
        "pydicom>=2.2.0",
        "matplotlib>=3.4.0",
        "pandas>=1.3.0",
    ],
    keywords="medical imaging, xray, ct scan, mri, healthcare ai, image processing",
    project_urls={
        "Homepage": "https://rskworld.in",
        "Contact": "mailto:help@rskworld.in",
    },
)

