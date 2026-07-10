import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'turtlesim_supervisory_agent'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    ],
    install_requires=['setuptools', 'websockets'],
    zip_safe=True,
    maintainer='henrique_pancotti',
    maintainer_email='henrique.pancotti@hotmail.com',
    description='Simple ROS2 package to simulate a mobile robot and send telemetry data to the supervisory backend.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'agent = turtlesim_supervisory_agent.main:main',
        ],
    },
)
