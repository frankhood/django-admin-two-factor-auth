import os

from setuptools import find_packages, setup

with open(os.path.join(os.path.dirname(__file__), 'README.md')) as readme:
    README = readme.read()

os.chdir(os.path.normpath(os.path.join(os.path.abspath(__file__), os.pardir)))

setup(
    name='django-admin-two-factor',
    version='1.0.0rc1',
    zip_safe=False,
    packages=find_packages(exclude=['tests', 'tests.*']),
    include_package_data=True,
    description='Django Admin Two Factor Authentication',
    long_description=README,
    long_description_content_type="text/markdown",
    url='https://github.com/imankarimi/django-admin-two-factor-auth',
    author='Iman Karimi',
    author_email='imankarimi.mail@gmail.com',
    license='MIT License',
    classifiers=[
        'Environment :: Web Environment',
        'Framework :: Django',
        'Framework :: Django :: 4.2',
        'Framework :: Django :: 5.2',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Environment :: Web Environment',
        'Topic :: Software Development',
    ],
    python_requires='>=3.10',
    install_requires=[
        'Django>=4.2,<6',
        'pyotp>=2.8,<2.12',
        'qrcode',
        'Pillow',
    ],
)
