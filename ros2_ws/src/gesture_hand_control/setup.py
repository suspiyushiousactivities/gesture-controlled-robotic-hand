from setuptools import find_packages, setup

package_name = 'gesture_hand_control'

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
    maintainer='piyush88',
    maintainer_email='ippiyush818@gmail.com',
    description='UDP-based joint state receiver for the gesture-controlled robotic hand',
    license='UNLICENSED',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
	    'udp_receiver = gesture_hand_control.udp_receiver:main'
        ],
    },
)
