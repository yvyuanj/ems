# ============================================================
# 导入模块
# ============================================================
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count, Sum
from app01 import models


# ============================================================
# 辅助函数：根据用户角色过滤数据范围
# ============================================================
def filter_queryset_by_role(request, queryset, model_name):
    """
    根据用户角色过滤查询集：
    - 超级管理员：全部数据
    - 部门管理员：只看本部门数据
    """
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if request.admin_object.depart:
            if model_name == 'employee':
                return queryset.filter(depart=request.admin_object.depart)
            elif model_name == 'attendance':
                return queryset.filter(employee__depart=request.admin_object.depart)
            elif model_name == 'salary':
                return queryset.filter(employee__depart=request.admin_object.depart)
    return queryset


# ============================================================
# 仪表盘页面
# URL: /dashboard/
# ============================================================
def dashboard(request):
    """数据可视化仪表盘"""
    return render(request, "dashboard.html")


# ============================================================
# 部门人数分布 API
# URL: /dashboard/department_data/
# ============================================================
def department_data(request):
    """返回各部门人数统计，供ECharts饼图使用"""
    # 部门管理员只看自己部门的数据
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        if request.admin_object.depart:
            dept = request.admin_object.depart
            count = dept.userinfo_set.count()
            return JsonResponse({
                "status": True,
                "data": [{"name": dept.title, "value": count}]
            })

    # 超级管理员看全部部门
    depts = models.Department.objects.annotate(emp_count=Count('userinfo')).values('title', 'emp_count')
    data = [{"name": d['title'], "value": d['emp_count']} for d in depts]
    return JsonResponse({"status": True, "data": data})


# ============================================================
# 各月薪资趋势 API
# URL: /dashboard/salary_trend/
# ============================================================
def salary_trend(request):
    """返回各月薪资总额趋势，供ECharts折线图使用"""
    queryset = models.Salary.objects.all()
    # 部门管理员只看本部门薪资
    queryset = filter_queryset_by_role(request, queryset, 'salary')

    monthly = queryset.values('month').annotate(
        total=Sum('total')
    ).order_by('month')

    months = []
    totals = []
    for m in monthly:
        months.append(m['month'])
        totals.append(float(m['total']))

    return JsonResponse({
        "status": True,
        "months": months,
        "totals": totals
    })


# ============================================================
# 考勤状态统计 API
# URL: /dashboard/attendance_stats/
# ============================================================
def attendance_stats(request):
    """返回考勤状态分布统计"""
    queryset = models.Attendance.objects.all()
    # 部门管理员只看本部门考勤
    queryset = filter_queryset_by_role(request, queryset, 'attendance')

    stats = queryset.values('status').annotate(count=Count('id'))
    status_map = {1: "按时", 2: "迟到", 3: "早退", 4: "缺勤"}
    data = [{"name": status_map.get(s['status'], "未知"), "value": s['count']} for s in stats]
    return JsonResponse({"status": True, "data": data})


# ============================================================
# 顶部统计数字 API
# URL: /dashboard/overview/
# ============================================================
def overview(request):
    """返回顶部统计卡片数字"""
    # 员工总数
    emp_count = filter_queryset_by_role(request, models.UserInfo.objects.all(), 'employee').count()

    # 部门数量：超级管理员看全部，部门管理员只算1个
    if hasattr(request, 'is_dept_admin') and request.is_dept_admin:
        dept_count = 1 if request.admin_object.depart else 0
    else:
        dept_count = models.Department.objects.count()

    # 薪资总额（最新月）
    salary_qs = filter_queryset_by_role(request, models.Salary.objects.all(), 'salary')
    latest_month = salary_qs.order_by('-month').first()
    salary_total = 0
    if latest_month:
        salary_total = salary_qs.filter(month=latest_month.month).aggregate(total=Sum('total'))['total'] or 0

    # 考勤记录数
    att_count = filter_queryset_by_role(request, models.Attendance.objects.all(), 'attendance').count()

    return JsonResponse({
        "status": True,
        "emp_count": emp_count,
        "dept_count": dept_count,
        "salary_total": float(salary_total),
        "att_count": att_count
    })
