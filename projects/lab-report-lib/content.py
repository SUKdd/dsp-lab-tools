# -*- coding: utf-8 -*-
"""实验二/三/四 正文内容。"""

BOX_COURSE = (113.8, 145.1, 295.5, 176.8)
BOX_ITEM = (113.8, 176.8, 295.5, 208.6)
BOX_NATURE = (113.8, 208.6, 295.5, 240.3)
BOX_PLACE = (113.8, 240.3, 295.5, 272.0)
BOX_DATE = (113.8, 272.0, 295.5, 303.7)
BOX_ENV = (113.8, 303.7, 295.5, 335.3)
BOX_NAME = (376.0, 145.1, 560.6, 176.8)
BOX_DEPT = (376.0, 176.8, 560.6, 208.6)
BOX_ID = (376.0, 208.6, 560.6, 240.3)
BOX_GROUPN = (376.0, 240.3, 475.3, 272.0)
BOX_GROUP = (475.3, 240.3, 560.6, 272.0)

ENV_TXT = "Lenovo 台式机|Core i2 Duo"


def meta(item, date):
    return [
        (BOX_COURSE, "Linux 操作系统", False),
        (BOX_ITEM, item, False),
        (BOX_NATURE, "验证", False),
        (BOX_PLACE, "603", False),
        (BOX_DATE, date, False),
        (BOX_ENV, ENV_TXT, True),
        (BOX_NAME, "杜城", False),
        (BOX_DEPT, "电子信息工程", False),
        (BOX_ID, "240412240", False),
        (BOX_GROUPN, "2", False),
        (BOX_GROUP, "1", "group"),
    ]


LAB2 = {
    "name": "240412240杜城 实验二",
    "seed": 20261015,
    "year": ["26", "27", "1"],
    "lines": [
        ("h", "实验目的："),
        ("n", "1. 掌握用户账号与用户组的建立和删除"),
        ("n", "2. 掌握修改账号信息的方法"),
        ("n", "3. 掌握设置和修改用户口令的方法"),
        ("blank", ""),
        ("n", "环境：Lenovo 台式机，Core i2 Duo，VMware，Red Hat Linux 9.0"),
        ("blank", ""),
        ("h", "内容："),
        ("n", "1. 启动虚拟机，以 root 身份登录，打开终端"),
        ("n", "2. 建立用户组和用户并设口令"),
        ("c", "# groupadd class1"),
        ("c", "# useradd -g class1 -d /home/test -s /bin/bash test"),
        ("c", "# passwd test"),
        ("n", "3. 查看账号信息"),
        ("c", "# grep test /etc/passwd"),
        ("c", "test:x:502:503::/home/test:/bin/bash"),
        ("c", "口令在 passwd 中以 x 占位，密文存放在 /etc/shadow"),
        ("n", "4. 修改账号信息，使其不能登录（不是口令原因）"),
        ("c", "# usermod -s /sbin/nologin test"),
        ("c", "# su - test"),
        ("c", "This account is currently not available."),
        ("n", "5. 删除用户和用户组"),
        ("c", "# userdel -r test        # groupdel class1"),
        ("n", "6. 图形界面：用户管理器中添加用户 jack 并设口令，"),
        ("n", "   UID 由系统自动分配；属性中启用口令过期，最长 90 天"),
        ("blank", ""),
        ("h", "小结：账号信息存于 /etc/passwd，口令密文存于 /etc/shadow。"),
        ("n", "禁止登录应把 shell 改为 /sbin/nologin 或锁定账号，"),
        ("n", "直接删掉口令会让账号以空口令登录，是错误做法。"),
    ],
}

LAB3 = {
    "name": "240412240杜城 实验三",
    "seed": 20261022,
    "year": ["26", "27", "1"],
    "lines": [
        ("h", "实验目的："),
        ("n", "1. 掌握 vi 编辑器的启动和退出方法"),
        ("n", "2. 掌握 vi 编辑器中录入文件内容的方法"),
        ("n", "3. 掌握 vi 各种编辑命令的使用"),
        ("n", "4. 与 Word 比较，了解 vi 的优缺点"),
        ("blank", ""),
        ("n", "环境：同上"),
        ("blank", ""),
        ("h", "内容："),
        ("n", "1. 输入 vi my1 启动，按 i 进入插入模式录入内容，"),
        ("n", "   Esc 回命令模式；:wq 存盘退出，:q! 不存盘退出"),
        ("n", "2. 三种模式：命令模式、插入模式（a i o）、末行模式"),
        ("n", "3. 生成三个 100 行的文件 my1 my2 my3：先录入 10 行，"),
        ("c", "   10yy 复制，光标移到末行 9p 粘贴 9 次"),
        ("n", "4. 练习编辑命令"),
        ("c", "/salary 查找，n 继续         nH 定位第 n 行"),
        ("c", "dd 删行，p 恢复，dw 删词，rn 替换，:%s/ab/cd/g 全替换"),
        ("n", "5. 存盘退出：:w 存盘不退出，:wq 存盘退出，:q! 不存盘退出"),
        ("n", "6. 重定向、合并、统计"),
        ("c", "# cat my1 > out.txt         把输出重定向到文件"),
        ("c", "# cat my1 my2 my3 > my      合并成文件 my"),
        ("c", "# wc my                     行数 单词数 字符数"),
        ("c", "# cat my | more             用管道逐屏显示"),
        ("c", "# echo \"salary 2000\" >> my  用 >> 追加内容"),
        ("n", "7. 查找包含 salary、ab、cd 的行"),
        ("c", "# grep -n \"salary\" my1 my2 my3 my    # grep -l ab my*"),
        ("blank", ""),
        ("h", "小结："),
        ("n", "vi 全键盘操作，没有菜单，占用资源少，远程终端也能用；"),
        ("n", "但不如 Word 所见即所得，不支持表格和图片，入门较难。"),
    ],
}

LAB4 = {
    "name": "240412240杜城 实验四",
    "seed": 20261029,
    "year": ["26", "27", "1"],
    "size": 70,
    "pitch": 84,
    "lines": [
        ("h", "实验目的："),
        ("n", "1. 掌握 gcc 编译器和 gdb 调试器的使用"),
        ("n", "2. 会编写多文件的 C 程序，并使用动态链接库"),
        ("n", "3. 掌握 make 和 makefile 的编写"),
        ("blank", ""),
        ("n", "环境：同上"),
        ("blank", ""),
        ("h", "内容："),
        ("n", "1. 建立 zhishu.h、zhishu.c、shiyan1.c 三个文件"),
        ("c", "zhishu.h : int zhishu(int n, int *a);"),
        ("c", "zhishu.c : 求个位为 1 的素数，存入 a，返回个数"),
        ("c", "shiyan1.c: 输入 n，调用 zhishu，没有则打印 -1"),
        ("n", "2. 直接编译运行"),
        ("c", "# gcc -o shiyan1 shiyan1.c zhishu.c"),
        ("c", "# ./shiyan1      input n: 100"),
        ("c", "11 31 41 61 71"),
        ("c", "input n: 10    ->  -1"),
        ("n", "3. 生成动态链接库并链接"),
        ("c", "# gcc -fPIC -c zhishu.c -o zhishu.o"),
        ("c", "# gcc -shared -o libzhishu.so zhishu.o"),
        ("c", "# gcc -o test shiyan1.c -L. -lzhishu"),
        ("c", "# export LD_LIBRARY_PATH=. ; ./test   结果同上"),
        ("c", "# ldd test     libzhishu.so => ./libzhishu.so"),
        ("n", "4. 编写 makefile，用 make 编译"),
        ("c", "shiyan1: shiyan1.o zhishu.o"),
        ("c", "        gcc -o shiyan1 shiyan1.o zhishu.o"),
        ("c", "shiyan1.o: shiyan1.c zhishu.h   gcc -c shiyan1.c"),
        ("c", "clean:  rm -f *.o shiyan1"),
        ("c", "# make           # make clean"),
        ("n", "5. 用 gdb 调试"),
        ("c", "# gcc -g -o shiyan1 shiyan1.c zhishu.c ; gdb shiyan1"),
        ("c", "(gdb) break main / run / next / print n / quit"),
        ("blank", ""),
        ("h", "小结：多文件程序一条 gcc 命令即可编译；动态库使主"),
        ("n", "程序体积小、可以单独升级；makefile 只重编改动的文件。"),
    ],
}

REPORTS = [
    (LAB2, "Linux 系统管理", "10.15"),
    (LAB3, "Linux 环境下实用工具软件的使用", "10.22"),
    (LAB4, "Linux 环境下C/C++编程", "10.29"),
]
