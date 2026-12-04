#!/usr/bin/env python
"""
manage.py —— Django 命令行管理工具

常用命令：
    python manage.py runserver          启动开发服务器
    python manage.py makemigrations     根据 models.py 生成迁移文件
    python manage.py migrate            把迁移真正应用到数据库（建表/改表）
    python manage.py createsuperuser    创建后台超级用户
    python manage.py test               运行单元测试
"""
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    # 告诉 Django 用哪份配置文件（后面的命令才知道连哪个库、装了哪些 app）
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ems.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # 没装 Django 或虚拟环境没激活时给出明确提示，而不是抛一堆看不懂的栈
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    # 把命令行参数（runserver / migrate ...）交给 Django 去执行
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
