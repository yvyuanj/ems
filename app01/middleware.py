# ============================================================
# 导入模块
# ============================================================
from django.utils.deprecation import MiddlewareMixin         # Django中间件基类
from django.shortcuts import redirect                        # 重定向
from django.urls import reverse                              # URL反向解析
from app01 import models                                     # 导入模型


# ============================================================
# 登录校验中间件 + RBAC权限控制
# ============================================================
class AuthMiddleware(MiddlewareMixin):
    """登录校验 + 权限控制中间件"""

    # 白名单：不需要登录就能访问的URL
    WHITE_LIST = ["/login/", "/image/code/"]

    def process_request(self, request):
        # ---- 第0步：白名单放行 ----
        if request.path_info in self.WHITE_LIST:
            return

        # ---- 第1步：检查是否登录 ----
        info_dict = request.session.get("info")
        if not info_dict:
            return redirect("/login/")

        # ---- 第2步：获取当前登录用户对象 ----
        admin_id = info_dict.get("id")
        admin_object = models.Admin.objects.filter(id=admin_id).first()
        if not admin_object:
            request.session.clear()
            return redirect("/login/")

        # 把用户对象挂到request上，后续视图直接用
        request.admin_object = admin_object

        # ---- 第3步：获取用户所有角色和权限 ----
        # 预加载角色和权限，避免后续N+1查询
        admin_object = models.Admin.objects.prefetch_related("roles__permissions").get(id=admin_id)
        request.admin_object = admin_object

        # 收集用户所有权限URL（去重），存到 request 上，供后续可能的「按 URL 放行」使用
        # 说明：当前拦截的主依据是下面的「角色类型」判断，
        # 权限 URL 集合作为兜底/扩展手段保留（若某个角色只开放了白名单 URL，可在此处做成白名单放行）
        permission_urls = set()
        for role in admin_object.roles.all():
            for perm in role.permissions.all():
                if perm.url:
                    permission_urls.add(perm.url)
        request.permission_urls = permission_urls

        # ---- 第4步：判断角色类型 ----
        role_names = [role.title for role in admin_object.roles.all()]
        request.is_super_admin = "超级管理员" in role_names
        request.is_dept_admin = "部门管理员" in role_names
        request.is_employee = "普通员工" in role_names

        # ---- 第5步：权限校验 ----
        # 超级管理员放行所有
        if request.is_super_admin:
            return

        current_url = request.path_info

        # 部门管理员和普通员工都不能访问管理员管理页面
        if current_url.startswith("/admin/"):
            return redirect("/notice/list/")

        # 如果是普通员工，只能访问只读页面
        if request.is_employee:
            # 普通员工不能新增/编辑/删除任何数据，但可以查看列表
            forbidden_prefixes = [
                "/task/ajax",
                "/depart/add",
                "/user/add",
                "/attendance/add",
                "/salary/add",
                "/notice/add",
            ]
            # 还要拦截编辑和删除（带数字ID的）
            import re
            if re.match(r'^/user/\d+/(edit|delete)/', current_url):
                return redirect("/notice/list/")
            if re.match(r'^/depart/\d+/(edit|delete)/', current_url):
                return redirect("/notice/list/")

            for prefix in forbidden_prefixes:
                if current_url.startswith(prefix):
                    return redirect("/notice/list/")

        return
