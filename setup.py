"""Setup script for the jimmi_bot package."""

from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = fh.read().splitlines()

setup(
    name="jimmi-bot",
    version="0.2.0",
    author="Leon Gajtner",
    author_email="l.gajtner@gmail.com",
    description="Ein schneller, lokaler KI-Chat-Bot zur Lösung von Office-Problemen.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/wac0ku/jimmi_bot",  # Platzhalter
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "jimmi_bot = jimmi_bot.cli:app",
        ],
        "jimmi_bot.commands": [],
        "jimmi_bot.tools": [],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
