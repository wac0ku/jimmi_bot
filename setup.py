from setuptools import setup, find_packages

setup(
    name="jimmi_bot",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        'click',
        'ollama',
        'openpyxl',
        'python-docx',
        'pypdf2',
        'rich',
        'typer',
        'typer-plugins',
    ],
    entry_points={
        'console_scripts': [
            'jimmi_bot = jimmi_bot.cli:app',
        ],
        'jimmi_bot.commands': [],
        'jimmi_bot.tools': [],
    },
    author="Your Name",
    author_email="your.email@example.com",
    description="Ein lokaler KI-Chat-Bot zur Lösung von Office-Problemen.",
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url="https://github.com/your-username/jimmi_bot", # Platzhalter
    license="MIT",
)