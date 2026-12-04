"""
ems/__init__.py —— 包初始化文件

Django 默认用 MySQLdb 这个驱动连接 MySQL，但它在 Windows 上安装很麻烦。
这里把 PyMySQL 伪装成 MySQLdb，Django 就会像用 MySQLdb 一样用 PyMySQL 去连库。
"""

import pymysql

# 打上「我就是 MySQLdb」的补丁；这一行必须在项目启动最早期执行，否则连接时会报错
pymysql.install_as_MySQLdb()
