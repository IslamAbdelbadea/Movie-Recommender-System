from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

AUTHOR_NAME = "ISLAM ABDELBADIE"
SRC_REPO = "src"
LIST_OF_REQUIREMENTS = ['streamlit']

setup(
    name=SRC_REPO,
    version="0.0.1",
    author=AUTHOR_NAME,
    author_email="islam12.4@outlook.com",
    description="A simple python package to make a simple Streamlit web app for movies recommendation.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    package=[SRC_REPO],
    python_requires=">=3.7",
    install_requires=LIST_OF_REQUIREMENTS,
)
