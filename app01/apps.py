"""
app01/apps.py —— 应用的元信息配置

Django 3.2 之后每个 app 都建议用 AppConfig 类声明应用名和主键类型，
settings.py 里注册 'app01.apps.App01Config' 就是加载这个类。
"""

from django.apps import AppConfig


class App01Config(AppConfig):
    """app01 应用的配置类"""

    # 新建模型时默认使用的主键类型（BigAutoField = bigint 自增）
    default_auto_field = 'django.db.models.BigAutoField'
    # 应用名：必须是 Python 包名，Django 靠它去导入 models、views、templates
    name = 'app01'
