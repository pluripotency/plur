import inspect
import os
import re
import getpass
from plur.types import node_types

# for reference only
class Host:
    def __init__(self):
        self.hostname = 'test'                   # needed
        self.username = 'user'                   # needed
        self.password = 'password'               # option
        self.platform = 'almalinux10'            # needed
        self.waitprompt = r'user@test..+\$ '  # needed

class Node:
    def __init__(self, dictionary):
        self.__dict__ = dictionary

def is_platform_rhel(platform):
    return bool(re.search('centos|fedora|rhel|alma|rocky', platform))

def is_platform_systemd(platform):
    return not bool(re.search('centos6', platform))

def get_linux_waitprompt(_platform, hostname, username='root'):
    if username == 'root':
        return rf'root@{hostname}..+# '
    return rf'{username}@{hostname}..+\$ '

class SuNode:
    def __init__(self, current_node, username='root'):
        self.set_str_attr(current_node)
        self.username = username
        self.waitprompt = get_linux_waitprompt(current_node.platform, current_node.hostname, username)

    def set_str_attr(self, node):
        for k, v in [mem for mem in inspect.getmembers(node) if isinstance(mem[1], str)]:
            setattr(self, k, v)

class SshNode:
    def __init__(self, hostname, access_ip, username='worker', password='password', platform='almalinux9'):
        self.hostname = hostname
        self.access_ip = access_ip
        self.username = username
        self.password = password
        self.platform = platform
        self.waitprompt = get_linux_waitprompt(platform, hostname, username)

class Linux:
    def __init__(self, hostname, username='worker', password='password', platform='almalinux8'):
        self.hostname = hostname
        self.username = username
        self.password = password
        self.platform = platform
        self.waitprompt = get_linux_waitprompt(platform, hostname, username)

def create_linux_node(hostname, username='worker', password='password', platform='almalinux9', access_ip=None):
    if access_ip:
        node_dict = node_types.SSHConfig(hostname=hostname, username=username, password=password, platform=platform, access_ip=access_ip).model_dump()
    else:
        node_dict = node_types.BashConfig(hostname=hostname, username=username, password=password, platform=platform).model_dump()
    return Node(node_dict)

# def detect_platform():
#      from mini import misc
#     redhat_release_path = '/etc/redhat-release'
#     etc_issue_path = '/etc/issue'
#     platform = 'almalinux9'
#     if misc.is_file(redhat_release_path):
#         redhat_dist = misc.open_read(redhat_release_path)
#         if re.search('AlmaLinux release 10', redhat_dist):
#             platform = 'almalinux10'
#         elif re.search('AlmaLinux release 9', redhat_dist):
#             platform = 'almalinux9'
#         elif re.search('AlmaLinux release 8', redhat_dist):
#             platform = 'almalinux8'
#         elif re.search('CentOS Linux release 7', redhat_dist):
#             platform = 'centos7'
#         elif re.search('CentOS Linux release 6', redhat_dist):
#             platform = 'centos6'
#         else:
#             platform = 'almalinux9'
#     elif misc.is_file(etc_issue_path):
#         etc_issue = misc.open_read(etc_issue_path)
#         if re.search('Ubuntu 24.04', etc_issue):
#             platform = 'ubuntu noble'
#         elif re.search('Ubuntu 26.04', etc_issue):
#             platform = 'ubuntu resolute'
#         elif re.search('Ubuntu 22.04', etc_issue):
#             platform = 'ubuntu jammy'
#         elif re.search('Ubuntu', etc_issue):
#             platform = 'ubuntu'
#         elif re.search('Arch Linux', etc_issue):
#             platform = 'arch'
#     return platform

def detect_platform():
    import platform as lib_platform
    try:
        os_info = lib_platform.freedesktop_os_release()
        pretty_name = os_info.get("PRETTY_NAME", "Unknown Linux")
    except OSError:
        pretty_name = lib_platform.system()
    if re.search('AlmaLinux', pretty_name):
        if re.search('AlmaLinux 10', pretty_name):
            return 'almalinux10'
        elif re.search('AlmaLinux 9', pretty_name):
            return 'almalinux9'
        elif re.search('AlmaLinux 8', pretty_name):
            return 'almalinux8'
        return 'almalinux9'
    elif re.search('Ubuntu', pretty_name):
        if re.search('Ubuntu 26.04', pretty_name):
            return 'ubuntu resolute'
        elif re.search('Ubuntu 24.04', pretty_name):
            return 'ubuntu noble'
        elif re.search('Ubuntu 22.04', pretty_name):
            return 'ubuntu jammy'
        return 'ubuntu'
    elif re.search('Arch Linux', pretty_name):
        return 'arch'
    elif re.search('Fedora Linux', pretty_name):
        return 'fedora'

def create_me():
    hostname = os.uname()[1].split(".")[0]
    username = getpass.getuser()
    platform = detect_platform()
    return Node(node_types.BashConfig(hostname=hostname, username=username, password='', platform=platform).model_dump())

class Me:
    def __init__(self, platform=None):
        if not platform:
            platform = detect_platform()
        hostname = os.uname()[1].split(".")[0]
        username = getpass.getuser()
        self.hostname = hostname
        self.username = username
        self.password = ''
        self.platform = platform
        self.waitprompt = get_linux_waitprompt(platform, hostname, username)

class LeastMe:
    def __init__(self):
        self.hostname = os.uname()[1].split(".")[0]
        self.username = getpass.getuser()
        self.waitprompt = '[#$%] '
