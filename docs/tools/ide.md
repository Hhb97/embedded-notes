---
level: 基础
tags: [Keil, VSCode, PlatformIO, 工具链, 编译]
summary: Keil MDK 与 VSCode + PlatformIO 的取舍：编译、烧录、调试分别由谁负责，以及新建工程要检查什么。
---

# Keil、VSCode 与 PlatformIO

> [!ABSTRACT] 一句话版本
> - IDE 只是外壳：真正工作的是编译器、链接器、烧录工具和调试器。
> - Keil 对 51 与 STM32 支持成熟、调试体验稳；VSCode + PlatformIO 跨平台、依赖管理更清晰。
> - 新建工程先确认芯片型号、时钟与烧录算法，比先写代码更重要。

## 一、工具链的四段

| 阶段 | 输入 | 输出 | 常见工具 |
| --- | --- | --- | --- |
| 预处理/编译 | `.c` `.h` | `.o` | armcc / armclang / gcc |
| 链接 | `.o` + 启动文件 | `.elf` / `.axf` | 链接脚本决定内存布局 |
| 转换 | `.elf` | `.hex` / `.bin` | objcopy / fromelf |
| 烧录 | `.hex` / `.bin` | 芯片 Flash | ST-Link / J-Link / 串口 |

理解这四段，才能判断「编译过了但烧不进去」是哪一环的问题。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：从源码到烧录文件，每一步产出什么">
<text class="th" x="380" y="30" text-anchor="middle">每一步的产物，决定了出错时该看哪个文件</text>
<rect class="b1" x="30" y="62" width="110" height="46" rx="9"/>
<text class="ts" x="85" y="85" text-anchor="middle" dominant-baseline="middle">.c / .h</text>
<line class="la" x1="140" y1="85" x2="166" y2="85" marker-end="url(#arr-a)"/>
<rect class="b2" x="170" y="62" width="110" height="46" rx="9"/>
<text class="ts" x="225" y="85" text-anchor="middle" dominant-baseline="middle">.o 目标文件</text>
<line class="la" x1="280" y1="85" x2="306" y2="85" marker-end="url(#arr-a)"/>
<rect class="b3" x="310" y="62" width="130" height="46" rx="9"/>
<text class="ts" x="375" y="85" text-anchor="middle" dominant-baseline="middle">.elf 带调试信息</text>
<line class="la" x1="440" y1="85" x2="466" y2="85" marker-end="url(#arr-a)"/>
<rect class="b5" x="470" y="62" width="130" height="46" rx="9"/>
<text class="ts" x="535" y="85" text-anchor="middle" dominant-baseline="middle">.hex / .bin</text>
<line class="la" x1="600" y1="85" x2="626" y2="85" marker-end="url(#arr-a)"/>
<rect class="b1" x="630" y="62" width="100" height="46" rx="9"/>
<text class="ts" x="680" y="85" text-anchor="middle" dominant-baseline="middle">烧进芯片</text>
<text class="ts" x="155" y="130" text-anchor="middle">编译</text>
<text class="ts" x="295" y="130" text-anchor="middle">链接</text>
<text class="ts" x="455" y="130" text-anchor="middle">objcopy</text>
<text class="ts" x="615" y="130" text-anchor="middle">下载</text>
<rect class="bg" x="30" y="150" width="350" height="86" rx="9"/>
<text class="tb" x="205" y="172" text-anchor="middle" dominant-baseline="middle">报错在哪一步</text>
<text class="ts" x="205" y="196" text-anchor="middle" dominant-baseline="middle">undefined reference → 链接步</text>
<text class="ts" x="205" y="218" text-anchor="middle" dominant-baseline="middle">语法 / 类型错误 → 编译步</text>
<rect class="bg" x="400" y="150" width="330" height="86" rx="9"/>
<text class="tb" x="565" y="172" text-anchor="middle" dominant-baseline="middle">调试要用哪个文件</text>
<text class="ts" x="565" y="196" text-anchor="middle" dominant-baseline="middle">.elf 才有符号表和行号</text>
<text class="ts" x="565" y="218" text-anchor="middle" dominant-baseline="middle">.bin 只有裸数据，无法反查</text>
<rect class="bg" x="40" y="250" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="268" text-anchor="middle" dominant-baseline="middle">链接脚本决定代码和数据落在哪个地址，它是 .elf 这一步的关键输入</text>
<text class="ts" x="380" y="286" text-anchor="middle" dominant-baseline="middle">烧录给芯片的是 .bin，但定位问题要留着对应那一版的 .elf 和 .map</text>
</svg>
<figcaption>图 2：四段流水线。看懂报错属于哪一段，能省掉大半查错时间</figcaption>
</figure>

知道产物属于哪一段，报错就好读了：**`undefined reference` 一定是链接步**（编译器认得这个符号的声明，但没人提供定义），而类型不匹配、少分号这类是编译步。把这两类分开，就不会对着编译错误去翻链接脚本。

另一个常被忽略的点：**烧进芯片的是 `.bin`，但能用来定位问题的是 `.elf` 和 `.map`**。`.bin` 只有裸数据，没有符号表也没有行号信息。所以每发布一版固件，都要把对应那一版的 `.elf` 和 `.map` 一起归档——半年后现场报一个 HardFault，你需要的正是当时那份。

> [!TIP] 先让命令行能编过
> IDE 把四段都藏在一个「Build」按钮后面，出问题时看不出卡在哪。用 Makefile 或 CMake 手动走一遍，每一步的输入输出都摆在眼前，以后无论换哪个 IDE 都知道它在替你做什么。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从源码到目标板的四段，问题定位要先确定卡在哪一段">
<text class="ts" x="380" y="24" text-anchor="middle">IDE 不同，工具链的逻辑相同</text>
<rect class="b1" x="25" y="68" width="135" height="46" rx="9"/>
<rect class="b2" x="190" y="68" width="135" height="46" rx="9"/>
<rect class="b3" x="355" y="68" width="135" height="46" rx="9"/>
<rect class="b5" x="520" y="68" width="110" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="160" y1="91" x2="190" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="325" y1="91" x2="355" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="490" y1="91" x2="520" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="630" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="92" y="82" text-anchor="middle" dominant-baseline="middle">源码</text>
<text class="ts" x="92" y="101" text-anchor="middle" dominant-baseline="middle">.c / .h</text>
<text class="ts" x="257" y="82" text-anchor="middle" dominant-baseline="middle">编译链接</text>
<text class="ts" x="257" y="101" text-anchor="middle" dominant-baseline="middle">.elf / .axf</text>
<text class="ts" x="422" y="82" text-anchor="middle" dominant-baseline="middle">格式转换</text>
<text class="ts" x="422" y="101" text-anchor="middle" dominant-baseline="middle">.hex / .bin</text>
<text class="ts" x="575" y="82" text-anchor="middle" dominant-baseline="middle">烧录</text>
<text class="ts" x="575" y="101" text-anchor="middle" dominant-baseline="middle">ST-Link</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">运行</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">目标板</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">型号 · 时钟 · 烧录算法 · 链接脚本，是新建工程四项必查</text>
</svg>
<figcaption>图 1：从源码到目标板的四段，问题定位要先确定卡在哪一段</figcaption>
</figure>

## 二、Keil MDK 适合什么

51 用 Keil C51，STM32 用 Keil MDK（ARM 版）。优点是安装即用、设备库齐全、调试外设寄存器方便。

注意 License 与设备支持包版本；团队协作时要把 `.uvprojx` 与 `RTE` 配置一起纳入版本管理。

## 三、VSCode + PlatformIO

PlatformIO 用 `platformio.ini` 描述平台、板型、框架与依赖，跨平台一致性好。

```ini
[env:bluepill_f103c8]
platform = ststm32
board = bluepill_f103c8
framework = stm32cube
upload_protocol = stlink
```

缺点是首次下载工具链较慢，外设寄存器视图不如 Keil 直观；两者混用时要注意工程文件不要互相覆盖。

## 四、新建工程的检查清单

- 芯片型号与 Flash/RAM 容量是否匹配；
- 系统时钟配置与实际晶振是否一致；
- 调试接口（SWD/JTAG）引脚是否被占用；
- 烧录算法是否选择了正确的 Flash 扇区；
- 链接脚本里的栈/堆大小是否满足需求。

## 例子：从零编译一个 STM32 工程

用 PlatformIO 的最小流程：

```bash
pio project init --board bluepill_f103c8
# 把 main.c 放进 src/
pio run                 # 编译，生成 .pio/build/.../firmware.elf
pio run -t upload       # 通过 ST-Link 烧录
pio device monitor      # 打开串口监视器
```

`pio run` 报错先看芯片型号和框架是否匹配；烧录失败先看 ST-Link 是否被识别、SWD 引脚是否被占用。

## 深化：编译过了不等于能跑

- 链接脚本决定代码和数据放在哪，配置错了程序会跑飞。
- 启动文件负责栈指针与中断向量表，换系列必须匹配。
- 优化等级改变时序行为，调试时用 -O0、量产时再评估优化。

> [!TIP] 先建最小工程
> 只点灯的最小工程能跑，再逐步加外设，出问题范围小得多。

## 进阶：编译选项对行为的影响

同一个源码，不同编译选项可能表现不同：

- `-O0` 便于调试，但栈占用大、时序慢；
- `-Os` 代码小，但编译器可能合并重复逻辑，改变时序；
- `-flto` 跨文件优化，可能删掉你以为存在的函数；
- 浮点 `-ffast-math` 会改变数值结果。

进阶做法是**固定两套构建配置**：Debug 用于定位，Release 用于发布，且发布前必须用 Release 配置跑一遍完整回归。现场问题复现不了时，先确认构建配置是否一致。

## 常见坑

1. 芯片型号选错导致 Flash 算法不匹配
2. 时钟配置与实际晶振不一致
3. SWD 引脚被代码占用
4. 团队工程文件不完整
5. 栈大小沿用模板从不检查

## 自测题

> [!QUESTION] 嵌入式工具链分为哪几段？
> 编译、链接、格式转换、烧录；定位问题时要先确定是哪一段失败。

> [!QUESTION] Keil 与 PlatformIO 各适合什么？
> Keil 安装即用、寄存器调试方便，适合 51 与 STM32 快速开发；PlatformIO 跨平台、依赖描述清晰，适合工程化管理。

> [!QUESTION] 新建 STM32 工程要检查什么？
> 芯片型号与容量、系统时钟与晶振、调试引脚、烧录算法、链接脚本中的栈堆大小。

> [!QUESTION] 为什么编译通过程序仍可能跑飞？
> 链接脚本或启动文件不匹配、栈空间不足、时钟配置错误等都不会被编译器发现。
