from setuptools import find_packages, setup


setup(
    name="ai-doc-processing-system",
    version="0.1.0",
    description="Production-grade AI-powered document processing platform",
    packages=find_packages(exclude=("tests", "examples")),
    include_package_data=True,
    install_requires=[],
    python_requires=">=3.9",
)


