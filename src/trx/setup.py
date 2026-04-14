from setuptools import find_packages, setup
from glob import glob

package_name = 'trx'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # ('share/' + package_name + '/msg', glob('msg/*.msg')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='suyash',
    maintainer_email='suyash14cs@gmail.com',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'controller_mapper = trx.controller_mapper:main',
            'Tx = trx.Tx:main',
            'Rx = trx.Rx:main',
        ],
    },
)
