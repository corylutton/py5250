""" Setup """
import re
import setuptools

with open("py5250lib/__init__.py", "rt", encoding="utf8") as f:
    version = re.search(r'__version__ = "(.*?)"', f.read(), re.M).group(1)

with open("README.md", "rt", encoding="utf8") as f:
    long_description = f.read()

setuptools.setup(
    name="py5250lib",
    version=version,
    author="Cory Lutton",
    author_email="cory.lutton@gmail.com",
    description="A headless interface to a 5250 server",
    long_description=long_description,
    long_description_content_type="text/x-markdown",
    url="https://github.com/corylutton/py5250lib",
    packages=setuptools.find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.2",
)
