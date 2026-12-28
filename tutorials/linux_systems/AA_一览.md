# AA 一览（概念与术语）

> 这是字典，不是速查口令。每条写清“它是什么”，不是“怎么用它”。
> **理解层次**三档：**工具**（要会算会用）、**清单**（遇到时会检查）、**认识层**（知道它存在、知道什么时候该找它）。这一列标的是全课学完的最终要求，不是当讲的要求。
> 本课不涉及公式推导，因此没有公式条目；需要记的条件写在对应概念的定义里。

## 01 认识 Linux 与命令行

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 内核 | kernel | 管理 CPU、内存、磁盘、网卡等硬件资源的那个程序；不提供任何可直接敲的命令 | 01 | 认识层 |
| 用户态 | user space | 内核之外、受内核限制的运行环境；所有命令都跑在这里，要动硬件必须请内核代办 | 01 | 认识层 |
| 发行版 | distribution | 内核 + 一堆用户态程序 + 默认配置 + 一个包管理器打包成的东西，如 Ubuntu、Debian、Fedora | 01 | 认识层 |
| shell | shell | 读取并解释你敲的命令、再转达给内核的程序；本课基线是 bash | 01 | 工具 |
| 终端 | terminal | 让你敲字、看输出的窗口程序；它本身不是 Linux，只是一个界面 | 01 | 工具 |
| 提示符 | prompt | shell 等你输入的那一行，包含当前用户、主机名、当前目录、身份符号 | 01 | 工具 |
| 命令 | command | 一行让 shell 执行的指令，由命令名、选项、参数三段组成 | 01 | 工具 |
| 选项 | option | 改变命令行为的开关；短写 `-l`，长写 `--all`，可合并为 `-la` | 01 | 工具 |
| 参数 | argument | 命令作用的对象，如目录名、文件名；个数由命令自己规定 | 01 | 工具 |
| 外部命令 | external command | 磁盘上的一个可执行文件，由 PATH 定位；`ls` 就是 `/usr/bin/ls` | 01 | 认识层 |
| 内建命令 | builtin command | 由 shell 自己实现、磁盘上没有对应文件的命令；`cd` 就是内建 | 01 | 认识层 |
| PATH | PATH | 环境变量，一串用冒号分隔的目录；shell 按顺序在这些目录里找外部命令 | 01 | 工具 |
| 绝对路径 | absolute path | 从 `/` 开始写全的路径；在任何位置都指向同一个对象 | 01 | 工具 |
| 相对路径 | relative path | 从当前目录开始写的路径；换个目录就指向别处 | 01 | 工具 |
| 家目录 | home directory | 每个用户自己的目录，`~` 是它的简写 | 01 | 工具 |
| 当前目录 | current directory | 此刻所在的目录，也叫工作目录；`pwd` 打印它 | 01 | 工具 |
| man | manual page | 查命令完整说明的工具；`man -k 关键词` 按关键词找命令名 | 01 | 工具 |
| FHS | Filesystem Hierarchy Standard | 规定根目录下各个顶层目录各自放什么类东西的约定 | 01 | 认识层 |

## 02 六类东西、03 四层、04 时间轴、05 三问

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 文件树 | file tree | 从根目录 `/` 长出的一棵目录树，系统里所有可持久的东西都挂在它上面 | 02 | 工具 |
| 进程 | process | 已加载进内存并开始执行的程序实例；有 PID、有父进程、有运行用户 | 02 | 工具 |
| PID | Process ID | 进程号，进程在当前系统里的唯一标识；每次开机重新分配 | 02 | 工具 |
| PPID | Parent Process ID | 父进程号，记录该进程由哪个进程派生；全部进程由此构成一棵树 | 02 | 工具 |
| 服务 | service | 由 systemd 托管、具备开机自启、崩溃重启与日志收集的长期进程 | 02 | 工具 |
| systemd | systemd | 负责开机启动与管理服务的那个程序；在绝大多数发行版上它是 PID 1 | 02 | 工具 |
| 文件系统 | filesystem | 在块设备上组织文件与目录的结构 | 02 | 工具 |
| 挂载点 | mount point | 某个文件系统被接到目录树上的那个目录 | 02 | 工具 |
| tmpfs | tmpfs | 用内存当存储的文件系统；内容在重启后消失 | 02 | 清单 |
| sudo | sudo | 以另一个用户（默认 root）的身份执行命令的工具；授权规则写在 sudoers 里 | 02 | 工具 |
| socket | socket | 进程与外界通信的端点；绑定在一个地址和端口上 | 02 | 清单 |
| 块设备 | block device | 按固定大小的块随机读写的存储设备，例如整块磁盘及其分区 | 02 | 清单 |
| inode | inode | 文件系统里记录单个文件元信息的索引项；它的数量与磁盘空间分开计算 | 02 | 工具 |
| procfs | proc | 内核以文件形式暴露进程与内核状态的特殊文件系统，挂在 `/proc`；内容现场生成，不在磁盘上 | 02 | 清单 |
| sysfs | sysfs | 内核以文件形式暴露设备与驱动结构的特殊文件系统，挂在 `/sys` | 02 | 认识层 |
| devtmpfs | devtmpfs | 内核为设备节点维护的文件系统，挂在 `/dev` | 02 | 认识层 |
| ext4 | ext4 | 一种常见的磁盘文件系统，多数 Linux 发行版的默认根文件系统之一 | 02 | 认识层 |
| 9p | 9p | 一种文件系统协议；WSL 用它把 Windows 盘挂进 Linux 侧 | 02 | 认识层 |
| 交换空间 | swap | 内存不足时用来顶替的磁盘区域；按整块盘、分区或文件提供 | 02 | 清单 |
| 回环接口 | loopback interface | 永远指向本机的虚拟网络接口，名字通常是 `lo`，地址 127.0.0.1 | 02 | 清单 |
| 链路本地地址 | link-local address | IPv6 中只在本地链路有效的地址，以 `fe80::` 开头，不跨路由器转发 | 02 | 认识层 |
| 系统调用 | system call | 应用程序请求内核提供服务的唯一入口，例如 open、read、write、fork | 02 | 认识层 |
| sudoers | /etc/sudoers | 规定“谁可以以谁的身份执行什么命令”的授权配置文件 | 02 | 清单 |
| sysctl | sysctl | 读写内核运行参数的接口；参数可在 `/proc/sys` 下看到 | 02 | 清单 |
| dmesg | dmesg | 查看内核环形缓冲区日志的命令；驱动、硬件、启动阶段的报错常在这里 | 02 | 工具 |
| 端口 | port | 同一地址上区分不同服务的数字编号；一个端口同一时刻只能被一个进程在一个地址上监听 | 02 | 工具 |
| 路由表 | routing table | 决定一个出站包该从哪个接口、经哪个下一跳发出的规则集合 | 02 | 工具 |
| 四层结构 | layer model | 把机器分成硬件层、内核层、系统层、应用层；层间接口有限，是故障定位的根据 | 03 | 认识层 |
| 三阶段 | boot / run / restart | 开机、运行、重启；同一件东西在三个阶段里处境不同 | 04 | 认识层 |
| 加载问题 | — | 改了配置不生效：程序在启动时读一次配置，之后不再看磁盘 | 04 | 工具 |
| 持久化 | persistence | 重启后数据还在不在；在磁盘上就在，在内存（tmpfs）里就没了 | 04 | 工具 |
| reload | — | 让正在运行的进程重读配置而不重启；不是每个服务都支持 | 04 | 工具 |
| 三问定位 | — | 遇到现象先问：属于哪一类、在哪一层、用哪条命令验证（命令 + 期望值） | 05 | 工具 |

## 06 安装与磁盘布局、07 引导与救砖

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 扇区 | sector | 磁盘读写的最小单位；传统 512 字节，现代盘多为 4096 字节 | 06 | 认识层 |
| 分区表 | partition table | 记录“整块盘被切成几段、每段从哪到哪”的数据，写在盘首 | 06 | 工具 |
| MBR | Master Boot Record | 只占盘首一个扇区的老式格式，同时存分区条目和一小段引导代码；Linux 工具里标成 msdos | 06 | 清单 |
| GPT | GUID Partition Table | 用盘首几十个扇区的新式分区表，128 个条目，盘尾有备份 | 06 | 清单 |
| 固件 | firmware | 主板上那段程序（UEFI 或 BIOS），开机第一件事由它接管 | 06 | 认识层 |
| UEFI | Unified Extensible Firmware Interface | 新式固件，从 FAT32 的 EFI 分区里读 .efi 文件启动 | 06 | 认识层 |
| BIOS | Basic Input/Output System | 老式固件，只会读盘首第一个扇区里的引导代码 | 06 | 认识层 |
| EFI 分区 | EFI System Partition（ESP） | 一块 FAT32 小分区（通常 512 MB），固件从里面找引导程序 | 06 | 工具 |
| FAT32 | FAT32 | 一种文件系统；在这里出现是因为 UEFI 规范只要求固件认得 FAT | 06 | 认识层 |
| UUID | Universally Unique Identifier | 格式化时生成的一串标识；跟着文件系统走、换位置不变，所以 fstab 推荐用它 | 06 | 工具 |
| fstab | /etc/fstab | 记录“开机时哪个文件系统挂到哪个目录”的配置表；写错可能进 emergency mode | 06 | 工具 |
| LUKS | Linux Unified Key Setup | Linux 的整盘加密格式；在分区和文件系统之间插一层，开机要输密码 | 06 | 认识层 |
| 引导加载器 | bootloader | 开机时由固件启动、负责把内核读进内存的程序；Linux 上常用 GRUB | 07 | 工具 |
| GRUB | GRand Unified Bootloader | 最常见的引导加载器；本体是 EFI 分区里的 grubx64.efi，配置是 /boot/grub/grub.cfg（生成的，不手写） | 07 | 清单 |
| NVRAM | Non-Volatile RAM | 主板上断电不丢的一小块存储，UEFI 把启动顺序记在这里 | 07 | 认识层 |
| POST | Power-On Self-Test | 固件做的加电自检，确认 CPU、内存、显卡可用 | 07 | 认识层 |
| initramfs | initial RAM filesystem | 内核启动时加载的临时根文件系统，装着挂载真根所需的驱动和工具；由 update-initramfs 生成 | 07 | 清单 |
| rescue mode | — | 系统自己给出的恢复环境，挂载本地文件系统后给一个 root shell | 07 | 工具 |
| emergency mode | — | 只挂根（只读）的极小恢复环境；关键挂载失败时 systemd 进到这里 | 07 | 工具 |
| chroot | change root | 把当前进程看到的根目录换成另一个目录；救援时用它让命令作用到硬盘上那套系统 | 07 | 工具 |

## 08 首次进入与账户、09 远程进入

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| UID | User ID | 用户的数字标识；普通用户从 1000 起，root 是 0 | 08 | 工具 |
| GID | Group ID | 用户组的数字标识 | 08 | 工具 |
| root | superuser | UID 0 的账号，不受普通权限检查；不是“权限大”，是“不被拦” | 08 | 工具 |
| setuid | set user ID | 文件权限里的特殊位，显示成 s；可执行文件带上它，任何用户运行时进程带着文件属主的身份 | 08 | 工具 |
| visudo | — | 编辑 sudoers 的包装工具：加锁，保存前做语法检查 | 08 | 工具 |
| 哈希 | hash | 把任意长度输入变成固定长度输出、不能反推的单向函数；密码存哈希不存明文 | 08 | 认识层 |
| shadow | /etc/shadow | 存密码哈希和密码策略的文件，只有 root 和 shadow 组能读 | 08 | 清单 |
| locale | locale | 一组语言与地域设置：编码、日期格式、排序规则、消息语言 | 08 | 工具 |
| RTC | Real-Time Clock | 主板上电池供电的硬件时钟，断电也走 | 08 | 认识层 |
| zoneinfo | /usr/share/zoneinfo | 时区数据库目录，每个时区一个文件，记录该时区历史上所有偏移和夏令时规则 | 08 | 认识层 |
| sshd | SSH daemon | 服务端的 ssh 进程，监听 22 端口，处理登录请求 | 09 | 工具 |
| known_hosts | ~/.ssh/known_hosts | 记录连过的服务器及其公钥指纹；指纹变了会拒绝连接并告警 | 09 | 工具 |
| passphrase | — | 给私钥加的密码，防止私钥文件被拷走后直接使用 | 09 | 工具 |
| scp | secure copy | 通过 ssh 通道拷贝文件；一次性，适合单个文件 | 09 | 工具 |
| rsync | remote sync | 通过 ssh 通道同步文件；只传差异，适合大目录和反复同步 | 09 | 工具 |
| 跳板机 | jump host | 介于你和目标之间的中间机器；目标只允许从它访问 | 09 | 认识层 |
| 端口转发 | port forwarding | 把一端某个端口收到的流量转到另一端；ssh 的 -L/-R/-D 都是它的形态 | 09 | 认识层 |

## 10 包管理器、11 源码构建与链接、12 语言运行时与环境

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 包管理器 | package manager | 从仓库取包、算依赖、调底层工具安装的那一层 | 10 | 工具 |
| apt | Advanced Package Tool | Debian/Ubuntu 的上层包管理器；算依赖、下载、调度 dpkg | 10 | 工具 |
| dpkg | Debian package | Debian/Ubuntu 的底层工具；装单个 .deb，不算依赖也不下载 | 10 | 工具 |
| 仓库 | repository | 存放大量 .deb 和一份索引（Packages）的服务器 | 10 | 认识层 |
| 源 | source | 告诉 apt 去哪个仓库的哪个部分找包的配置 | 10 | 工具 |
| suite | — | 源里的“发行版阶段”：发布版、updates、security、backports | 10 | 清单 |
| component | — | 源里的分区：main/restricted（官方担保）、universe/multiverse（社区维护） | 10 | 清单 |
| 依赖 | dependency | 一个包声明它需要哪些别的包；依赖是传递的，会带进来一整串 | 10 | 工具 |
| Pin | — | /etc/apt/preferences.d 里的优先级规则，用来钉版本或调源优先级 | 10 | 清单 |
| hold | — | apt-mark hold 把某个包钉在当前版本，upgrade 时跳过 | 10 | 工具 |
| 头文件 | header file（.h） | 声明函数与类型的文本文件；编译期用，告诉编译器“有这个函数、签名长这样” | 11 | 工具 |
| 库 | library（.a / .so） | 函数实现的集合；静态库链接时复制进程序，动态库运行时加载 | 11 | 工具 |
| 动态链接 | dynamic linking | 可执行文件只记库名，运行时由动态链接器加载；省空间，但运行时要能找到库 | 11 | 工具 |
| 静态链接 | static linking | 链接时把库代码复制进可执行文件；体积大，但不依赖运行环境 | 11 | 认识层 |
| ld.so | dynamic linker | 动态链接器，/lib64/ld-linux-x86-64.so.2；程序启动时由它把 NEEDED 的库找出来加载 | 11 | 工具 |
| rpath | DT_RUNPATH | 链接时用 -Wl,-rpath 写进程序的库搜索路径 | 11 | 清单 |
| configure | — | 构建前的探测脚本：检查编译器、头文件、库，生成 Makefile | 11 | 工具 |
| make | — | 按 Makefile 的依赖关系和时间戳决定重编哪些文件 | 11 | 工具 |
| venv | virtual environment | 给项目一份独立 site-packages 的目录；激活只改 PATH 和 VIRTUAL_ENV，不换解释器 | 12 | 工具 |
| alternatives | update-alternatives | 系统级“一个名字多个实现”的符号链接管理器，中间层在 /etc/alternatives | 12 | 清单 |
| 符号链接 | symbolic link | 指向另一个路径的特殊文件；python3 → python3.14 就是它 | 12 | 工具 |
| usrmerge | — | 把 /bin /lib 等并进 /usr，老路径留成符号链接的做法 | 12 | 认识层 |
| 登录 shell | login shell | 登录时启动的 shell；读 /etc/profile → profile.d → ~/.profile | 12 | 清单 |
| 交互 shell | interactive shell | 开终端时启动的非登录 shell；读 ~/.bashrc | 12 | 清单 |

## 13 文件与目录

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 目录项 | directory entry | 目录里的一条记录：名字 → inode 号 的映射；文件名不存 inode 里 | 13 | 工具 |
| 硬链接 | hard link | 指向同一个 inode 的另一个文件名；不能跨文件系统、不能链目录 | 13 | 工具 |
| 权限位 | permission bits | rwx 三组 × 属主/属组/其他人；八进制 r=4 w=2 x=1 | 13 | 工具 |
| umask | — | 新建文件/目录默认要减掉的权限位；文件 666&~umask，目录 777&~umask | 13 | 工具 |
| setgid | set group ID | 在目录上设时，新建文件继承目录的属组（团队共享目录用） | 13 | 认识层 |
| sticky | sticky bit | 目录上设时只允许删自己的文件；/tmp 的 `t` | 13 | 清单 |
| ACL | Access Control List | 给某个具体用户或组单独设权限，补 rwx 三类人的不足 | 13 | 认识层 |
| 通配符 | glob | `*` `?` `[...]`，由 shell 展开后再传给程序 | 13 | 工具 |

## 14 进程与信号

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 进程状态 | R/S/D/Z/T | R 运行、S 可中断睡眠、D 不可中断 I/O、Z 僵、T 暂停 | 14 | 清单 |
| SIGTERM | signal 15 | 请进程收尾退出的信号，可被捕获；kill 的默认信号 | 14 | 工具 |
| SIGKILL | signal 9 | 立即杀死进程，不可捕获不可忽略；D 状态连它也杀不掉 | 14 | 工具 |
| SIGHUP | signal 1 | 终端断开时发给会话内进程的信号；nohup 让它被忽略 | 14 | 清单 |
| 僵尸进程 | zombie | 已退出但父进程未回收（wait）的进程，STAT=Z，占一个 PID 表项 | 14 | 工具 |
| 孤儿进程 | orphan | 父进程先死、被 PID 1 收养的进程 | 14 | 认识层 |
| 作业控制 | job control | `&`、jobs、fg、bg、Ctrl+Z 这一套前后台管理 | 14 | 工具 |
| nohup | — | 让命令忽略 SIGHUP，终端关闭后继续运行 | 14 | 工具 |
| ulimit | — | 设置当前 shell 及子进程的资源上限 | 14 | 清单 |
| OOM killer | Out Of Memory killer | 内存耗尽时内核按 oom_score 杀进程；dmesg 有记录 | 14 | 清单 |

## 15 服务与开机

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| unit | unit | systemd 管理的一个对象；一个 .service/.socket/.timer/.target 文件 + 里面的字段 | 15 | 工具 |
| systemctl | — | 管理 unit 的命令：start/stop/restart/reload/enable/disable/status/is-active/is-enabled | 15 | 工具 |
| enable | — | 让服务开机自启：在 target 的 .wants/ 目录建一个指向 unit 的符号链接 | 15 | 工具 |
| daemon-reload | — | 让 systemd 重新读取所有 unit 文件；改了 unit 后必须跑 | 15 | 工具 |
| drop-in | drop-in override | /etc/systemd/system/服务名.d/*.conf，叠加覆盖包自带 unit 而不改原文件 | 15 | 清单 |
| Restart= | — | unit 字段：no / on-failure / always / on-abnormal，进程退出后是否自动重起 | 15 | 工具 |
| target | target | 一组 unit 的集合，也标记开机走到哪一步；multi-user.target 是服务器默认目标 | 15 | 认识层 |
| socket activation | — | .socket unit：有连接进来才拉起对应服务；省内存 | 15 | 认识层 |
| ExecMainStatus | — | systemctl show 里的上次退出码；0 成功、非 0 失败 | 15 | 工具 |

## 16 日志与观测

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 标准输出 / 标准错误 / 标准输入 | stdout / stderr / stdin | 进程默认的三个输出/输入通道，fd 1 / 2 / 0；stdout 正常结果，stderr 报错 | 16 | 工具 |
| 文件描述符 | file descriptor, fd | 内核给进程打开的每个文件的编号；0/1/2 约定为 stdin/stdout/stderr | 16 | 工具 |
| 重定向 | redirection | 改变命令输出/输入的去向：> 覆盖、>> 追加、2> 错误、< 输入、2>&1 把 stderr 接到 stdout 当前指向处 | 16 | 工具 |
| 管道 | pipe | `\|` 把左命令的 stdout 接到右命令的 stdin；stderr 不进管道除非 `2>&1 \|` | 16 | 工具 |
| grep | — | 按行过滤命令；-i 忽略大小写、-n 行号、-v 反选、-c 计数 | 16 | 工具 |
| /dev/null | — | 丢弃写入内容的特殊文件 | 16 | 工具 |
| journal | systemd journal | systemd 集中收集的服务日志；存 /run/log/journal（易失）或 /var/log/journal（持久） | 16 | 工具 |
| journalctl | — | 检索 journal 的命令；-u 服务、-n 行数、-f 跟踪、-b 本次启动、--since、-p 级别 | 16 | 工具 |
| dmesg | — | 打印内核环形缓冲区的消息；时间戳是开机后秒数 | 16 | 工具 |
| 环形缓冲区 | ring buffer | 固定大小的缓冲，满了新消息覆盖最旧的 | 16 | 认识层 |
| logrotate | — | 定时把日志切分、压缩、删除最旧份的工具；配置在 /etc/logrotate.conf 与 /etc/logrotate.d/ | 16 | 清单 |
| 观测工具分工 | — | ps/top 进程、df/du 磁盘、free 内存、ss/lsof 端口连接、iostat I/O | 16 | 清单 |

## 17 定时与自动化

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| cron | cron daemon | 系统定时任务服务：按 crontab 表到点执行命令；停掉 cron 则所有 crontab 不触发 | 17 | 工具 |
| crontab | — | 当前用户的 cron 表：`crontab -e` 编辑、`crontab -l` 列出；文件在 /var/spool/cron/crontabs/<用户> | 17 | 工具 |
| crontab 五字段 | — | 分 时 日 月 周；`*/5` 步长、`1-5` 范围、`1,15` 列表；日与周是或关系；最小粒度分钟；`%` 要写 `\%` | 17 | 工具 |
| /etc/crontab 与 /etc/cron.d | — | 系统级 cron 表，比用户 crontab 多一个用户名字段；/etc/cron.daily 放脚本即可 | 17 | 工具 |
| anacron | — | 补跑关机期间错过的每日任务（/etc/crontab 里 test -x 分支交给它） | 17 | 认识层 |
| systemd timer | .timer | 触发对应 .service 的定时 unit；一对文件：foo.timer 定时 + foo.service 跑什么 | 17 | 工具 |
| OnCalendar | — | timer 的时间表达式：daily、`*-*-* 03:00:00`、`*:0/5` | 17 | 工具 |
| Persistent | — | timer 字段：关机错过的触发，开机后补跑 | 17 | 工具 |
| at | — | 一次性定时工具；本机未装 | 17 | 认识层 |
| 幂等 | idempotent | 同一操作执行 N 遍与执行 1 遍结果相同 | 17 | 清单 |
| flock | — | 文件锁；`flock -n 锁文件 命令` 拿不到锁立刻退出，防任务重叠 | 17 | 工具 |
| set -e | — | 脚本选项：任一命令返回非 0 就立刻退出 | 17 | 工具 |

## 18 权限模型与最小权限

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| uid / gid | user ID / group ID | 用户和组的数字编号；root 的 uid 是 0 | 18 | 工具 |
| euid | effective uid | 有效 uid；内核判权限只看它；普通进程等于 ruid | 18 | 工具 |
| setuid 位 | setuid bit | 属主执行位上的 s：执行时 euid 变成文件属主 | 18 | 工具 |
| /etc/passwd | — | 用户名单：用户名:密码占位:UID:GID:说明:家目录:shell；所有人可读 | 18 | 工具 |
| /etc/group | — | 组名单：组名:密码占位:GID:成员列表；所有人可读 | 18 | 工具 |
| /etc/shadow | — | 密码哈希；-rw-r----- root shadow，非 root 读不了 | 18 | 工具 |
| 系统用户 | — | shell 为 nologin 的账号（www-data、nobody），给服务用 | 18 | 工具 |
| sudoers | /etc/sudoers | sudo 的规则：用户 主机=(以谁身份) 命令；改前用 visudo | 18 | 工具 |
| visudo | — | 编辑并校验 sudoers 语法的工具 | 18 | 工具 |
| NOPASSWD | — | sudoers 标记：免输密码；风险在该命令是否够窄 | 18 | 清单 |
| capability | cap | 把 root 特权拆成的具名小权力：CAP_NET_BIND_SERVICE、CAP_NET_RAW 等 | 18 | 工具 |
| getcap / setcap | — | 查看/设置文件 capability 的命令 | 18 | 工具 |
| DAC | Discretionary Access Control | 自主访问控制：rwx 位，属主说了算 | 18 | 认识层 |
| MAC | Mandatory Access Control | 强制访问控制：系统级白名单（AppArmor / SELinux） | 18 | 认识层 |
| AppArmor | — | Ubuntu 默认的 MAC，按路径写白名单；aa-status 查看 | 18 | 认识层 |
| SELinux | — | 红帽系 MAC，按标签 | 18 | 认识层 |
| polkit | — | 桌面会话里的授权机制（弹窗输密码） | 18 | 认识层 |
| 最小权限 | least privilege | 每个进程/用户只给工作必需的权限 | 18 | 清单 |

## 19 网络基础

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 网络四层 | — | 地址 → 路由 → DNS → 端口；四道关都对才通 | 19 | 清单 |
| ip addr | — | 看网络接口与地址（`ip -br addr` 简洁）；lo 是回环 | 19 | 工具 |
| 回环 / loopback | lo, 127.0.0.1 | 发往回环的包不出网卡；127.0.0.0/8 全为本机回环地址；localhost 是它在 /etc/hosts 的名字 | 19 | 工具 |
| 子网掩码位数 | /24 (CIDR) | 192.168.204.192/24 表示前 24 位是网络号（掩码 255.255.255.0） | 19 | 工具 |
| 路由表 | routing table, `ip route` | default via 网关是默认路由；没有 default 只能和本网段通信 | 19 | 工具 |
| ip route get | — | 问内核去某地址走哪条路、下一跳与源地址 | 19 | 工具 |
| DNS | Domain Name System | 域名到地址的解析；配置 /etc/resolv.conf 的 nameserver | 19 | 工具 |
| `/etc/hosts` | — | 本地静态名字表，先于 DNS 被查（nsswitch 默认 files dns） | 19 | 工具 |
| getent hosts | — | 按系统真正的解析链路查名字 | 19 | 工具 |
| 端口 | port | 0–65535 的编号，区分同一台机器上的不同服务；1024 以下为特权端口 | 19 | 工具 |
| ss -tln | socket statistics | 列出 TCP 监听：-t、-l、-n、-p | 19 | 工具 |
| 0.0.0.0 | — | 通配监听地址：本机所有 IPv4 地址都可连；与 127.0.0.1 相对 | 19 | 工具 |
| ping | ICMP echo | 测 IP 层可达；禁 ICMP 时不通不等于断网；通也不代表端口有服务 | 19 | 工具 |
| curl -v | — | 输出请求卡在哪一阶段：resolved → Trying → Established | 19 | 工具 |
| nc | netcat | 探测端口连通性：`nc -z 主机 端口` | 19 | 工具 |
| netns | network namespace | 隔离的一整套网络配置（网卡、地址、路由、端口）；`ip netns list` | 19 | 认识层 |

## 20 防火墙与暴露面

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 暴露面 | attack surface | 一台机器上所有能被外部访问的入口；网络层面看就是监听端口 | 20 | 清单 |
| netfilter | — | Linux 内核里的数据包过滤框架，防火墙规则落在它上面 | 20 | 认识层 |
| nftables | nft | netfilter 的现代规则工具：table → chain → rule；`nft list ruleset` | 20 | 工具 |
| iptables | — | 旧的防火墙命令，Ubuntu 上通常跑在 nftables 后端上 | 20 | 认识层 |
| chain / hook | input, output, forward | 链挂在 hook 上；input 是进入本机的包 | 20 | 工具 |
| policy | drop / accept | 链的默认策略：没匹配到规则时丢掉还是放行 | 20 | 工具 |
| ufw | Uncomplicated Firewall | Ubuntu 的防火墙前端：default deny incoming、allow 22/tcp、enable | 20 | 工具 |
| drop / reject | — | 丢包静默（对方超时）vs 回错误（立刻失败） | 20 | 工具 |
| conntrack | connection tracking | 记着连接状态；`ct state established,related accept` 放行回包 | 20 | 认识层 |
| fail2ban | — | 读日志，同一 IP 失败 N 次自动封禁一段时间 | 20 | 清单 |
| 云安全组 | security group | 云厂商在 VM 外的防火墙；与主机防火墙两层 | 20 | 认识层 |

## 21 反向代理与证书

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 反向代理 | reverse proxy | 替服务端接客的代理：对外一个入口，按域名/路径把请求转发给内部服务 | 21 | 工具 |
| 正向代理 | forward proxy | 替客户端出网的代理（浏览器代理设置、HTTPS_PROXY） | 21 | 认识层 |
| nginx | — | 常用 Web 服务器 / 反向代理软件 | 21 | 工具 |
| server 块 | server | nginx 配置里一个站点：listen 地址端口、server_name 域名、location | 21 | 工具 |
| location / proxy_pass | — | location 匹配路径；proxy_pass 把请求转给后端（http://127.0.0.1:8080） | 21 | 工具 |
| root / try_files | — | 静态文件：root 指定根目录，try_files 依次尝试路径，最后 404 | 21 | 工具 |
| 代理头 | Host, X-Real-IP, X-Forwarded-For, X-Forwarded-Proto | nginx 转发时加给后端的头，告知原域名 / 客户端 IP / 原协议 | 21 | 工具 |
| TLS / HTTPS | Transport Layer Security | 在 HTTP 下垫的加密与身份层；HTTPS = HTTP over TLS | 21 | 认识层 |
| TLS 终止 | TLS termination | 加密在反向代理处解开，代理到后端走明文（回环） | 21 | 认识层 |
| 证书 | X.509 certificate | 包含域名（SAN）、公钥、有效期、签发者与签名 | 21 | 认识层 |
| CA | Certificate Authority | 证书颁发机构；根证书预装在系统/浏览器里 | 21 | 认识层 |
| 证书链 | certificate chain | 叶证书 ← 中间 CA ← 根 CA，逐级签名验证 | 21 | 认识层 |
| SNI | Server Name Indication | TLS 握手时客户端带上域名，服务器据此选证书 → 同 IP 多网站 | 21 | 认识层 |
| Let's Encrypt | ACME | 免费公共 CA；通过 ACME 验证域名所有权，签发 90 天证书 | 21 | 认识层 |
| certbot | — | Let's Encrypt 客户端：certbot --nginx -d 域名；装 timer 自动续期 | 21 | 工具 |
| 自签证书 | self-signed | 自己签自己的证书（issuer=subject），浏览器不认，仅测试/内网 | 21 | 认识层 |

## 22 域名与可达性

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 域名层级 | DNS hierarchy | 根 → TLD（.com）→ 二级域（example.com）→ 子域（www）；FQDN 末尾带点 | 22 | 认识层 |
| 注册商 | registrar | 买域名、续费、改 NS 的地方 | 22 | 认识层 |
| NS 记录 | nameserver record | 把域名委派给哪家 DNS 服务器 | 22 | 认识层 |
| 解析链 | stub → recursive → authoritative | 程序 stub 按 nsswitch/resolv.conf 问递归解析器，递归再逐级问根/TLD/权威 | 22 | 工具 |
| A 记录 | address | 域名 → IPv4 地址 | 22 | 工具 |
| AAAA 记录 | — | 域名 → IPv6 地址 | 22 | 工具 |
| CNAME | canonical name | 域名 → 另一个域名（别名）；只能指域名不能指 IP | 22 | 工具 |
| MX / TXT | — | 邮件服务器 / 任意文本（验证、SPF） | 22 | 认识层 |
| TTL | Time To Live | 记录在缓存里的存活秒数；改解析要等 TTL 过期 | 22 | 工具 |
| 泛解析 | wildcard | `*.example.com` 匹配所有未单独配的子域 | 22 | 认识层 |
| getent ahosts | — | 列出系统解析出的全部地址（A+AAAA）；getent hosts 只给少量 | 22 | 工具 |
| resolvectl query | — | 向本机 systemd-resolved 查名字，显示地址、耗时、数据来源 | 22 | 工具 |
| dig | domain information groper | DNS 查询工具（dnsutils 包）；可按类型查、@8.8.8.8 换解析器；不走 /etc/hosts | 22 | 工具 |
| 四段追查 | — | 解析 → IP 对不对 → 端口 → TLS/应用；逐段排除 | 22 | 清单 |

## 23 存储与挂载

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 挂载 | mount | 把一个文件系统接到目录上；该目录是挂载点 | 23 | 工具 |
| 挂载点 | mount point | 挂载的目录；原有内容会被遮住；同一挂载点同时只挂一个 | 23 | 工具 |
| 块设备 | block device | /dev/sda、/dev/sda1 等；sd + 字母 + 分区号 | 23 | 工具 |
| 文件系统 | filesystem | ext4、xfs、btrfs、tmpfs 等 | 23 | 认识层 |
| lsblk -f | — | 列出块设备：类型、大小、UUID、挂载点 | 23 | 工具 |
| findmnt | — | 按挂载点列出来源、类型、选项；-l 平铺、-o 选列 | 23 | 工具 |
| df / du | — | df 文件系统层容量/inode；du 目录层占用（-x -h -d） | 23 | 工具 |
| /etc/fstab | filesystem table | 开机自动挂载表；六列：设备、挂载点、类型、选项、dump、pass | 23 | 工具 |
| UUID | — | 文件系统的唯一 ID；lsblk -f / blkid 查；fstab 用它替代设备名 | 23 | 工具 |
| nofail | — | fstab 选项：设备不存在也不影响开机 | 23 | 清单 |
| noexec / nosuid / nodev | — | 挂载加固选项：禁执行、忽略 setuid、不认设备文件 | 23 | 清单 |
| errors=remount-ro | — | ext4 选项：出错时自动重挂为只读 → 只读根 | 23 | 工具 |
| 只读根 | read-only root | 根挂载为 ro，写操作报 Read-only file system；dmesg 找因 → fsck（不能对读写挂载跑）→ 挂回 | 23 | 清单 |
| inode 满 | — | df -i 用尽的满：空间还有但建不了文件（海量小文件） | 23 | 工具 |
| 已删未释放 | deleted but open | 进程仍开着已删文件句柄，df 不降；lsof +L1 查；重启进程 | 23 | 工具 |
| umount busy | — | 有进程占用挂载点；lsof +f -- / fuser 查 | 23 | 工具 |
| 扩容 | growpart / resize2fs / xfs_growfs | 扩盘 → growpart 扩分区 → resize2fs 或 xfs_growfs 扩文件系统 | 23 | 清单 |

## 24 备份与恢复演练

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 3-2-1 原则 | 3-2-1 rule | 3 份拷贝、2 种介质、1 份异地 | 24 | 清单 |
| 快照 | snapshot | 某一时刻的副本；与备份不同，常不异地 | 24 | 认识层 |
| 全量 / 增量 / 差异 | full / incremental / differential | 完整备份 / 仅变化自上次 / 仅变化自上次全量 | 24 | 认识层 |
| rsync | — | 目录同步（增量）；`-a` 归档、`--delete` 镜像删除、`--dry-run -v` 预演 | 24 | 工具 |
| 镜像 | mirror | rsync --delete 的结果：目标与源完全一致，源删它也删；不是带历史的备份 | 24 | 清单 |
| tar | — | 打包归档：`-czf` 创建、`-tzf` 列表、`-xzf` 解包 | 24 | 工具 |
| sha256sum | — | 算校验和 / `-c` 校验：证明文件没被改动或损坏 | 24 | 工具 |
| gzip -t | — | 检验压缩流是否完好（exit 0/1） | 24 | 工具 |
| borg / restic | — | 加密、去重、多版本快照的备份工具；init/backup/snapshots/check/restore/forget | 24 | 清单 |
| 恢复演练 | restore drill | 解包到临时目录 → diff -r / 校验和 → 记录；备份价值的唯一标准 | 24 | 清单 |

## 25 资源与稳定性

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| cgroup | control group | 内核机制：把进程分组统计与限额；systemd 每个 unit 是一个 cgroup（v2） | 25 | 工具 |
| cgroup 控制器 | controllers | /sys/fs/cgroup/cgroup.controllers：cpuset cpu io memory hugetlb pids rdma | 25 | 认识层 |
| MemoryMax | — | unit 字段：整组内存硬上限；超了组内 OOM | 25 | 工具 |
| CPUQuota | — | unit 字段：CPU 配额，如 50% = 半个核 | 25 | 工具 |
| TasksMax | — | unit 字段：该组最多进程/线程数 | 25 | 工具 |
| systemd-cgtop | — | 按 cgroup 实时排行（与 top 按进程相对） | 25 | 工具 |
| systemd-cgls | — | 看 cgroup 树（slice → service/scope → 进程） | 25 | 工具 |
| swap | — | 磁盘上的内存溢出区；swapon --show 看；swappiness 默认 60 | 25 | 工具 |
| available | — | free -h 的列：还能给新程序用的内存估计；读内存看它不看 free | 25 | 工具 |
| load average | — | uptime 的三个数：1/5/15 分钟平均负载；与 nproc 核数比；含 D 状态等待 | 25 | 工具 |
| 磁盘写满阈值 | — | df 到 95% 就该处理（当场选取的经验阈值）；连锁：日志/服务/ssh/fs | 25 | 清单 |
| 监控最小集 | — | uptime、free -h、df -h/-i、systemctl --failed、journalctl -p err、top/cgtop | 25 | 清单 |

## 26 分层排障法

| 概念 | 英文 / 缩写 | 定义 | 首次出现 | 理解层次 |
|---|---|---|---|---|
| 检查序列 | triage sequence | 症状 → 入口 → 层 → 命令 + 期望值；每步不符则深挖该层 | 26 | 工具 |
| 三个入口 | — | 进不去系统 / 进得去但服务不对 / 服务在但连不上 | 26 | 清单 |
| 工具会骗你 | — | 两条命令矛盾时先查工具的输入（如 curl 读 http_proxy） | 26 | 清单 |
