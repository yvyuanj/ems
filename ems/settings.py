"""
ems/settings.py —— 项目全局配置（Django 启动时加载的唯一配置入口）

改这里就能影响整个项目：装哪些应用、挂哪些中间件、连哪个数据库、日志写到哪里。
"""

from pathlib import Path

# BASE_DIR = 项目根目录（本文件在 ems/ 下，所以 parent.parent 再往上一层）
# 后面所有相对路径（static、media、logs）都以它为基准，换电脑不用改路径
BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# 基础配置
# ============================================================
# SECRET_KEY：用于签名 session、CSRF token 等，泄露等于登录态可被伪造
# 开发阶段是 django-insecure- 开头的自动生成值；上线应改为环境变量读取
SECRET_KEY = 'django-insecure-)#dlkvy#&0eq23_+6=2hztl^ic%z0yk4(tb-&@2#x%h35vvky7'

# DEBUG=True：报错时把异常栈、SQL、配置全部打印到页面上，方便调试
# 上线前必须改成 False（否则源码和数据库信息会暴露给访问者）
DEBUG = True

# ALLOWED_HOSTS：允许用哪些域名/IP 访问本服务
# 开发时填 ['*'] 表示不限，方便用 127.0.0.1、局域网 IP 甚至手机访问
ALLOWED_HOSTS = ['*']


# ============================================================
# 注册应用
# ============================================================
INSTALLED_APPS = [
    'django.contrib.admin',          # 自带后台
    'django.contrib.auth',           # 认证体系（本项目自己写登录，但迁移表需要它）
    'django.contrib.contenttypes',   # 权限、模型元数据的基础
    'django.contrib.sessions',       # 会话（request.session 能用就是因为装了它）
    'django.contrib.messages',       # 一次性消息提示
    'django.contrib.staticfiles',    # 静态文件管理（模板里 {% static %} 依赖它）
    'app01.apps.App01Config',        # 自己的业务应用
]


# ============================================================
# 中间件（按顺序「进栈」，请求从上到下走，响应从下往上回）
# ============================================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # SessionMiddleware 必须排在自定义中间件之前，
    # 否则 AuthMiddleware 里 request.session 还没初始化，会报 AttributeError
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',         # CSRF 防护：表单必须带 csrf_token
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'app01.middleware.AuthMiddleware',                   # 项目自定义：登录校验 + RBAC 权限控制
]

# 根路由表位置：请求先到这里分发
ROOT_URLCONF = 'ems.urls'


# ============================================================
# 模板配置
# ============================================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],                     # 额外模板目录（本项目在文件末尾追加了根目录 templates/）
        'APP_DIRS': True,               # 自动去每个 app 的 templates/ 下找模板
        'OPTIONS': {
            'context_processors': [     # 模板里能直接用 request / user / messages 就靠它们注入
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# WSGI 入口：交给 uWSGI / gunicorn 等部署工具时用
WSGI_APPLICATION = 'ems.wsgi.application'


# ============================================================
# 数据库：MySQL
# ============================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',   # 使用 MySQL 驱动（连接由 PyMySQL 伪装实现）
        'NAME': 'ems2',                         # 库名，必须先手工建好空库
        'USER': 'root',
        'PASSWORD': 'Root@123456',              # 注意：明文写在配置文件里，提交 Git 前应改为环境变量
        'HOST': '127.0.0.1',                    # MySQL 所在机器
        'PORT': '3306',
        # OPTIONS：连接建立时执行的初始化命令
        # STRICT_TRANS_TABLES 让 MySQL 严格模式生效（字段超长、非法值直接报错而不是静默截断）
        # connect_timeout 限制连接超时，避免数据库没开时页面一直卡住
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'connect_timeout': 5,
        },
    }
}


# ============================================================
# 密码校验规则（Django 内置的弱密码/相似度校验，仅 django.contrib.auth 使用）
# ============================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ============================================================
# 国际化
# ============================================================
LANGUAGE_CODE = 'zh-hans'          # 界面语言：简体中文
TIME_ZONE = 'Asia/Shanghai'        # 服务器时区：东八区

USE_I18N = True                    # 开启翻译
# USE_TZ=False：数据库里存「本地时间（朴素时间）」，模板显示不需要再做时区转换
# 设为 True 则数据库存 UTC，页面显示时再转成本地时间，容易和 datetime.now() 混用出错
USE_TZ = False


# ============================================================
# 静态文件与媒体文件
# ============================================================
STATIC_URL = 'static/'             # 浏览器访问静态资源的前缀：/static/js/xxx.js
STATICFILES_DIRS = [
    BASE_DIR / 'static',           # 项目根目录下的 static/（自己写的 css/js）
]

# 媒体文件：用户上传的文件（如头像），和静态资源不是一回事
MEDIA_URL = '/media/'              # 访问前缀：/media/avatar/xxx.png
MEDIA_ROOT = BASE_DIR / 'media'    # 真实落盘目录

# 让 Django 也能在项目根目录的 templates/ 下找模板（app 内 templates 之外再补一个位置）
TEMPLATES[0]['DIRS'] = [BASE_DIR / 'templates']


# 主键类型：Django 3.2 之后默认用 bigint 自增主键
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ============================================================
# T13 安全加固配置
# ============================================================
# 这些响应头都是「告诉浏览器别乱猜、别乱执行」
SECURE_CONTENT_TYPE_NOSNIFF = True       # 禁止浏览器猜测 MIME 类型（防上传伪装文件被当脚本执行）
SECURE_BROWSER_XSS_FILTER = True         # 开启浏览器 XSS 过滤（老浏览器生效）
X_FRAME_OPTIONS = 'DENY'                 # 禁止被其他站点用 iframe 嵌套（防点击劫持）

# Session 安全
SESSION_COOKIE_HTTPONLY = True           # 禁止 JS 读取 session cookie，降低 XSS 窃取登录态的风险
SESSION_COOKIE_AGE = 3600 * 8            # 会话有效期 8 小时（单位：秒）


# ============================================================
# T13 分级日志配置
# ============================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,           # 不关闭 Django 已有的 logger
    'formatters': {
        # style='{' 表示格式串用 {asctime} 这种花括号占位符
        'default': {'format': '[{asctime}] {levelname} {module}: {message}', 'style': '{'},
    },
    'handlers': {
        # 控制台：INFO 及以上全部打印，开发时直接看终端
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'default',
        },
        # 文件：只记录 WARNING 及以上，避免日志文件被日常 INFO 刷爆
        # RotatingFileHandler 按大小切分：单文件 10MB，最多保留 5 个备份
        'file': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 5,
            'formatter': 'default',
        },
    },
    'loggers': {
        'django': {                              # 框架自身日志
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,                   # 继续向上传递给父 logger
        },
        'app01': {                               # 业务代码日志：logger = logging.getLogger('app01')
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# 启动时确保 logs 目录存在，否则 RotatingFileHandler 找不到路径会直接报错
import os
os.makedirs(BASE_DIR / 'logs', exist_ok=True)
