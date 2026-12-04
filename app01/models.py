"""
app01/models.py —— 数据模型层（MTV 中的 M）

本文件用 Django ORM 把「数据库表」映射成 Python 类，一个类 = 一张表，一个类属性 = 一个字段。
每张表都会由 makemigrations / migrate 自动生成对应的 SQL。

表关系总览（对应课程设计任务书）：
    Department  部门表（T2）
    UserInfo    员工表（T3）  ── 外键 → Department
    PrettyNum   靓号表（分页练习）
    Admin       系统登录账号（T4/T5）── 多对多 → Role，外键 → Department、UserInfo
    Role        角色表（T5 RBAC）
    Permission  权限表（T5 RBAC）── Role 通过 ManyToMany 持有
    Attendance  考勤表（T6）  ── 外键 → UserInfo
    Salary      薪资表（T7）  ── 外键 → UserInfo
    Notice      公告表（T8）  ── 外键 → Admin
    Task        任务表（T9）  ── 外键 → UserInfo
"""

from django.db import models


# ============================================================
# T2 部门表
# ============================================================
class Department(models.Model):
    """部门表：只有部门名称一个字段，是整套系统里最简单的一张表"""

    # CharField 必须给 max_length，对应 MySQL 的 varchar(32) NOT NULL
    title = models.CharField(max_length=32, verbose_name="部门名称")

    def __str__(self):
        """
        定制对象被 print / 打印时的显示内容。
        在 Django 后台、模板 {{ obj }} 以及 Form 的下拉框里，默认显示的就是这里的返回值，
        不写只会显示 "Department object (1)" 这种看不懂的内容。
        """
        return self.title


# ============================================================
# T3 员工表
# ============================================================
class UserInfo(models.Model):
    """员工表：系统里最核心的业务表，其他表（考勤/薪资/任务）都以它为外键"""

    name = models.CharField(max_length=16, verbose_name="姓名")          # 姓名，最长 16 个字符
    password = models.CharField(max_length=64, verbose_name="密码")      # 员工密码（注意：这里是明文存储，见汇报时的风险说明）
    age = models.IntegerField(verbose_name="年龄")                       # 整数，对应 int
    # DecimalField 用于金额：max_digits 总位数、decimal_places 小数位，避免浮点数精度丢失
    account = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="账户")
    create_time = models.DateField(verbose_name="入职时间")               # 只存年月日，不存时分秒
    # unique=True：手机号在数据库层面唯一；default="" 是为了给老数据一个初始值
    mobile = models.CharField(max_length=11, verbose_name="手机号", unique=True, default="")
    # ImageField 依赖 Pillow；upload_to 决定文件存到 MEDIA_ROOT/avatar/ 下
    # default 指定了默认头像，员工不传头像时不会报错
    avatar = models.ImageField(verbose_name="头像", upload_to="avatar/", default="avatar/default.png")

    # ---- 外键：员工 → 部门 ----
    # to        ：关联到哪张表（字符串写法可以避免类的前后顺序问题）
    # to_field  ：关联到对方表的哪一列（默认是主键 id）
    # on_delete ：对方表记录被删除时，本表怎么处理
    #             CASCADE = 级联删除（部门删了，部门下的员工记录也会被删）
    #             另外两种常用值：SET_NULL（置空，需要 null=True）/ PROTECT（禁止删除）
    depart = models.ForeignKey(
        to="Department",
        to_field="id",
        on_delete=models.CASCADE,
        verbose_name="所属部门"
    )

    # ---- choices：把字段限制在固定可选值内 ----
    # 数据库里存的是前面的数字（1/2），页面上显示的是后面的中文
    # 模板里用 obj.get_gender_display() 就能拿到中文
    gender_choices = ((1, "男"), (2, "女"))
    gender = models.SmallIntegerField(choices=gender_choices, verbose_name="性别")

    def __str__(self):
        # 下拉框里显示员工姓名，而不是 "UserInfo object (3)"
        return self.name


# ============================================================
# 靓号表（分页组件练习用）
# ============================================================
class PrettyNum(models.Model):
    """靓号表：用来练习分页、搜索、正则校验和 clean 钩子"""

    mobile = models.CharField(max_length=11, verbose_name="手机号")
    price = models.IntegerField(default=0, verbose_name="价格")   # default 给默认值，新增时不填就是 0

    level_choices = (
        (1, "1级"),
        (2, "2级"),
        (3, "3级"),
        (4, "4级"),
    )
    level = models.SmallIntegerField(choices=level_choices, default=1, verbose_name="级别")

    status_choices = (
        (1, "已占用"),
        (2, "未使用"),
    )
    status = models.SmallIntegerField(choices=status_choices, default=2, verbose_name="状态")

    def __str__(self):
        return self.mobile


# ============================================================
# T4/T5 管理员（登录账号）表
# ============================================================
class Admin(models.Model):
    """
    系统登录账号表：本项目的登录体系是自己手写的（session 存登录态），
    没有使用 Django 内置的 auth.User，因此这张表承担了「用户」的角色。
    """

    username = models.CharField(max_length=32, verbose_name="用户名")
    password = models.CharField(max_length=64, verbose_name="密码")   # 存的是 MD5 摘要，不是明文
    name = models.CharField(max_length=16, verbose_name="姓名", default="")

    # ManyToMany：一个账号可以有多个角色，一个角色也可以被多个账号使用
    # Django 会自动多建一张中间表 admin_roles 来存这层关系
    roles = models.ManyToManyField(to="Role", blank=True, verbose_name="角色")

    # 部门管理员关联的部门（超级管理员为空表示管全部）
    # SET_NULL：部门被删掉时，这里自动置空，而不是把管理员账号一起删了
    # 置空方案必须 null=True 才有「空」可存
    depart = models.ForeignKey(
        to="Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="管辖部门"
    )

    # 普通员工账号关联的员工档案（用于数据权限过滤：只能看自己那一行）
    employee = models.ForeignKey(
        to="UserInfo",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="关联员工"
    )

    def __str__(self):
        return self.username


# ============================================================
# T5 RBAC 权限模型（User → Role → Permission 三张表）
# ============================================================
class Role(models.Model):
    """角色表：超级管理员 / 部门管理员 / 普通员工"""

    title = models.CharField(max_length=32, verbose_name="角色名称")
    # 一个角色拥有多个权限，一个权限也可以被多个角色复用
    permissions = models.ManyToManyField(to="Permission", blank=True, verbose_name="权限")

    def __str__(self):
        return self.title


class Permission(models.Model):
    """权限表：一条权限对应一个可以访问的 URL（接口级权限的最小单位）"""

    title = models.CharField(max_length=32, verbose_name="权限名称")
    url = models.CharField(max_length=128, verbose_name="权限URL", blank=True)

    def __str__(self):
        return self.title


# ============================================================
# T6 考勤管理
# ============================================================
class Attendance(models.Model):
    """考勤记录：一名员工 + 一个日期 = 一条记录"""

    # CASCADE：员工被删除，他的考勤记录也一起删除（考勤脱离员工没有意义）
    employee = models.ForeignKey(to="UserInfo", on_delete=models.CASCADE, verbose_name="员工")
    date = models.DateField(verbose_name="日期")

    # TimeField 只存时分秒；null=True + blank=True 允许「只打了上班卡」这种情况
    clock_in = models.TimeField(verbose_name="上班时间", null=True, blank=True)
    clock_out = models.TimeField(verbose_name="下班时间", null=True, blank=True)

    status_choices = (
        (1, "按时"),
        (2, "迟到"),
        (3, "早退"),
        (4, "缺勤"),
    )
    # 考勤状态由上下班时间自动推算（见 views/attendance.py），不需要用户手选；默认缺勤
    status = models.SmallIntegerField(choices=status_choices, default=4, verbose_name="考勤状态")

    def __str__(self):
        # f-string 拼接：模板和后台里显示成「张三 - 2026-10-15」
        return f"{self.employee.name} - {self.date}"


# ============================================================
# T7 薪资管理
# ============================================================
class Salary(models.Model):
    """薪资记录：一人一月一条，实发由三项金额计算得出"""

    employee = models.ForeignKey(to="UserInfo", on_delete=models.CASCADE, verbose_name="员工")
    # 月份用 7 位字符串存（如 2026-01），便于按字符串排序和精确筛选
    month = models.CharField(max_length=7, verbose_name="月份", help_text="格式：2026-01")
    base = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="基本工资")
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="奖金")
    deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="扣款")
    # 实发 = 基本 + 奖金 - 扣款，由视图计算后写入，不在页面上让用户手填
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="实发工资")

    def __str__(self):
        return f"{self.employee.name} - {self.month}"


# ============================================================
# T8 公告管理
# ============================================================
class Notice(models.Model):
    """公告：标题 + 内容 + 发布人 + 发布时间 + 是否置顶"""

    title = models.CharField(max_length=64, verbose_name="标题")
    content = models.TextField(verbose_name="内容")          # TextField 不限长度，适合长正文
    publisher = models.ForeignKey(to="Admin", on_delete=models.CASCADE, verbose_name="发布人")
    # auto_now_add=True：对象第一次保存时自动写入当前时间，之后不再改变（发布时间）
    publish_time = models.DateTimeField(auto_now_add=True, verbose_name="发布时间")
    is_top = models.BooleanField(default=False, verbose_name="是否置顶")

    def __str__(self):
        return self.title


# ============================================================
# T9 任务管理（AJAX 练习）
# ============================================================
class Task(models.Model):
    """任务：级别 + 标题 + 详情 + 负责人"""

    level_choices = (
        (1, "紧急"),
        (2, "重要"),
        (3, "普通"),
    )
    level = models.SmallIntegerField(choices=level_choices, verbose_name="级别")
    title = models.CharField(max_length=64, verbose_name="标题")
    detail = models.TextField(verbose_name="详细信息")
    owner = models.ForeignKey(to="UserInfo", on_delete=models.CASCADE, verbose_name="负责人")

    def __str__(self):
        return self.title
