"""
app01/views/depart.py —— 部门管理视图（T2）

这是整套系统里最简单的模块，用来跑通「URL → 视图 → 模型 → 模板」的完整链路：
    depart_list   列表页
    depart_add    新增（GET 返回空表单，POST 保存）
    depart_edit   编辑（GET 回填数据，POST 更新）
    depart_delete 删除
"""

# ============================================================
# 导入模块
# ============================================================
from django.shortcuts import render, redirect         # render 渲染模板；redirect 重定向
from app01 import models                              # 导入模型（数据库操作入口）


# ============================================================
# 部门列表
# URL: /depart/list/
# ============================================================
def depart_list(request):
    """部门列表"""
    # prefetch_related 优化：一次性查出每个部门的员工，避免模板里循环访问 depart.userinfo_set 造成 N+1 查询
    # （模板中若逐个部门统计人数，不加这句就会「1 次部门查询 + N 次员工查询」）
    queryset = models.Department.objects.prefetch_related('userinfo_set').all()

    # 单独统计全部员工数，用于页面顶部的汇总数字
    total_employees = models.UserInfo.objects.count()

    # 第三个参数 context：字典的 key 就是模板里能直接使用的变量名
    return render(request, "depart_list.html", {
        "queryset": queryset,
        "total_employees": total_employees,
    })


# ============================================================
# 新建部门
# URL: /depart/add/
# ============================================================
def depart_add(request):
    """新建部门"""
    # GET：用户只是打开页面，返回一个空的输入表单
    if request.method == "GET":
        return render(request, "depart_add.html")

    # POST：用户点了提交，从请求体里取值（name="title" 来自模板的输入框）
    title = request.POST.get("title")
    # 简单防呆：标题为空就不入库，否则数据库里会出现一条空部门
    if title:
        models.Department.objects.create(title=title)   # create = 新建一条记录

    # 保存完重定向回列表页（不要直接返回列表内容，否则刷新会重复提交表单）
    return redirect("/depart/list/")


# ============================================================
# 编辑部门
# URL: /depart/<int:nid>/edit/
# ============================================================
def depart_edit(request, nid):
    """编辑部门"""
    # first() 取第一条；主键不存在时返回 None 而不是抛异常
    row_object = models.Department.objects.filter(id=nid).first()

    # GET：把要编辑的这条记录传给模板，输入框里回填原来的值
    if request.method == "GET":
        return render(request, "depart_edit.html", {"row_object": row_object})

    # POST：拿到新标题后按 id 更新这一行（update 只改指定字段，不会动别的列）
    title = request.POST.get("title")
    models.Department.objects.filter(id=nid).update(title=title)
    return redirect("/depart/list/")


# ============================================================
# 删除部门
# URL: /depart/<int:nid>/delete/
# ============================================================
def depart_delete(request, nid):
    """删除部门"""
    # 注意：UserInfo.depart 的外键是 CASCADE，部门被删会连带删掉该部门的员工记录
    models.Department.objects.filter(id=nid).delete()
    return redirect("/depart/list/")
