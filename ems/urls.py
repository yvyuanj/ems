"""
ems/urls.py —— 全局路由表（URL 分发中心）

Django 的请求流程：浏览器 URL → 本文件匹配到某条规则 → 调用对应的视图函数 → 视图返回响应。
所以「加一个功能」通常要做两件事：在 views 里写函数，在这里登记一条 URL。
"""

# ============================================================
# 导入模块
# ============================================================
from django.contrib import admin as django_admin        # Django 自带的 admin 后台（起别名，避免和 app01 的 admin 视图重名）
from django.urls import path, re_path                   # path 精确匹配；re_path 支持正则
from django.views.generic import RedirectView           # 通用重定向视图（本文件暂未使用）
from django.conf import settings                        # 取 MEDIA_ROOT 等配置
from django.views.static import serve                   # 开发环境下提供静态/媒体文件下载
from app01.views import depart, user                    # 部门、员工视图模块
from app01.views import admin as admin_view             # 管理员视图（起别名避免和上面的 django.admin 冲突）
from app01.views import account                         # 登录 / 注销 / 首页跳转
from app01.views import code as code_view               # 图片验证码（code 是 Python 内置模块名，起别名防止遮蔽）
from app01.views import task                            # AJAX 任务
from app01.views import attendance                      # 考勤
from app01.views import salary                          # 薪资
from app01.views import notice                          # 公告
from app01.views import dashboard                       # ECharts 数据可视化接口
from app01.views import ai as ai_view                    # AI 智能对话助手


urlpatterns = [
    # ---- Django 自带后台（一般只给开发者用，业务后台是下面自己写的 admin） ----
    path('django-admin/', django_admin.site.urls),

    # ---- 媒体文件（头像上传后要能被浏览器访问到） ----
    # re_path 用正则捕获任意子路径；serve 负责按 MEDIA_ROOT 去找真实文件
    # 说明：这种方式只在开发阶段够用，上线应由 Nginx 等专门服务静态资源
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),

    # 根路径 - 根据角色跳转不同首页（真正的判断逻辑在 account.index 里）
    re_path(r'^$', account.index),

    # ========================================================
    # T2 部门管理
    # ========================================================
    # 每条规则的 name= 是「反向解析」用的名字：模板里 {% url 'depart_edit' nid %} 就能生成 URL，
    # 以后改路径只改这一行，模板不用动
    path('depart/list/', depart.depart_list, name='depart_list'),          # 列表
    path('depart/add/', depart.depart_add, name='depart_add'),             # 新增（GET 出表单，POST 保存）
    # <int:nid> 是路径转换器：把 URL 里的这一段转成 int，并以关键字参数 nid 传给视图
    path('depart/<int:nid>/edit/', depart.depart_edit, name='depart_edit'),      # 编辑
    path('depart/<int:nid>/delete/', depart.depart_delete, name='depart_delete'),  # 删除

    # ========================================================
    # T3 员工管理
    # ========================================================
    path('user/list/', user.user_list, name='user_list'),
    path('user/add/', user.user_add, name='user_add'),
    path('user/<int:nid>/edit/', user.user_edit, name='user_edit'),
    path('user/<int:nid>/delete/', user.user_delete, name='user_delete'),

    # ========================================================
    # T5 管理员管理（整个模块都只允许超级管理员访问，靠视图上的装饰器控制）
    # ========================================================
    path('admin/list/', admin_view.admin_list, name='admin_list'),
    path('admin/add/', admin_view.admin_add, name='admin_add'),
    path('admin/<int:nid>/edit/', admin_view.admin_edit, name='admin_edit'),
    path('admin/<int:nid>/delete/', admin_view.admin_delete, name='admin_delete'),
    path('admin/<int:nid>/reset/pwd/', admin_view.admin_reset_pwd, name='admin_reset_pwd'),

    # ========================================================
    # T4 登录 / 注销
    # ========================================================
    path('login/', account.login, name='login'),
    path('logout/', account.logout, name='logout'),

    # 图片验证码（返回的是一张 PNG，不是网页）
    path('image/code/', code_view.check_code, name='image_code'),

    # ========================================================
    # T9 Ajax 学习：一个页面 + 一个返回 JSON 的接口
    # ========================================================
    path('task/list/', task.task_list, name='task_list'),
    path('task/ajax/', task.task_ajax, name='task_ajax'),

    # ========================================================
    # T6 考勤管理
    # ========================================================
    path('attendance/list/', attendance.attendance_list, name='attendance_list'),
    path('attendance/add/', attendance.attendance_add, name='attendance_add'),

    # ========================================================
    # T7 薪资管理
    # ========================================================
    path('salary/list/', salary.salary_list, name='salary_list'),
    path('salary/add/', salary.salary_add, name='salary_add'),

    # ========================================================
    # T8 公告管理
    # ========================================================
    path('notice/list/', notice.notice_list, name='notice_list'),
    path('notice/add/', notice.notice_add, name='notice_add'),

    # ========================================================
    # T10 数据统计可视化（页面 + 4 个 JSON 取数接口，前端 ECharts 通过 AJAX 调用）
    # ========================================================
    path('dashboard/', dashboard.dashboard, name='dashboard'),                          # 仪表盘页面
    path('dashboard/overview/', dashboard.overview, name='dashboard_overview'),         # 顶部数字卡片
    path('dashboard/department_data/', dashboard.department_data, name='dashboard_dept'),   # 部门人数饼图
    path('dashboard/salary_trend/', dashboard.salary_trend, name='dashboard_salary'),       # 薪资趋势折线图
    path('dashboard/attendance_stats/', dashboard.attendance_stats, name='dashboard_att'),  # 考勤状态统计

    # ========================================================
    # AI 智能对话助手（页面 + AJAX 对话接口）
    # ========================================================
    path('ai/page/', ai_view.ai_page, name='ai_page'),        # 对话助手页面
    path('ai/chat/', ai_view.ai_chat, name='ai_chat'),        # 对话回复接口
]
