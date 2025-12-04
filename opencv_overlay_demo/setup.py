from setuptools import setup

package_name = 'opencv_overlay_demo'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/rviz', ['rviz/video_overlay.rviz']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@example.com',
    description='Video publisher and overlay text service example using OpenCV.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'video_overlay_publisher = opencv_overlay_demo.video_overlay_publisher:main',
            'overlay_text_client = opencv_overlay_demo.overlay_text_client:main',
        ],
    },
)
