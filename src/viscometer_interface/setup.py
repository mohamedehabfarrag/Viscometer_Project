from setuptools import setup

import os
from glob import glob

package_name = 'viscometer_interface'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
    (
        'share/ament_index/resource_index/packages',
        ['resource/' + package_name]
    ),
    (
        'share/' + package_name,
        ['package.xml']
    ),
    (
        os.path.join('share', package_name, 'launch'),
        glob('launch/*.launch.py')
    ),
],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='Viscometer ROS 2 interface',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'serial_bridge = viscometer_interface.serial_bridge:main',
            'mock_arduino = viscometer_interface.mock_arduino:main',
        ],
    },
)