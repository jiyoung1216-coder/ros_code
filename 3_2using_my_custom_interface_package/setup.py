#setup.py
from setuptools import find_packages, setup

package_name = 'using_my_custom_interface_package'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
         'console_scripts': [
        'my_msg_publisher = using_my_custom_interface_package.my_msg_publisher:main',
        'my_msg_subscriber = using_my_custom_interface_package.my_msg_subscriber:main',
        'service_server_test = using_my_custom_interface_package.service_server_test:main',
        'service_client_test = using_my_custom_interface_package.service_client_test:main',
        'step_count_publisher = using_my_custom_interface_package.step_count_publisher:main',
        'string_service_server = using_my_custom_interface_package.string_service_server:main',
        'string_service_client = using_my_custom_interface_package.string_service_client:main',
        'action_server= using_my_custom_interface_package.action_server:main',
        'action_client = using_my_custom_interface_package.action_client:main',
        'calculator_action_server = using_my_custom_interface_package.calculator_action_server:main',
        'calculator_action_client = using_my_custom_interface_package.calculator_action_client:main',
    ],
    },
)
