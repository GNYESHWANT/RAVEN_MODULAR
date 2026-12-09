from glob import glob
from setuptools import setup

setup(name='bev_ultrasonic', version='0.1.0', packages=['bev_ultrasonic'],
      data_files=[('share/ament_index/resource_index/packages', ['resource/bev_ultrasonic']),
                  ('share/bev_ultrasonic', ['package.xml', 'README.md']),
                  ('share/bev_ultrasonic/launch', glob('launch/*.py')),
                  ('share/bev_ultrasonic/config', glob('config/*.yaml'))],
      install_requires=['setuptools'],
      entry_points={'console_scripts': ['bridge = bev_ultrasonic.bridge:main']})
