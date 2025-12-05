from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="pyportscanner",
    version="1.0.0",
    author="alikesk222",
    author_email="",
    description="Hızlı, çok iş parçacıklı Python port tarayıcı",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/alikesk222/pyportscanner",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Security",
        "Topic :: System :: Networking",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    install_requires=[
        "colorama>=0.4.6",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "portscanner=port_scanner.cli:main",
            "pyportscanner=port_scanner.cli:main",
        ],
    },
    keywords="port scanner network security tcp",
    project_urls={
        "Bug Reports": "https://github.com/username/pyportscanner/issues",
        "Source": "https://github.com/username/pyportscanner",
    },
)
