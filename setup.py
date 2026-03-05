from setuptools import setup, find_packages


setup(
    name="router_snoop",
    version="1.2.1",
    description='Django server for router logsnooping data display',
    author='Tom Pavel',
    author_email='pavel@alum.mit.edu',
    packages=find_packages(),
    #packages=find_packages(where='.', include='pihole'),
    py_modules=["manage", "pihole"],
    #scripts=["manage.py"],
    # data_files=[
    #     ('rrd_view', ['init-data.json', 'test_data.json']),
    # ],
    package_data={
        '': ['*/*/*.html', '*/*/*.css', 'static/favicon.*']
    },
    install_requires=['django >= 4.0'],

    # This would catch .json file if they were under the pkgs
    #include_package_data=True,

    # Use this when pkgs are under a src tree:
    #package_data={"": ["src"]},
)
