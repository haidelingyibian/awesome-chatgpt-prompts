"""Setup script for LFA Reader"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="lfa-reader",
    version="1.0.0",
    author="LFA Reader Development Team",
    description="胶体金层析检测图片判读软件",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/lfa-reader",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "opencv-python>=4.8.0",
        "numpy>=1.24.0",
        "scikit-image>=0.21.0",
        "Pillow>=10.0.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "pydantic>=2.0.0",
        "python-multipart>=0.0.6",
        "pyyaml>=6.0",
        "scipy>=1.11.0",
        "matplotlib>=3.7.0",
    ],
    entry_points={
        "console_scripts": [
            "lfa-reader=lfa_reader.cli.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "lfa_reader": ["config.yaml"],
    },
)
