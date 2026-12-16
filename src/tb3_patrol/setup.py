from setuptools import find_packages, setup

package_name = 'tb3_patrol'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', ['config/stations.json']),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@example.com',
    description='TurtleBot3 patrol and fake robot server for DevOps practice',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'patrol = tb3_patrol.patrol:main',
            'fake_robot = tb3_patrol.fake_robot:main',
            'status_node = tb3_patrol.status_node:main',
        ],
    },
)
