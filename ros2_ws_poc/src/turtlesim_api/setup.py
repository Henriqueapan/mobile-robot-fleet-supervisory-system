from setuptools import find_packages, setup

package_name = 'turtlesim_api'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'fastapi', 'uvicorn'],
    zip_safe=True,
    maintainer='henrique_pancotti',
    maintainer_email='henrique.pancotti@hotmail.com',
    description='Turtlesim API',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'turtlesim_api = turtlesim_api.api:start',
        ],
    },
)
