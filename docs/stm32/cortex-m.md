---
level: 进阶
tags: [Cortex-M, 寄存器, 特权级, 异常入栈, EXC_RETURN, PendSV]
summary: 讲清 Cortex-M3/M4 的寄存器、MSP/PSP、特权级与异常入栈出栈，读懂向量表、优先级与 PendSV，并能手工解码 HardFault 栈帧。
---

# Cortex-M 内核：寄存器、特权级与异常入栈

> [!ABSTRACT] 一句话版本
> - 进异常时硬件自动压 8 个字（R0–R3、R12、LR、PC、xPSR），R4–R11 由软件保存。
> - 异常里 LR 装的是 EXC_RETURN（0xFFFFFFF1/F9/FD），决定「回哪个模式、用哪个栈」。
> - RTOS 任务用 PSP、中断用 MSP；PendSV 设成最低优先级，保证切换不会打断其他中断。

## 一、寄存器组

以 STM32F1（Cortex-M3）、F4（Cortex-M4）为准：R0–R12 通用，R13 是 SP，R14 是 LR，R15 是 PC。**SP 是分身（banked）寄存器**：物理上有 MSP 和 PSP，同一时刻只有一个可见，由 CONTROL.SPSEL 选择。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：Cortex-M 寄存器组与 Thread、Handler 两种模式">
<rect class="b1" x="30" y="14" width="260" height="30" rx="6"/>
<text class="ts" x="160" y="29" text-anchor="middle" dominant-baseline="middle">R0–R3、R12 硬件入栈；R4–R11 软件存</text>
<rect class="b3" x="30" y="50" width="260" height="30" rx="6"/>
<text class="ts" x="160" y="65" text-anchor="middle" dominant-baseline="middle">SP（R13）：MSP 或 PSP</text>
<rect class="b2" x="30" y="86" width="260" height="30" rx="6"/>
<text class="ts" x="160" y="101" text-anchor="middle" dominant-baseline="middle">LR（R14）、PC（R15）</text>
<rect class="b5" x="30" y="122" width="260" height="30" rx="6"/>
<text class="ts" x="160" y="137" text-anchor="middle" dominant-baseline="middle">xPSR = APSR + IPSR + EPSR</text>
<rect class="b5" x="30" y="158" width="260" height="30" rx="6"/>
<text class="ts" x="160" y="173" text-anchor="middle" dominant-baseline="middle">PRIMASK FAULTMASK BASEPRI CONTROL</text>
<rect class="b2" x="330" y="36" width="170" height="40" rx="8"/>
<text class="tb" x="415" y="56" text-anchor="middle" dominant-baseline="middle">Thread 特权</text>
<rect class="b3" x="580" y="36" width="170" height="40" rx="8"/>
<text class="tb" x="665" y="56" text-anchor="middle" dominant-baseline="middle">Thread 非特权</text>
<line class="l" x1="500" y1="56" x2="580" y2="56" marker-end="url(#arr)"/>
<text class="ts" x="540" y="44" text-anchor="middle">nPRIV=1</text>
<rect class="b4" x="440" y="150" width="220" height="40" rx="8"/>
<text class="tb" x="550" y="170" text-anchor="middle" dominant-baseline="middle">Handler：总是特权、用 MSP</text>
<line class="l" x1="430" y1="76" x2="500" y2="150" marker-end="url(#arr)"/>
<line class="l" x1="650" y1="76" x2="600" y2="150" marker-end="url(#arr)"/>
<text class="ts" x="565" y="112" text-anchor="middle">发生异常</text>
<text class="ta" x="550" y="190" text-anchor="middle">EXC_RETURN 选返回的模式与栈</text>
</svg>
<figcaption>图 1：左边是寄存器分工，右边是模式关系；复位后是 Thread 特权、用 MSP</figcaption>
</figure>

特殊寄存器用 `MRS` / `MSR` 访问，CMSIS 封装为 `__get_xxx` / `__set_xxx`：

- **PRIMASK**：1 位，置 1 屏蔽除 NMI、HardFault 外的所有异常（`__disable_irq()`）。**FAULTMASK** 连 HardFault 也屏蔽，仅留 NMI。
- **BASEPRI**：屏蔽优先级数值大于等于它的异常，写 0 表示不屏蔽；STM32 只有高 4 位有效，要写 `prio << 4`。
- **CONTROL**：bit0 nPRIV（1=非特权），bit1 SPSEL（1=PSP），bit2 FPCA（带 FPU 的内核）；修改后执行 `__ISB()`。
- **xPSR**：APSR 放 N、Z、C、V 标志；IPSR 低 9 位是当前异常号，0 表示在 Thread 模式；EPSR 的 **T 位（bit24）必须为 1**（只执行 Thumb 指令），清零会 UsageFault，所以栈里的 xPSR 几乎总以 `0x01` 打头。

## 二、模式、特权与 MSP / PSP

Handler 模式永远特权、永远用 MSP；Thread 模式通过 `nPRIV` 选特权级、通过 `SPSEL` 选栈。复位后是 Thread、特权、MSP，MSP 初值取自向量表第一个字。

RTOS 为什么让任务用 PSP、中断用 MSP？任务栈只需留自己的深度加一帧入栈空间，不必各自预留「最坏中断嵌套」；所有 ISR 共用 MSP，按最坏嵌套估一次即可；任务栈溢出也不会直接踩坏中断栈。不带 MPU 的 FreeRTOS 移植通常让任务仍是特权级，只换栈。

```c
#include "stm32f4xx.h"                 // 间接包含 CMSIS core_cm4.h
static uint32_t task_stack[256] __attribute__((aligned(8)));

uint32_t core_state(uint32_t *msp, uint32_t *psp) {
    *msp = __get_MSP();
    *psp = __get_PSP();
    if (__get_IPSR() != 0) return 0xFF;   // 非 0：正处在异常里
    return __get_CONTROL();                // bit1=1：当前用 PSP
}

void use_psp(void) {                   // 示意：只适合启动最早期
    __set_PSP((uint32_t)&task_stack[256]);  // 满递减栈：指向数组末尾之后
    __set_CONTROL(__get_CONTROL() | 2u);    // SPSEL=1
    __ISB();
}
```

> [!WARNING] 切 SP 后栈帧就变了
> `use_psp()` 返回时若编译器还要从旧栈弹数据就会出错，真实工程把这步放进汇编或 naked 函数。

## 三、异常入口：硬件压 8 个字

进入异常时，内核在**被打断代码正在用的栈**（MSP 或 PSP）上自动压入 8 个字共 32 字节。所以 ISR 能直接写成普通 C 函数：AAPCS 的调用者保存寄存器 R0–R3、R12 已被硬件存好。

<figure class="fig">
<svg viewBox="0 0 760 295" class="dg" role="img" aria-label="图 2：异常入栈后的栈帧布局，偏移 0x00 到 0x1C">
<text class="ts" x="30" y="22">低地址</text>
<text class="ts" x="30" y="284">高地址</text>
<line class="ld" x1="50" y1="30" x2="50" y2="270" marker-end="url(#arr)"/>
<text class="ta" x="150" y="52" text-anchor="middle">入栈后的 SP</text>
<line class="la" x1="195" y1="52" x2="260" y2="52" marker-end="url(#arr-a)"/>
<rect class="b1" x="270" y="38" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="52" text-anchor="middle" dominant-baseline="middle">+0x00  R0</text>
<rect class="b1" x="270" y="68" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="82" text-anchor="middle" dominant-baseline="middle">+0x04  R1</text>
<rect class="b1" x="270" y="98" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="112" text-anchor="middle" dominant-baseline="middle">+0x08  R2</text>
<rect class="b1" x="270" y="128" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="142" text-anchor="middle" dominant-baseline="middle">+0x0C  R3</text>
<rect class="b3" x="270" y="158" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="172" text-anchor="middle" dominant-baseline="middle">+0x10  R12</text>
<rect class="b2" x="270" y="188" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="202" text-anchor="middle" dominant-baseline="middle">+0x14  LR</text>
<rect class="b4" x="270" y="218" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="232" text-anchor="middle" dominant-baseline="middle">+0x18  PC（返回地址）</text>
<rect class="b5" x="270" y="248" width="200" height="28" rx="5"/>
<text class="tb" x="370" y="262" text-anchor="middle" dominant-baseline="middle">+0x1C  xPSR</text>
<text class="ts" x="490" y="202" dominant-baseline="middle">被打断代码的 LR，不是 EXC_RETURN</text>
<text class="ts" x="490" y="262" dominant-baseline="middle">bit24=T 位；IPSR=0 来自 Thread</text>
</svg>
<figcaption>图 2：栈帧从低地址到高地址依次是 R0、R1、R2、R3、R12、LR、PC、xPSR，偏移 0x00 到 0x1C</figcaption>
</figure>

几个容易漏掉的点：

- **8 字节对齐**：SP 未 8 字节对齐时内核会多垫一个字，并在 xPSR bit9 记下（以手册为准）。
- **FPU**：带 FPU 的 M4F 可能额外压 S0–S15 和 FPSCR（按 ARM 文档，采用惰性入栈，扩展栈帧共 26 个字，以手册为准），ISR 栈开销随之增加。
- **PC**：中断时是「回来后要执行的下一条指令」；精确的同步 fault 时是出错那条指令；不精确总线错误的 PC 不可信。
- **速度**：按 ARM 文档，Cortex-M3 入口约 12 个周期（零等待存储器）；**尾链**（一个 ISR 结束时有挂起中断，跳过出栈入栈直接转入）约 6 个周期；**晚到**（入栈期间来了更高优先级的中断）直接复用已压好的栈帧。

## 四、EXC_RETURN：怎么回去

进入异常时，LR 被硬件装成 EXC_RETURN。ISR 末尾的 `BX LR` 把它写进 PC，内核识别出高位全 1，启动出栈，并按低几位决定返回方式：

| EXC_RETURN | 返回到 | 出栈用的栈 | 常见场景 |
| --- | --- | --- | --- |
| 0xFFFFFFF1 | Handler | MSP | 嵌套中断返回到被打断的 ISR |
| 0xFFFFFFF9 | Thread | MSP | 裸机主循环被中断 |
| 0xFFFFFFFD | Thread | PSP | RTOS 任务被中断 / 切到任务 |

M4F 若栈帧含浮点状态，bit4 为 0，值变成 0xFFFFFFE1 / E9 / ED。**判断 fault 前用的是哪个栈**，看进入时 LR 的 bit2：1 是 PSP，0 是 MSP。RTOS 切任务也是同一原理：把 PSP 换成另一个任务的栈，用 0xFFFFFFFD 返回，出栈出来的就是另一个任务的寄存器。

## 五、向量表与优先级

向量表是 32 位字数组，**第 0 个字是 MSP 初值，第 1 个字是 Reset_Handler 地址（最低位 1 表示 Thumb）**，之后是 NMI、HardFault 等系统异常，第 16 项起是 IRQ0、IRQ1……。可用 `SCB->VTOR` 把表搬走（Bootloader 跳 App 必做，见[启动流程](#/stm32/startup)），对齐要求以手册为准。

**数值越小优先级越高**；Reset、NMI、HardFault 固定为 -3、-2、-1。STM32 实现 4 个优先级位（16 级），占字段高 4 位，故寄存器里是 `prio << 4`（`NVIC_SetPriority()` 已替你移好）。AIRCR 的 PRIGROUP 把这 4 位切成「抢占 + 子优先级」，只有抢占不同才能嵌套，见 [NVIC 与外部中断](#/stm32/nvic)。多数 HAL 的 `HAL_Init()` 会设成 `NVIC_PRIORITYGROUP_4`，以所用版本为准。

## 六、SysTick、SVC 与 PendSV

SysTick 是内核自带的 24 位递减计数器，做节拍；SVC 是 `SVC` 指令触发的同步异常，FreeRTOS 用它启动第一个任务；PendSV 由软件挂起（`SCB->ICSR` 的 PENDSVSET），等更高优先级异常都处理完才执行。

<figure class="fig">
<svg viewBox="0 0 760 170" class="dg" role="img" aria-label="图 3：SysTick 触发、PendSV 完成任务切换的流程">
<rect class="b1" x="20" y="24" width="150" height="46" rx="8"/>
<rect class="b3" x="210" y="24" width="150" height="46" rx="8"/>
<rect class="b4" x="400" y="24" width="150" height="46" rx="8"/>
<rect class="b2" x="590" y="24" width="150" height="46" rx="8"/>
<line class="l" x1="170" y1="47" x2="210" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="360" y1="47" x2="400" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="47" x2="590" y2="47" marker-end="url(#arr)"/>
<text class="ts" x="95" y="47" text-anchor="middle" dominant-baseline="middle">任务 A 用 PSP</text>
<text class="ts" x="285" y="47" text-anchor="middle" dominant-baseline="middle">SysTick 置位 PendSV</text>
<text class="ts" x="475" y="47" text-anchor="middle" dominant-baseline="middle">存 R4–R11 换 PSP</text>
<text class="ts" x="665" y="47" text-anchor="middle" dominant-baseline="middle">0xFFFFFFFD 回任务 B</text>
<rect class="bg" x="20" y="92" width="720" height="56" rx="9"/>
<text class="ts" x="380" y="110" text-anchor="middle" dominant-baseline="middle">硬件进异常时已压 R0–R3、R12、LR、PC、xPSR，PendSV 只补存 R4–R11</text>
<text class="ta" x="380" y="132" text-anchor="middle" dominant-baseline="middle">PendSV 优先级最低：不会在别的 ISR 执行中途切走任务</text>
</svg>
<figcaption>图 3：切换分两半，硬件压一半、PendSV 补另一半，所以 PendSV 必须排在最后</figcaption>
</figure>

## 例子：手工解码一个 HardFault 栈帧

进入 HardFault 时 LR=0xFFFFFFFD，bit2 为 1，出事时用的是 PSP，取其值 `0x20001F40`，该处的字如下（数字为虚构，R2、R3 略）：

| 地址 | 内容 | 含义 |
| --- | --- | --- |
| 0x20001F40 | 0x30000000 | R0：落在保留地址区，嫌疑最大 |
| 0x20001F44 | 0x20000A10 | R1：合法 SRAM 地址 |
| 0x20001F50 | 0x00000000 | R12 |
| 0x20001F54 | 0x08001A45 | LR：最低位 1 是 Thumb 位，调用者约在 0x08001A44 |
| 0x20001F58 | 0x08001B2E | PC：出错指令地址 |
| 0x20001F5C | 0x61000000 | xPSR：Z=1、C=1、T=1，IPSR=0 来自 Thread |

1. xPSR 的 bit24=1 合法，IPSR=0，故障出在任务（Thread）代码里。
2. `arm-none-eabi-addr2line -e app.elf -f 0x08001B2E` 查到函数与行号；反汇编设为 `STR R1, [R0, #4]`，访问地址为 R0+4=`0x30000004`。
3. `SCB->CFSR` 读得 `0x00008200`：bit9 PRECISERR、bit15 BFARVALID，`SCB->BFAR` 应为 `0x30000004`，与推算吻合。结论：**向保留区写数据的精确总线错误**，R0 指针被破坏；再顺着 LR 找调用者查来源。

这是 fault，直接返回会重新执行 0x08001B2E 再次出错；取栈的汇编套路见 [HardFault 排查](#/tools/hardfault)。

## 深化：MSP 要留多少

设 4 级嵌套，每级硬件入栈 32 字节、ISR 局部变量与调用按 64 字节算：4 × (32 + 64) = 384 字节；若每级都带 FPU 扩展栈帧（104 字节），则 4 × (104 + 64) = 672 字节。留 1 KB 起步，预填 0xA5 实测再收紧。

## 常见坑

1. HardFault 里不分 MSP / PSP，直接用 `__get_MSP()` 解码任务的栈帧，读到的是垃圾。
2. 已用 CMSIS 的 `NVIC_SetPriority(irq, 1)`，又自己先把 1 左移 4 位传入：CMSIS 内部再移一次并截断到 8 位，结果成了 0，反而是最高优先级。
3. PendSV 优先级设高，切换打断 ISR，随机死机。

## 自测题

> [!QUESTION] 异常入口硬件自动压哪些寄存器？共多少字节？
> R0–R3、R12、LR、PC、xPSR，8 个字 = 32 字节；R4–R11 不压，由被调用函数序言或 RTOS 的 PendSV 保存。M4F 可能再压 FPU 寄存器。

> [!QUESTION] 进 HardFault 时 LR=0xFFFFFFF9，出事时在哪个模式、用哪个栈？
> 0xFFFFFFF9 表示返回 Thread 模式、使用 MSP，所以是裸机主循环或 MSP 下的 Thread 代码出事，应以 MSP 作栈帧；bit2 为 0。

> [!QUESTION] 栈帧里 PC=0x08001B2E、LR=0x08001A45，为什么最低位不同？
> LR 里是 Thumb 函数的返回地址，最低位必须为 1，实际指令在 0x08001A44；栈帧中的 PC 是指令真实地址，为偶数。

> [!QUESTION] STM32 抢占优先级设成 5，直接写寄存器应写多少？PendSV 通常设成多少？
> 4 位有效位在高半字节，写 `5 << 4 = 0x50`。PendSV 设成最低（数值 15，即 0xF0），才能保证它只在其他异常都处理完后执行。
