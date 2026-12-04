from django.shortcuts import render, redirect
from app01 import models
from app01.forms import UserModelForm, UserEditModelForm


def user_list(request):
    """用户列表 - 根据权限过滤，按入职时间倒序，支持筛选搜索"""
    # select_related 优化：一次性查出关联的depart，避免N+1查询
    queryset = models.UserInfo.objects.select_related('depart').all().order_by('-create_time')

    # ---- 筛选条件 ----
    search_name = request.GET.get("name", "")
    search_depart = request.GET.get("depart", "")
    search_gender = request.GET.get("gender", "")

    if search_name:
        queryset = queryset.filter(name__icontains=search_name)
    if search_depart:
        queryset = queryset.filter(depart_id=search_depart)
    if search_gender:
        queryset = queryset.filter(gender=search_gender)

    # 部门管理员：只能看自己部门的员工
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if request.admin_object.depart:
            queryset = queryset.filter(depart=request.admin_object.depart)

    # 普通员工：只能看自己的档案
    if hasattr(request, 'is_employee') and request.is_employee:
        if request.admin_object.employee:
            queryset = queryset.filter(id=request.admin_object.employee.id)
        else:
            queryset = queryset.none()

    # ---- 统计数据（基于筛选前的全量数据） ----
    all_emps = models.UserInfo.objects.all()
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if request.admin_object.depart:
            all_emps = all_emps.filter(depart=request.admin_object.depart)
    if hasattr(request, 'is_employee') and request.is_employee:
        if request.admin_object.employee:
            all_emps = all_emps.filter(id=request.admin_object.employee.id)
        else:
            all_emps = all_emps.none()

    male_count = all_emps.filter(gender=1).count()
    female_count = all_emps.filter(gender=2).count()

    context = {
        "queryset": queryset,
        "male_count": male_count,
        "female_count": female_count,
        "total_count": all_emps.count(),
        "depart_list": models.Department.objects.all(),
        "search_name": search_name,
        "search_depart": search_depart,
        "search_gender": search_gender,
    }
    return render(request, "user_list.html", context)


def user_add(request):
    """新建用户（ModelForm）"""
    if hasattr(request, 'is_employee') and request.is_employee:
        return redirect("/notice/list/")

    if request.method == "GET":
        form = UserModelForm()
        return render(request, "user_add.html", {"form": form})

    form = UserModelForm(data=request.POST)
    if form.is_valid():
        form.save()
        return redirect("/user/list/")
    return render(request, "user_add.html", {"form": form})


def user_edit(request, nid):
    """编辑用户"""
    row_object = models.UserInfo.objects.filter(id=nid).first()
    if not row_object:
        return redirect("/user/list/")

    # 普通员工不能编辑
    if hasattr(request, 'is_employee') and request.is_employee:
        return redirect("/user/list/")

    # 部门管理员只能编辑本部门员工
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if request.admin_object.depart and row_object.depart != request.admin_object.depart:
            return redirect("/user/list/")

    if request.method == "GET":
        form = UserEditModelForm(instance=row_object)
        return render(request, "user_edit.html", {"form": form})

    form = UserEditModelForm(data=request.POST, instance=row_object)
    if form.is_valid():
        form.save()
        return redirect("/user/list/")
    return render(request, "user_edit.html", {"form": form})


def user_delete(request, nid):
    """删除用户"""
    # 普通员工不能删除
    if hasattr(request, 'is_employee') and request.is_employee:
        return redirect("/user/list/")

    # 部门管理员只能删除本部门员工
    row_object = models.UserInfo.objects.filter(id=nid).first()
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if row_object and request.admin_object.depart and row_object.depart != request.admin_object.depart:
            return redirect("/user/list/")

    models.UserInfo.objects.filter(id=nid).delete()
    return redirect("/user/list/")
