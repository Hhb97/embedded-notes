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

## 三、工具链先备齐

- **编译与烧录**：51 用 Keil C51 或 SDCC，STM32 用 Keil MDK / VSCode + PlatformIO。
- **调试**：万用表必备；逻辑分析仪看数字时序；示波器看模拟与边沿质量。
- **版本管理**：从第一天就用 Git。固件工程里最能救命的不是备份，而是能 diff 的配置改动。

> [!NOTE] 别在选型上卡住
> 51 选 STC89C52，STM32 选 F103C8T6（蓝板）或 F401 系列就够学完本笔记。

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
