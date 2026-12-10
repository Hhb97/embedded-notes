---
level: 基础
tags: [CMake, Makefile, Git, 构建系统, 版本管理]
summary: 嵌入式工程的构建与版本管理：Makefile/CMake 管什么、Git 该忽略什么、如何让编译结果与提交一一对应。
---

# 构建：CMake、Makefile 与 Git

> [!ABSTRACT] 一句话版本
> - 构建系统负责把源码、头文件路径与链接脚本组织成可重复的命令；IDE 工程文件不该是唯一真相。
> - Git 里要提交源码与配置，忽略编译产物、烧录固件和 IDE 临时文件。
> - 固件版本要能回溯到代码提交，现场问题才查得清。

## 一、Makefile 解决什么

一个最小 Makefile 至少需要：编译器、编译选项、头文件路径、源文件列表、链接脚本与烧录目标。

```make
CC = arm-none-eabi-gcc
CFLAGS = -mcpu=cortex-m3 -mthumb -Os
all: firmware.elf
firmware.elf: main.c
	$(CC) $(CFLAGS) -T linker.ld main.c -o $@
```

重点是**增量构建**：只重编改过的文件，省时间也让依赖关系显式化。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从提交到现场固件的可追溯链路">
<text class="ts" x="380" y="24" text-anchor="middle">可重复构建是工程化的第一步</text>
<rect class="b1" x="25" y="68" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="120" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="155" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="315" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="475" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="625" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">源码 / 配置</text>
<text class="ts" x="90" y="101" text-anchor="middle" dominant-baseline="middle">纳入 Git</text>
<text class="ts" x="250" y="82" text-anchor="middle" dominant-baseline="middle">构建系统</text>
<text class="ts" x="250" y="101" text-anchor="middle" dominant-baseline="middle">Make / CMake</text>
<text class="ts" x="410" y="82" text-anchor="middle" dominant-baseline="middle">固件 elf/hex</text>
<text class="ts" x="410" y="101" text-anchor="middle" dominant-baseline="middle">构建产物</text>
<text class="ts" x="565" y="82" text-anchor="middle" dominant-baseline="middle">版本号</text>
<text class="ts" x="565" y="101" text-anchor="middle" dominant-baseline="middle">commit hash</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">现场</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">可追溯</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">源码进 Git · 产物不进 Git · 固件带 commit hash</text>
</svg>
<figcaption>图 1：从提交到现场固件的可追溯链路</figcaption>
</figure>

## 二、CMake 适合什么

跨 IDE、跨平台的工程更适合 CMake。它能生成 Makefile、Ninja 或 Keil 工程文件。

典型做法：用 CMake 管理源文件列表与编译定义，IDE 工程文件作为生成物，不手工维护两份。

## 三、Git 忽略什么

```gitignore
build/
*.axf
*.hex
*.bin
*.map
Debug/
.vscode/
```

需要提交的是：源码、头文件、启动文件、链接脚本、`platformio.ini` / `CMakeLists.txt`、CubeMX 配置 `.ioc`。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：固件工程里该提交和该忽略的文件">
<text class="th" x="380" y="30" text-anchor="middle">判断标准：能不能由别的文件重新生成</text>
<rect class="b2" x="36" y="56" width="340" height="190" rx="10"/>
<text class="tb" x="206" y="80" text-anchor="middle" dominant-baseline="middle">要提交（人写的 / 决定结果的）</text>
<text class="ts" x="206" y="110" text-anchor="middle" dominant-baseline="middle">源码与头文件 .c / .h</text>
<text class="ts" x="206" y="136" text-anchor="middle" dominant-baseline="middle">启动文件、链接脚本 .ld / .sct</text>
<text class="ts" x="206" y="162" text-anchor="middle" dominant-baseline="middle">构建脚本 Makefile / CMakeLists</text>
<text class="ts" x="206" y="188" text-anchor="middle" dominant-baseline="middle">platformio.ini、CubeMX 的 .ioc</text>
<text class="ts" x="206" y="214" text-anchor="middle" dominant-baseline="middle">用到的第三方库源码或版本号</text>
<rect class="b4" x="384" y="56" width="340" height="190" rx="10"/>
<text class="tb" x="554" y="80" text-anchor="middle" dominant-baseline="middle">要忽略（能重新生成的）</text>
<text class="ts" x="554" y="110" text-anchor="middle" dominant-baseline="middle">编译产物 .o / .elf / .hex / .bin</text>
<text class="ts" x="554" y="136" text-anchor="middle" dominant-baseline="middle">构建目录 build / Debug / Release</text>
<text class="ts" x="554" y="162" text-anchor="middle" dominant-baseline="middle">IDE 个人配置与窗口状态</text>
<text class="ts" x="554" y="188" text-anchor="middle" dominant-baseline="middle">.map / .lst 等中间报告</text>
<text class="ts" x="554" y="214" text-anchor="middle" dominant-baseline="middle">本地路径、密钥、串口号配置</text>
<rect class="bg" x="40" y="260" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="277" text-anchor="middle" dominant-baseline="middle">例外：发布出去的那一版 .bin 和 .map 要单独归档，不进仓库但要留得住</text>
</svg>
<figcaption>图 2：一条判断线就够——这个文件丢了，能不能用仓库里剩下的东西原样造回来</figcaption>
</figure>

判断标准只有一条：**这个文件丢了，能不能用仓库里剩下的东西原样造回来？**能，就忽略；不能，就提交。

按这条线一验就清楚：`.o` 和 `.elf` 能重新编出来，忽略；链接脚本决定内存布局、丢了编出来的固件就不一样，必须提交；CubeMX 的 `.ioc` 是生成代码的源头，也必须提交。

有一类特别容易漏：**第三方库**。如果只在文档里写「用了 FreeRTOS v10.4」，而不把源码或精确版本锁进仓库，两年后再编译大概率编不出同样的固件。要么直接提交源码，要么用 submodule / 包管理锁住版本号。

> [!IMPORTANT] 发布版的 .bin 和 .map 要单独归档
> 它们不进仓库（会把仓库撑大、且每次编译都变），但必须留得住。现场拿到的只有一个版本号，你得能凭它找回当时的 `.map` 去查地址。常见做法是按版本号存到制品库或共享盘，和 Git tag 一一对应。

## 四、版本与可追溯

- 编译时把 Git commit hash 写进固件常量，启动时可通过串口读出；

具体做法是让构建脚本把 hash 当宏传进去，源码里不写死：

```makefile
GIT_HASH := $(shell git rev-parse --short HEAD)
DIRTY    := $(shell git diff --quiet || echo -dirty)
CFLAGS   += -DFW_VERSION=\"$(GIT_HASH)$(DIRTY)\"
```

那个 `-dirty` 后缀很关键：它标记「编译时工作区还有没提交的改动」。现场拿到一个带 dirty 的固件，就知道这一版**无法从仓库复现**，省得照着 hash 去 checkout 然后发现对不上。

> [!IMPORTANT] 版本号要能被程序自己读出来
> 写在文档里、贴在外壳上的版本号都会和实物脱节。真正可靠的是固件启动时打印，或者提供一条查询命令。现场支持的第一句话永远是「你那台是什么版本」，这一句能不能快速回答，决定了后面排查的效率。

- 发布标签用 `v1.2.0` 这类语义化版本；
- 现场固件与提交一一对应，才能定位“这批设备跑的是哪版代码”。

> [!NOTE] 不要只靠日期命名固件
> 同一天可能编译多次；commit hash 才是唯一标识。

## 例子：把 commit hash 编进固件

Makefile 里生成头文件：

```make
HASH := $(shell git rev-parse --short HEAD)
echo '#define FW_HASH "$(HASH)"' > build/version.h
```

固件启动时通过串口打印 `FW_HASH`，现场返修时读出这个字符串，就能确定设备运行的是哪次提交。比 `v1.2_final_2.hex` 这类文件名可靠得多。

## 深化：链接脚本也要进版本库

- 链接脚本决定内存布局，改它等于改硬件行为，必须可 diff。
- CubeMX 重新生成代码可能覆盖手写配置，提交前要检查差异。
- 不同优化等级生成的固件行为可能不同，发布配置要固定。

> [!TIP] 固件版本号写进代码
> 现场返修时，能读出 commit hash 比看文件名可靠得多。

## 进阶：可复现构建

“同样的代码编译出不同的固件”通常来自三个来源：时间戳、未固定依赖、编译器版本。

可复现构建的做法：

- 固定工具链版本并在 CI 中锁定；
- 禁止把 `__DATE__` / `__TIME__` 写进固件，或允许用环境变量覆盖；
- 生成物按内容哈希命名，而不是按时间命名；
- 提交 `map` 文件作为发布附件，便于现场定位。

做到这一步后，用户报的固件版本号可以直接对应到一次确定的构建产物。

## 常见坑

1. 把 hex/bin 提交到 Git
2. IDE 临时文件全部入库
3. 链接脚本不在版本库里
4. 只按日期命名固件
5. Makefile 与 IDE 工程各维护一份源文件列表

## 自测题

> [!QUESTION] Makefile 在嵌入式工程里解决什么？
> 组织编译选项、头文件路径、链接脚本与烧录命令，并实现增量构建，让构建可重复。

> [!QUESTION] Git 中应该忽略哪些文件？
> 编译产物（axf/hex/bin/map）、构建目录、IDE 临时文件；源码、启动文件、链接脚本与配置应提交。

> [!QUESTION] 为什么固件里要写 commit hash？
> 现场固件与代码提交一一对应，出现问题时才能确定跑的是哪一版代码。

> [!QUESTION] CMake 相比手写 Makefile 的优势是什么？
> 跨平台、可生成多种构建系统文件，适合跨 IDE 与多目标工程；源文件列表只需维护一份。
