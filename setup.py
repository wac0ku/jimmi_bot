
from setuptools import setup, find_packages

setup(
    name="jimmi_bot",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "ollama",
        "openpyxl",
        "python-docx",
        "pypdf",
        "rich",
        "typer",
        "typer-plugins",
    ],
    entry_points={
        "console_scripts": [
            "jimmi=jimmi_bot.cli:app",
        ],
        "jimmi_bot.commands": [
            # Plugins for commands can be registered here
        ],
        "jimmi_bot.tools": [
            # Plugins for tools can be registered here
        ],
    },
    author="Gemini",
    author_email="no-reply@google.com",
    description="A local, GDPR-compliant CLI chatbot for solving office tasks.",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/jimmi_bot", # Replace with your repo URL
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.10',
)
