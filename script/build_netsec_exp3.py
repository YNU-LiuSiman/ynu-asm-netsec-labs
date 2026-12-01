# -*- coding: utf-8 -*-
"""build_netsec_exp3.py —— 生成实验三（SQL 注入）报告"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from netsec_common import build_report  # noqa: E402

SHOT = os.path.join(os.path.dirname(_HERE), "screenshots", "netsec3")

THEORY = [
    "SQL 注入是指应用程序把用户输入直接拼接进 SQL 语句，导致输入中的数据被数据库当作代码执行。"
    "常见形态包括：在 WHERE 条件中注入恒真条件绕过认证（' OR 1=1 -- ）、用 UNION 取出其他表的"
    "数据、用分号追加 DROP/UPDATE 等语句（堆叠查询），以及在 UPDATE 语句中注入以修改本无权"
    "修改的字段。",
    "PHP 的 mysqli 扩展在调用 query() 时通常只允许一条语句，因此堆叠查询不一定成功；"
    "但只要存在字符串拼接，SELECT 注入与 UPDATE 注入依然成立。SQL 注入的根因是"
    "「数据与代码没有分离」，防御的核心是让数据库先把语句结构编译好，再把参数当纯数据绑定。",
    "Prepared Statement（预处理语句）正是为此设计：先用 ? 占位符把语句编译、优化并缓存，"
    "再把用户数据通过 bind_param 绑定为参数。参数永远不会被重新解析为 SQL 代码，"
    "因此即使其中含有引号、分号、注释符，也只被当作普通字符串。",
    "本实验的 Web 应用使用 GET 参数接收用户名与密码，密码在服务端做 SHA1 后拼进查询；"
    "编辑资料页面同样把 nickname/email/address 等字段直接拼进 UPDATE 语句，"
    "因此这两处都是典型的注入点。",
]

ENV_INTRO = [
    "实验使用两个容器：Web 服务器 10.9.0.5（Apache + PHP，站点 www.seed-server.com）与 "
    "数据库服务器 10.9.0.6（MySQL），二者在 net-10.9.0.0/24 网络中。"
    "数据库中有 sqllab_users 库、credential 表，字段包括 ID、Name、EID、Salary、SSN、"
    "PhoneNumber、Address、Email、NickName、Password；MySQL root 密码为 dees。",
    "实验目录为 /home/seed/161/exp3；表中除预置 6 名员工外，另有我新建的学号员工 20241120161（工资 161000）；预置员工为 Alice 20000、Boby 30000、"
    "Ryan 50000、Samy 90000、Ted 110000、Admin 400000 的工资）。"
    "按课程模板要求，我在 credential 表里新建了学号员工 20241120161（ID=161，初始工资 161000，密码 161），本实验以它的身份登录，验证利用注入修改工资、修改他人密码，"
    "最后修改 PHP 代码为预处理语句验证防御效果。",
]

TASKS = [
    dict(
        title="任务 1：熟悉 SQL 语句",
        cmd=[
            "docker exec mysql-10.9.0.6 mysql -uroot -pdees sqllab_users "
            "-e \"select ID,Name,EID,Salary from credential;\"",
            "docker exec mysql-10.9.0.6 mysql -uroot -pdees sqllab_users "
            "-e \"select * from credential where Name='20241120161'\\G\"",
        ],
        text=[
            "通过 mysql 客户端直接查询 credential 表，确认库中保存了员工的姓名、工号、工资、"
            "生日、SSN、地址、邮箱、昵称以及 SHA1 后的密码；学号员工 20241120161 的记录 ID=161、工资 161000（截图 1）。",
            "这一步也验证了 Web 应用与数据库之间的信任关系：只要能让页面执行的 SQL 逃逸出原语句，"
            "就能读到甚至改写这些记录。",
        ],
        figs=[("01-task1-mysql.png", "图 1  credential 表的员工数据与学号员工 20241120161 的完整记录")],
    ),
    dict(
        title="任务 2：在 SELECT 语句上执行 SQL 注入",
        cmd=[
            "# 2.1 网页注入：登录页用户名填 Admin'# ，密码任意",
            "curl -sS \"http://www.seed-server.com/unsafe_home.php?username=Admin%27%23&Password=x\" -o t21.html",
            "# 2.2 命令行注入：同样的 payload 经 URL 编码后提交",
            "P='Admin%27%23'; curl -sS \"http://www.seed-server.com/unsafe_home.php?username=$P&Password=x\"",
            "# 2.3 堆叠查询：在用户名中追加 ; DROP TABLE credential;#",
        ],
        text=[
            "原查询是 SELECT ... WHERE name='$input_uname' and Password='$hashed_pwd'。"
            "把用户名填成 Admin'# 后，单引号闭合了 name 字段，井号把后面的密码判断注释掉，"
            "语句变成 WHERE name='Admin'，于是无需密码即通过认证；返回的页面中出现了 Admin 的"
            "工资 400000（截图 2）。命令行方式用 %27 表示单引号、%23 表示井号，效果相同（截图 3）。",
            "注：Admin 用户登录后，页面会把全体员工的工资表都显示出来（图中 400000 即 Admin 的工资）。",
            "任务 2.3 尝试在用户名中追加 ; DROP TABLE credential;# 做堆叠查询。实测 credential 表"
            "记录数仍为 6，说明 mysqli 的 query() 不支持多语句执行，堆叠查询被挡住（截图 4）。"
            "这属于「实现限制」而非安全设计，不能作为防御手段，因此仍需参数化查询。",
        ],
        figs=[("02-task2-1-login-bypass.png", "图 2  网页登录绕过：Admin'# 无需密码即登录成功"),
              ("03-task2-2-curl.png", "图 3  命令行注入：URL 编码后的 payload 同样生效"),
              ("04-task2-3-stacked.png", "图 4  堆叠查询尝试失败：表仍在，记录数仍为 6")],
    ),
    dict(
        title="任务 3：在 UPDATE 语句上执行 SQL 注入",
        cmd=[
            "# 以学号员工 20241120161 登录，取得会话 cookie",
            "curl -c c3.txt \"http://www.seed-server.com/unsafe_home.php?username=20241120161&Password=161\"",
            "# 3.1 修改自己的工资：NickName 注入 ', salary=99999 where Name='20241120161';#",
            "curl -b c3.txt \".../unsafe_edit_backend.php?NickName=$P&Email=&Address=&Password=&PhoneNumber=\"",
            "# 3.2 修改 Boby 工资：', salary=1 where Name='Boby';#",
            "# 3.3 修改 Boby 密码：', Password='<sha1(161)>' where Name='Boby';#",
        ],
        text=[
            "编辑资料页面把 nickname 等字段直接拼进 UPDATE 语句："
            "UPDATE credential SET nickname='$input_nickname',email=...,where ID=$id。"
            "在 NickName 中注入 ', salary=99999 where Name='20241120161';# 后，语句变成先闭合 nickname 字符串，"
            "再追加 salary 赋值，最后用 # 注释掉后续内容，从而越权修改工资字段。",
            "实测 20241120161 的工资由 161000 变为 99999（截图 5）。把 where Name='20241120161' 换成 where Name='Boby'，"
            "即可修改他人的工资：Boby 的工资由 30000 被改成 1（截图 6）。",
            "同理还可以直接修改其他用户的密码字段。由于服务端存的是 SHA1 值，注入时直接写入 "
            "sha1(\"161\") = 0159a99ed28b0581890608d24ada9decc4874197，随后用新密码 161 "
            "登录 Boby 成功（截图 7）。这相当于完全接管他人账号。",
        ],
        figs=[("05-task3-1-own-salary.png", "图 5  20241120161 的工资被注入改为 99999"),
              ("06-task3-2-boby-salary.png", "图 6  Boby 的工资被注入改为 1"),
              ("07-task3-3-boby-pwd.png", "图 7  改写 Boby 的密码哈希后用 161 登录成功")],
    ),
    dict(
        title="任务 4：防范措施 —— Prepared 语句",
        cmd=[
            "# 修改 /var/www/SQL_Injection/unsafe_home.php：",
            "$stmt = $conn->prepare(\"SELECT ... FROM credential WHERE name= ? and Password=?\");",
            "$stmt->bind_param(\"ss\", $input_uname, $hashed_pwd); $stmt->execute();",
            "# 修改 unsafe_edit_backend.php：UPDATE ... SET nickname=?,email=?,... where ID=?",
        ],
        text=[
            "把两处字符串拼接改成预处理语句：语句模板先用 ? 占位符提交给数据库编译，"
            "再用 bind_param 把用户输入绑定为参数。这样无论输入里带什么引号、分号、井号，"
            "都只会被当作字符串数据，不会被解析成 SQL 代码。",
            "验证一：再次用 Admin'# 做登录绕过，页面返回 \"does not exist\"，"
            "返回内容中工资 400000 的出现次数为 0，说明注入失效（截图 8）。",
            "验证二：再次以 20241120161 身份做 UPDATE 注入，其工资仍为 161000，未被改动（截图 9）。"
            "这说明预处理语句同时挡住了 SELECT 与 UPDATE 两类注入。",
            "结论：SQL 注入的根本修复方式是「数据与代码分离」——使用预处理语句/参数化查询，"
            "而不是黑名单过滤关键字；此外还应遵循最小权限原则（Web 应用连接数据库的账号不应有"
            "DROP 等权限）、对错误信息做统一处理，避免泄露数据库结构。",
        ],
        figs=[("08-task4-defense-login.png", "图 8  修复后登录绕过失效（does not exist）"),
              ("09-task4-defense-update.png", "图 9  修复后 UPDATE 注入失效（工资仍为 20000）")],
    ),
]

# 按 SEED 手册要求，把「关键代码段」挂到对应任务上（见 netsec_code.py）
from netsec_code import attach as _attach_code  # noqa: E402
_attach_code("exp3", TASKS)


GAINS = [
    "通过实际的 SELECT 与 UPDATE 注入，理解了「把用户输入当代码」会造成多严重的后果："
    "既能绕过认证，也能任意读取数据、修改他人工资、改写他人密码从而接管账号。",
    "掌握了手工构造注入 payload 的方法：用单引号闭合字符串、用 # 或 -- 注释剩余语句、"
    "用 URL 编码（%27、%23）绕过命令行与 HTTP 传输限制；并验证了 mysqli 对堆叠查询的限制。",
    "理解了预处理语句防注入的原理：语句先编译、参数后绑定，数据永远不参与语法解析；"
    "并亲手把易受攻击的 PHP 代码改写为 prepared statement，用同样的攻击复现失败。",
    "认识到「代码层防护 + 最小权限 + 错误处理」三者缺一不可；只依赖框架或只过滤关键字都不够。",
]

PROBLEMS = [
    "在终端里用 echo 展示含中文与单引号的说明文字时，shell 会因为引号不配对而挂起，"
    "导致后续命令没有执行；改为纯 ASCII 说明并把 payload 放进变量后再输出，问题消失。",
    "任务 2.3 的堆叠查询没有成功，容易误以为「应用已经安全」；实际上这只是 mysqli 的实现限制，"
    "换一种注入点（UPDATE）照样能改数据，说明不能用单个攻击是否成功来判断安全性。",
    "修改 PHP 后需要用 php -l 做语法检查，并确认容器内文件确实被覆盖（docker cp），"
    "否则容易误判为「防御无效」。",
]


def main():
    build_report(
        lab_key="sqli", lab_no=3,
        lab_name="实验3 SQL注入攻击",
        table_index=3,
        theory=THEORY, env_intro=ENV_INTRO, tasks=TASKS,
        gains=GAINS, problems=PROBLEMS, shot_dir=SHOT,
    )


if __name__ == "__main__":
    main()
