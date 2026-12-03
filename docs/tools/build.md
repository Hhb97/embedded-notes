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

## 四、版本与可追溯

- 编译时把 Git commit hash 写进固件常量，启动时可通过串口读出；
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
