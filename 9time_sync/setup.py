from setuptools import find_packages, setup
import glob
import os

package_name = 'time_sync'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/time_sync.launch.py']),
        ('share/' + package_name + '/param', ['param/current_parameter.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kym',
    maintainer_email='kym@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'publisher1 = time_sync.publisher1:main',
            'publisher2 = time_sync.publisher2:main',
            'publisher1_parameter = time_sync.publisher1_parameter:main',
            'publisher2_parameter = time_sync.publisher2_parameter:main',
            'time_sync_subscriber = time_sync.time_sync_subscriber:main',
            'parameter_change = time_sync.parameter_change:main',
        ],
    },
)

