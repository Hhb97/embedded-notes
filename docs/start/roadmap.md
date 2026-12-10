---
level: 基础
tags: [学习路线, 工具链, 51, STM32, 单片机]
summary: 一条从 51 到 STM32 的嵌入式学习路线：先建立时序与寄存器的直觉，再补外设、中断、RTOS 与工程化，最后落到三个小项目。
---

# 学习路线与工具链

> [!ABSTRACT] 一句话版本
> - 先用 51 把「程序在硬件上怎么跑」看透，再用 STM32 学现代 MCU 的时钟树、HAL、DMA 与 RTOS。
> - 每篇都按「解决什么问题 → 最小可用写法 → 原理图/时序图 → 常见坑 → 自测题」展开。
> - 不追芯片型号：寄存器名字会变，时序、中断、总线与调试方法不会变。

## 一、为什么从 51 开始

51 的资源少、结构直观：一个内核、几个 IO、两个定时器、一个串口。你能把每一根线、每一个寄存器都对应到代码上。在这个阶段建立的概念——**时序、寄存器、中断、时钟**——在 STM32 上只是规模变大，本质没有变。

如果直接上手 STM32，HAL 库会替你做太多事：引脚初始化、时钟使能、中断注册都藏在函数调用里。出问题时你不知道该看原理图、看寄存器，还是看库配置。

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：嵌入式的四层模型，学习与排查都从最底层开始">
<text class="th" x="380" y="30" text-anchor="middle">四层模型：学习顺序和排查顺序其实是同一个</text>
<rect class="b5" x="120" y="52" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="71" text-anchor="middle" dominant-baseline="middle">应用层：业务逻辑、状态机</text>
<rect class="b3" x="120" y="96" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="115" text-anchor="middle" dominant-baseline="middle">驱动层：把外设包成函数</text>
<rect class="b2" x="120" y="140" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="159" text-anchor="middle" dominant-baseline="middle">寄存器层：地址与位</text>
<rect class="b1" x="120" y="184" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="203" text-anchor="middle" dominant-baseline="middle">硬件层：电源、时钟、引脚</text>
<text class="ts" x="90" y="46" text-anchor="middle">① 学习顺序</text>
<line class="la" x1="90" y1="214" x2="90" y2="58" marker-end="url(#arr-a)"/>
<text class="ts" x="670" y="46" text-anchor="middle">② 排查顺序</text>
<line class="la" x1="670" y1="214" x2="670" y2="58" marker-end="url(#arr-a)"/>
<rect class="bg" x="40" y="236" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="254" text-anchor="middle" dominant-baseline="middle">两个顺序都是从下往上：先确认电源和时钟，再谈寄存器，最后才怀疑业务逻辑</text>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">初学者最常犯的错，是一上来就改应用层代码，而问题出在最底下那一层</text>
</svg>
<figcaption>图 2：四层模型。学的时候自下而上搭，查问题的时候也自下而上排除</figcaption>
</figure>

把嵌入式切成四层，学习路线和排查路线就都清楚了。

**学的时候自下而上搭。** 不知道引脚上实际是几伏，就看不懂寄存器那一位为什么要置 1；不知道寄存器怎么回事，就只能把 HAL 函数当咒语背。51 的价值在于它的四层叠得很薄，你能一眼看到底。

**查问题的时候也自下而上排除。** 「灯不亮」这句话在四层上有四种原因：电源没到位、时钟没使能、寄存器配错、逻辑压根没走到那一行。初学者最常犯的错是一上来就改应用层代码，改了半天发现是晶振没起振。

这条习惯值得从第一天养成：**先量电压，再看时钟，然后读寄存器，最后才怀疑自己的代码。**

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：四个阶段，每阶段都要能独立跑通一个小项目再往前走">
<text class="ts" x="380" y="24" text-anchor="middle">概念在 51 上建立，在 STM32 上扩展</text>
<rect class="b1" x="25" y="60" width="150" height="46" rx="9"/>
<rect class="b2" x="210" y="60" width="150" height="46" rx="9"/>
<rect class="b3" x="395" y="60" width="150" height="46" rx="9"/>
<rect class="b5" x="580" y="60" width="155" height="46" rx="9"/>
<line class="l" x1="175" y1="83" x2="210" y2="83" marker-end="url(#arr)"/>
<line class="l" x1="360" y1="83" x2="395" y2="83" marker-end="url(#arr)"/>
<line class="l" x1="545" y1="83" x2="580" y2="83" marker-end="url(#arr)"/>
<text class="ts" x="100" y="74" text-anchor="middle" dominant-baseline="middle">① 51 打底</text>
<text class="ts" x="100" y="93" text-anchor="middle" dominant-baseline="middle">时序 / 寄存器 / 中断</text>
<text class="ts" x="285" y="74" text-anchor="middle" dominant-baseline="middle">② 51 外设</text>
<text class="ts" x="285" y="93" text-anchor="middle" dominant-baseline="middle">串口 / 总线 / 显示</text>
<text class="ts" x="470" y="74" text-anchor="middle" dominant-baseline="middle">③ STM32</text>
<text class="ts" x="470" y="93" text-anchor="middle" dominant-baseline="middle">时钟树 / DMA / HAL</text>
<text class="ts" x="657" y="74" text-anchor="middle" dominant-baseline="middle">④ 工程化</text>
<text class="ts" x="657" y="93" text-anchor="middle" dominant-baseline="middle">RTOS / 调试 / 发布</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">51 学「为什么」 · STM32 学「怎么做大」 · 工具链贯穿全程</text>
</svg>
<figcaption>图 1：四个阶段，每阶段都要能独立跑通一个小项目再往前走</figcaption>
</figure>

## 二、四个学习阶段

| 阶段 | 内容 | 你能做到什么 |
| --- | --- | --- |
| ① 打底 | C 语言与硬件基础、51 最小系统 | 看懂原理图，点亮 LED，读出按键 |
| ② 核心 | 51 定时器、中断、串口、总线 | 写出非阻塞程序，和 PC 通信 |
| ③ STM32 | 时钟树、GPIO、NVIC、定时器、DMA、ADC | 用现代 MCU 做多外设项目 |
| ④ 工程 | RTOS、调试工具、构建与 Bootloader | 定位现场问题，做出可维护的固件 |

这四段的难度不是均匀的。真正卡人的是 **① 到 ② 的那道坎**：从「写一段代码让灯亮」变成「让好几件事同时进行而互不干扰」。具体表现就是能不能戒掉 `delay_ms()`——用阻塞延时时，程序只能一件事做完再做下一件；改用定时器 tick 加状态机之后，串口、按键、显示才能真正并行。这一步没迈过去，后面学 RTOS 只会觉得「概念都懂，不知道用来干嘛」。

**② 到 ③ 换芯片反而是最轻松的一段。** STM32 外设多、寄存器多，但套路和 51 一模一样：使能时钟 → 配置引脚 → 配置外设 → 开中断。新增的主要是三件事：时钟树（51 只有一个晶振，STM32 要自己把 8 MHz 倍频到 72 MHz）、NVIC（优先级和抢占）、DMA（让外设自己搬数据）。

**③ 到 ④ 是从「能跑」到「能交付」。** 这一段学的东西和芯片没什么关系：怎么在现场没有调试器的情况下定位问题、怎么保证升级到一半断电不变砖、怎么让别人（包括三个月后的自己）看得懂这份代码。

> [!WARNING] 不要跳过第二阶段
> 最常见的弯路是在 51 上只点了个灯就急着换 STM32。结果是外设会配了，> 但程序结构还是一串 `delay`，一加功能就互相打架。非阻塞的思维只能在资源少的板子上练出来——> 51 的两个定时器逼着你想清楚每件事到底需要多快。

## 三、工具链先备齐

- **编译与烧录**：51 用 Keil C51 或 SDCC，STM32 用 Keil MDK / VSCode + PlatformIO。
- **版本管理**：从第一天就用 Git。固件工程里最能救命的不是备份，而是能 diff 的配置改动。

测量工具不必一次买齐，但要知道**每件工具只能回答哪一类问题**：

| 工具 | 回答什么问题 | 典型发现 | 价位 |
| --- | --- | --- | --- |
| 万用表 | 通不通、几伏 | 3.3V 实测只有 2.8V；某根线虚焊不通 | 几十元，必备 |
| 逻辑分析仪 | 数字时序对不对 | I2C 从机没回 ACK；波特率差了 5% | 一两百元，强烈建议 |
| 示波器 | 波形长什么样 | 上升沿软塌、电源纹波 200 mV、晶振没起振 | 上千元，后期再买 |

顺序很重要：**先用万用表排除供电和连线，再用逻辑分析仪看协议，最后才动示波器。**八成的「不工作」在前两步就能定位，真正需要看边沿质量和模拟量的场合是少数。

> [!TIP] 逻辑分析仪是性价比最高的那件
> 它能把 I2C、SPI、UART 直接解析成字节显示。初学阶段最常见的「发出去了但对方没反应」，接上去看一眼就知道是没发、发错了、还是对方没应答——这件事万用表做不到，而便宜的型号就够用。

> [!NOTE] 别在选型上卡住
> 51 选 STC89C52，STM32 选 F103C8T6（蓝板）或 F401 系列就够学完本笔记。

## 四、怎么判断一个阶段真的学完了

不要用「看完了几章」衡量，用**能不能独立跑出一个结果**衡量。每个阶段给自己一道验收题：

| 阶段 | 验收题 | 卡住说明还缺什么 |
| --- | --- | --- |
| ① 打底 | 拿到一块没接过的 51 板，自己接线点亮 LED、读出按键 | 原理图看不懂，或准双向 IO 没理解 |
| ② 51 外设 | 用定时器做 1 ms tick，串口每秒打印一次计数，主循环不许用 delay | 还在用阻塞延时，没建立非阻塞思维 |
| ③ STM32 | 用 DMA 搬 ADC 数据，串口打印平均值，CPU 占用接近 0 | 时钟树没配通，或不理解 DMA 和中断的分工 |
| ④ 工程化 | 做一个能 OTA 升级、能看日志、能定位 HardFault 的固件 | 缺的是工具链和工程习惯，不是芯片知识 |

验收题的共同点是**都有一个看得见的结果**，而且都要求「自己从零接线和配置」。照着教程改参数能跑通，不等于学会了；换一块板子还能跑通，才算。

## 例子：七天上手计划

不要按章节平均分配时间，按「能跑出什么」推进：

```text
第 1 天：51 最小系统接线，点灯成功
第 2 天：按键控制 LED，理解上拉与消抖
第 3 天：定时器产生 1 ms tick，LED 每秒翻转
第 4 天：串口收发一个字节，PC 端看到字符
第 5 天：换 STM32 板，点灯 + 串口打印
第 6 天：用逻辑分析仪看一次 I2C 波形
第 7 天：把前 6 天的代码整理成一个 Git 仓库
```

每一天的验收标准都是**能看到一个具体结果**，而不是「看完了某一章」。

## 深化：路线不是越多越好

- 先把 LED、按键、定时器、串口四件事在 51 上做熟，再换 STM32。
- 每换一个外设，都先画出它的时序或数据流，再写代码。
- 保留一个能跑通的最小工程作为基线，配置改动一次只改一处。

> [!TIP] 最小工程是基线
> 能把最小系统稳定跑起来的工程，是你排查所有新问题的对照物。

## 进阶：把笔记变成能力地图

学到后半程时，不要按目录顺序复习，而按**问题类型**索引：

| 现象 | 优先回查 |
| --- | --- |
| 板子上电没反应 | [51 最小系统](#/c51/min-system)、[STM32 最小系统](#/circuit/stm32-min) |
| 通信乱码 / 丢帧 | [串口](#/c51/uart)、[USART+DMA](#/stm32/usart-dma)、[上拉电阻](#/circuit/sensor-interface) |
| 时序对但波形难看 | [EMC 与可靠性](#/advanced/reliability)、[驱动电路](#/circuit/driver) |
| 偶发复位 | [内存与栈](#/advanced/memory)、[看门狗](#/periph/rtc-lp) |

真正的进阶标志是：**看到现象就能定位到层**。同一句「不工作了」，先分清是电源、时钟、引脚配置、协议时序还是调度问题，再动手改代码。

## 常见坑

1. 没看晶振与复位电路就怀疑程序写错
2. 在 STM32 上直接改 HAL 库源码而不记录版本
3. 把所有外设都学完才动手做项目
4. 不保存能跑通的基线工程

## 自测题

> [!QUESTION] 为什么说先学 51 再学 STM32 更稳？
> 51 结构简单，寄存器与硬件行为一一对应，能把时序、中断、寄存器这些概念看透；STM32 的 HAL 封装了更多细节，概念不清时难以定位问题。

> [!QUESTION] 学习路线里四个阶段的核心分别是什么？
> 打底（C 与硬件、最小系统）、51 外设（定时器/串口/总线）、STM32（时钟树/NVIC/DMA/ADC）、工程化（RTOS/调试/构建/Bootloader）。

> [!QUESTION] 为什么第一天就要用 Git？
> 固件问题常由配置改动引起，Git 能 diff 和回退；备份只能告诉你「以前能跑」，不能告诉你改了什么。

> [!QUESTION] 工具链里哪些是必备的？
> 编译器与烧录工具、万用表、逻辑分析仪；示波器在模拟信号和边沿问题上有不可替代的作用。
