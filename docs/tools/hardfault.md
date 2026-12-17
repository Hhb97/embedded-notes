---
level: 深入
tags: [HardFault, 栈帧, CFSR, addr2line, Cortex-M, 调试]
summary: Cortex-M 出错后怎么定位：理解异常入口栈帧、用 EXC_RETURN 选 MSP/PSP、读 CFSR/BFAR，再用 addr2line 把 PC 变回源码行。
---

# HardFault 排查：从栈帧定位出错指令

> [!ABSTRACT] 一句话版本
> - HardFault 不是「芯片坏了」，而是 CPU 在告诉你：某条指令做了非法的事。出错现场被硬件自动压进栈里，等你去读。
> - 读法固定：由 LR 的 bit2 选 MSP 或 PSP，取出栈中的 PC 与 LR，再读 CFSR / BFAR 判断原因，最后用 `addr2line` 变回源码行。
> - 有几类错误（除零、非对齐）默认不触发故障，要先使能相应位，否则只会得到「莫名其妙的结果」。

## 一、先分清四种故障

[调试：仿真器、逻辑分析仪与示波器](#/tools/debug) 里给过 HardFault 处理函数的骨架，这一页把它讲透。Cortex-M3/M4 的故障分四类：

| 故障 | 典型原因 | 默认状态 |
| --- | --- | --- |
| HardFault | 其它故障被升级（FORCED）、取向量表出错（VECTTBL）、故障处理函数本身出错 | 始终使能，不能屏蔽 |
| MemManage | MPU 违规、在不可执行区域取指 | 默认关闭，需置 `SCB->SHCSR` 的 MEMFAULTENA |
| BusFault | 访问不存在 / 无响应的地址、写只读区、总线错误 | 默认关闭，BUSFAULTENA |
| UsageFault | 未定义指令、非法状态（Thumb 位）、非对齐 / 除零（需另外使能）、未开 FPU | 默认关闭，USGFAULTENA |

后三类默认没开，一出错就**升级为 HardFault**，此时 HFSR 的 FORCED 位为 1，真正的原因要去看 CFSR。初始化时把它们打开，可以更早进入对应处理函数，更精确：

```c
SCB->SHCSR |= SCB_SHCSR_USGFAULTENA_Msk | SCB_SHCSR_BUSFAULTENA_Msk | SCB_SHCSR_MEMFAULTENA_Msk;
SCB->CCR   |= SCB_CCR_DIV_0_TRP_Msk;        // 整数除零触发 UsageFault（M3/M4）
// SCB->CCR |= SCB_CCR_UNALIGN_TRP_Msk;     // 需要时再开：普通 LDR/STR 非对齐也触发故障
```

## 二、常见原因与现场特征

| 原因 | 典型现象 / 线索 |
| --- | --- |
| 野指针 / 访问未映射地址 | BusFault PRECISERR，BFAR 是被访问的地址 |
| 空指针 | 从 Flash 启动时地址 0 被别名到 Flash，**读 NULL 不会出错**，写才会；表现为读到一堆「向量表数据」 |
| 栈溢出 | PC 或 SP 莫名其妙；压栈本身失败时 CFSR 出现 STKERR / MSTKERR，栈帧不可信 |
| 非对齐访问 | LDM / LDRD / 浮点多寄存器指令非对齐必出错：UFSR.UNALIGNED；普通 LDR 在 M3/M4 默认允许 |
| 整数除零 | 开了 DIV_0_TRP 后：UFSR.DIVBYZERO；没开则结果为 0，静默错误 |
| 调用坏函数指针 | PC 为 0 或其它不像函数入口的值，或落在 RAM / 非代码区，**LR 指向调用者**，要看 LR |
| Thumb 位缺失 | 跳转目标最低位为 0：UFSR.INVSTATE；汇编函数没加 `.thumb_func` 或向量表项写错 |
| FPU 未使能 | 执行浮点指令：UFSR.NOCP；F4 要在 `SystemInit` 里开 CP10/CP11 |
| 向量表错误 | 使用了错误的 VTOR（Bootloader 跳转后忘了改）：HFSR.VECTTBL，或跳进垃圾地址 |

注意：**向量表里漏写的中断不会 HardFault，只会进 `Default_Handler` 死循环**（见 [启动流程](#/stm32/startup)）；真正触发 HardFault 的是「向量表项有值但地址是垃圾」。

## 三、异常入口：硬件替你保存了什么

CPU 响应任何异常（含 HardFault）时，会自动把 8 个寄存器压入当前使用的栈，顺序固定，称为栈帧：

<figure class="fig">
<svg viewBox="0 0 760 336" class="dg" role="img" aria-label="图 1：Cortex-M 异常入口压栈的 8 字栈帧，SP 指向 R0，PC 与 LR 在 sp[6] 和 sp[5]">
<text class="ts" x="300" y="20" text-anchor="middle">较高地址（异常前的栈顶）</text>
<rect class="b5" x="200" y="36" width="200" height="28" rx="4"/>
<rect class="b4" x="200" y="68" width="200" height="28" rx="4"/>
<rect class="b3" x="200" y="100" width="200" height="28" rx="4"/>
<rect class="b" x="200" y="132" width="200" height="28" rx="4"/>
<rect class="b1" x="200" y="164" width="200" height="28" rx="4"/>
<rect class="b1" x="200" y="196" width="200" height="28" rx="4"/>
<rect class="b1" x="200" y="228" width="200" height="28" rx="4"/>
<rect class="b1" x="200" y="260" width="200" height="28" rx="4"/>
<text class="tm" x="300" y="50" text-anchor="middle" dominant-baseline="middle">xPSR</text>
<text class="tb" x="300" y="82" text-anchor="middle" dominant-baseline="middle">PC</text>
<text class="tb" x="300" y="114" text-anchor="middle" dominant-baseline="middle">LR</text>
<text class="tm" x="300" y="146" text-anchor="middle" dominant-baseline="middle">R12</text>
<text class="tm" x="300" y="178" text-anchor="middle" dominant-baseline="middle">R3</text>
<text class="tm" x="300" y="210" text-anchor="middle" dominant-baseline="middle">R2</text>
<text class="tm" x="300" y="242" text-anchor="middle" dominant-baseline="middle">R1</text>
<text class="tm" x="300" y="274" text-anchor="middle" dominant-baseline="middle">R0</text>
<text class="tm" x="190" y="50" text-anchor="end" dominant-baseline="middle">sp[7] +0x1C</text>
<text class="tm" x="190" y="82" text-anchor="end" dominant-baseline="middle">sp[6] +0x18</text>
<text class="tm" x="190" y="114" text-anchor="end" dominant-baseline="middle">sp[5] +0x14</text>
<text class="tm" x="190" y="146" text-anchor="end" dominant-baseline="middle">sp[4] +0x10</text>
<text class="tm" x="190" y="178" text-anchor="end" dominant-baseline="middle">sp[3] +0x0C</text>
<text class="tm" x="190" y="210" text-anchor="end" dominant-baseline="middle">sp[2] +0x08</text>
<text class="tm" x="190" y="242" text-anchor="end" dominant-baseline="middle">sp[1] +0x04</text>
<text class="tm" x="190" y="274" text-anchor="end" dominant-baseline="middle">sp[0] +0x00</text>
<text class="ts" x="412" y="50" dominant-baseline="middle">bit24 = T；IPSR 非 0 表示在 ISR 里出错</text>
<text class="ta" x="412" y="82" dominant-baseline="middle">出错指令地址（精确故障时）</text>
<text class="ta" x="412" y="114" dominant-baseline="middle">调用者的返回地址（bit0 = 1）</text>
<text class="ts" x="412" y="146" dominant-baseline="middle">通用寄存器（过程内部临时用）</text>
<text class="ts" x="412" y="226" dominant-baseline="middle">R0~R3：前四个实参 / 返回值</text>
<text class="ts" x="412" y="274" dominant-baseline="middle">SP 指向 R0，栈向低地址增长</text>
<rect class="bg" x="20" y="302" width="720" height="28" rx="7"/>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">无 FPU 的基本栈帧 = 8 字 = 32 字节；启用 FPU 时可能出现 26 字扩展帧（EXC_RETURN bit4 = 0）</text>
</svg>
<figcaption>图 1：Cortex-M 异常入口压栈的 8 字栈帧，SP 指向 R0，PC 与 LR 在 sp[6] 和 sp[5]</figcaption>
</figure>

要点：

- 压栈的是**被打断那段代码**的现场，所以栈里的 PC 就是出错指令地址（对精确故障）；
- 进入异常后 LR 会被硬件改写为特殊值 **EXC_RETURN**（如 `0xFFFFFFF9`、`0xFFFFFFFD`、`0xFFFFFFF1`），不是普通返回地址；
- **bit2 = 0 表示异常前用 MSP，bit2 = 1 表示用 PSP**。裸机程序几乎只用 MSP；跑了 RTOS，任务通常用 PSP，必须判断后才知道去哪个栈里取帧；
- 栈帧里的 xPSR 中 IPSR 为 0 说明故障发生在线程（main / 任务）代码，非 0 说明发生在某个中断里，数值是异常号（IRQ 号 + 16）。

## 四、标准 HardFault 处理函数

汇编只负责一件事：选对栈指针，传给 C 函数。C 函数里把关键寄存器读到局部变量，打断点就能在调试器里看到：

```c
__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile(
        "tst   lr, #4      \n"   // EXC_RETURN bit2：0 → MSP，1 → PSP
        "ite   eq          \n"
        "mrseq r0, msp     \n"
        "mrsne r0, psp     \n"
        "mov   r1, lr      \n"   // 第二个参数：EXC_RETURN
        "b     hardfault_c \n");
}

void hardfault_c(uint32_t *sp, uint32_t exc_return) {
    volatile uint32_t r0 = sp[0], r1 = sp[1], r2 = sp[2], r3 = sp[3], r12 = sp[4];
    volatile uint32_t lr = sp[5], pc = sp[6], psr = sp[7];
    volatile uint32_t cfsr = SCB->CFSR, hfsr = SCB->HFSR;
    volatile uint32_t mmfar = SCB->MMFAR, bfar = SCB->BFAR;
    (void)r0; (void)r1; (void)r2; (void)r3; (void)r12; (void)lr; (void)pc;
    (void)psr; (void)cfsr; (void)hfsr; (void)mmfar; (void)bfar; (void)exc_return;
    __BKPT(0);          // 接了调试器会停在这；用 Watch 窗口看上面这些变量
    while (1) {}        // 量产版：记录后复位，别在这里死等
}
```

CubeMX 工程里默认的 `HardFault_Handler` 位于 `stm32f1xx_it.c`，只有一个 `while (1)`，**把上面的内容放进 `USER CODE BEGIN HardFault_IRQn 0` 一类的标记区**（或去掉原定义，避免重复定义）。`naked` 函数里不能写 C 代码，所以才拆成汇编 + C 两层。

## 五、读懂 CFSR、HFSR 与地址寄存器

CFSR（`0xE000ED28`）由三段拼成：低 8 位 MMFSR，中间 8 位 BFSR，高 16 位 UFSR。**写 1 清零**。

| 寄存器 | 位 | 名称 | 含义 |
| --- | --- | --- | --- |
| MMFSR | bit0 | IACCVIOL | 取指违反 MPU / 不可执行区 |
| MMFSR | bit1 | DACCVIOL | 数据访问违反 MPU |
| MMFSR | bit3 / bit4 | MUNSTKERR / MSTKERR | 出栈 / 压栈时 MemManage |
| MMFSR | bit7 | MMARVALID | MMFAR 里是有效的出错地址 |
| BFSR | bit8 | IBUSERR | 取指总线错误 |
| BFSR | bit9 | PRECISERR | 精确数据总线错误，**BFAR 与栈 PC 均可信** |
| BFSR | bit10 | IMPRECISERR | 不精确（写缓冲）错误，PC 不是真正出错处 |
| BFSR | bit11 / bit12 | UNSTKERR / STKERR | 出栈 / 压栈时总线错误（常见于栈溢出） |
| BFSR | bit15 | BFARVALID | BFAR 里是有效的出错地址 |
| UFSR | bit16 | UNDEFINSTR | 未定义指令（跑进数据区） |
| UFSR | bit17 | INVSTATE | 非法状态：Thumb 位为 0 |
| UFSR | bit18 | INVPC | 非法的 EXC_RETURN |
| UFSR | bit19 | NOCP | 访问了未使能的协处理器（FPU） |
| UFSR | bit24 | UNALIGNED | 非对齐访问 |
| UFSR | bit25 | DIVBYZERO | 除零 |
| HFSR | bit1 / bit30 / bit31 | VECTTBL / FORCED / DEBUGEVT | 取向量表出错 / 其它故障升级 / 调试事件 |

MMFAR（`0xE000ED34`）与 BFAR（`0xE000ED38`）只在对应 VALID 位为 1 时才有意义；M3/M4 通用的位名以所用内核技术参考手册为准。

> [!WARNING] 不精确总线错误要先关写缓冲
> IMPRECISERR 是因为写操作先进了写缓冲、稍后才在总线上失败，此时栈里的 PC 已经跑过去了。调试时可以关掉默认写缓冲让它变成精确故障：`SCnSCB->ACTLR |= SCnSCB_ACTLR_DISDEFWBUF_Msk;`（会降低性能，仅用于定位）。

## 六、从 PC 到源码行

<figure class="fig">
<svg viewBox="0 0 760 332" class="dg" role="img" aria-label="图 2：HardFault 定位决策流程：选栈、取 PC 与 LR、读 CFSR，再按故障类别查地址或位">
<rect class="b1" x="30" y="40" width="150" height="56" rx="9"/>
<rect class="b3" x="215" y="40" width="140" height="56" rx="9"/>
<rect class="b2" x="390" y="28" width="130" height="36" rx="9"/>
<rect class="b2" x="390" y="72" width="130" height="36" rx="9"/>
<rect class="b5" x="555" y="40" width="175" height="56" rx="9"/>
<line class="l" x1="180" y1="68" x2="215" y2="68" marker-end="url(#arr)"/>
<line class="l" x1="355" y1="60" x2="390" y2="46" marker-end="url(#arr)"/>
<line class="l" x1="355" y1="76" x2="390" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="520" y1="46" x2="555" y2="60" marker-end="url(#arr)"/>
<line class="l" x1="520" y1="90" x2="555" y2="76" marker-end="url(#arr)"/>
<text class="ts" x="105" y="58" text-anchor="middle" dominant-baseline="middle">进入 HardFault</text>
<text class="ts" x="105" y="78" text-anchor="middle" dominant-baseline="middle">断在 __BKPT</text>
<text class="ts" x="285" y="58" text-anchor="middle" dominant-baseline="middle">LR（EXC_RETURN）</text>
<text class="ts" x="285" y="78" text-anchor="middle" dominant-baseline="middle">bit2 是 0 还是 1</text>
<text class="ts" x="455" y="46" text-anchor="middle" dominant-baseline="middle">0 → 取 MSP</text>
<text class="ts" x="455" y="90" text-anchor="middle" dominant-baseline="middle">1 → 取 PSP</text>
<text class="ts" x="642" y="58" text-anchor="middle" dominant-baseline="middle">取栈帧 sp[6] = PC</text>
<text class="ts" x="642" y="78" text-anchor="middle" dominant-baseline="middle">sp[5] = LR</text>
<line class="l" x1="642" y1="96" x2="642" y2="150"/>
<line class="l" x1="642" y1="150" x2="475" y2="150" marker-end="url(#arr)"/>
<rect class="b1" x="285" y="130" width="190" height="40" rx="9"/>
<text class="ts" x="380" y="150" text-anchor="middle" dominant-baseline="middle">读 CFSR / HFSR 看哪段非 0</text>
<line class="l" x1="380" y1="170" x2="380" y2="190"/>
<line class="l" x1="142" y1="190" x2="617" y2="190"/>
<line class="l" x1="142" y1="190" x2="142" y2="210" marker-end="url(#arr)"/>
<line class="l" x1="380" y1="190" x2="380" y2="210" marker-end="url(#arr)"/>
<line class="l" x1="617" y1="190" x2="617" y2="210" marker-end="url(#arr)"/>
<rect class="b4" x="30" y="210" width="225" height="70" rx="9"/>
<rect class="b3" x="277" y="210" width="206" height="70" rx="9"/>
<rect class="b5" x="505" y="210" width="225" height="70" rx="9"/>
<text class="tb" x="142" y="228" text-anchor="middle" dominant-baseline="middle">UFSR（高 16 位）</text>
<text class="ts" x="142" y="248" text-anchor="middle" dominant-baseline="middle">DIVBYZERO / UNALIGNED</text>
<text class="ts" x="142" y="266" text-anchor="middle" dominant-baseline="middle">INVSTATE / UNDEFINSTR / NOCP</text>
<text class="tb" x="380" y="228" text-anchor="middle" dominant-baseline="middle">BFSR（bit15:8）</text>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">PRECISERR：BFAR = 出错地址</text>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">IMPRECISERR：关写缓冲再复现</text>
<text class="tb" x="617" y="228" text-anchor="middle" dominant-baseline="middle">MMFSR（低 8 位）</text>
<text class="ts" x="617" y="248" text-anchor="middle" dominant-baseline="middle">IACCVIOL / DACCVIOL</text>
<text class="ts" x="617" y="266" text-anchor="middle" dominant-baseline="middle">MMARVALID → MMFAR</text>
<rect class="bg" x="20" y="298" width="720" height="28" rx="7"/>
<text class="ts" x="380" y="312" text-anchor="middle" dominant-baseline="middle">最后：PC 用 addr2line 查出错行，LR 查调用者，对照 .map 与反汇编</text>
</svg>
<figcaption>图 2：HardFault 定位决策流程：选栈、取 PC 与 LR、读 CFSR，再按故障类别查地址或位</figcaption>
</figure>

拿到 PC、LR 后，用工具链把地址变回源码（工程必须带调试信息 `-g`，且用的是和烧录一致的 `.elf`）：

```bash
# -f 函数名  -C 反 C++ 修饰  -p 一行输出  -i 展开内联
arm-none-eabi-addr2line -e build/app.elf -f -C -p -i 0x08001B2C
# 反汇编看那一条指令，确认是 ldr/str 还是 blx
arm-none-eabi-objdump -d -S --start-address=0x08001B20 --stop-address=0x08001B34 build/app.elf
# 没有 -g 时，退一步在 .map 里查包含该地址的函数
grep -n "0x08001b" build/app.map
```

GDB 里则是 `list *0x08001B2C`、`info symbol 0x08001B2C`、`x/8wx $sp`。

**LR 要减 1**：栈里的 LR 最低位恒为 1（Thumb），查调用者要用 `LR & ~1`，即 0x08001A5D 实际指向 0x08001A5C 前后的那条 BL。

调试器里的辅助手段：CubeIDE 的 Fault Analyzer 视图能直接解析 CFSR；VS Code 的 Cortex-Debug 与 Keil 都可以打开外设寄存器窗口查看 `SCB->CFSR`；在 `HardFault_Handler` 设断点后，把 `hardfault_c` 里的局部变量加入 Watch 即可。

## 例子：给你一份栈帧，推到根因

某次串口收包时死机，断在 `__BKPT`，Watch 窗口里是（芯片 F103C8，20 KB RAM，Flash 在 `0x0800_0000`）：

```text
sp[0] R0  = 0x3000A000    sp[4] R12 = 0x00000000
sp[1] R1  = 0x00000010    sp[5] LR  = 0x08001A5D
sp[2] R2  = 0x20000480    sp[6] PC  = 0x08001B2C
sp[3] R3  = 0x00000001    sp[7] xPSR= 0x61000000
CFSR = 0x00008200   HFSR = 0x40000000   BFAR = 0x3000A000
```

逐步推理：

1. `HFSR = 0x40000000`：bit30 FORCED，说明是别的故障被升级，去看 CFSR；
2. `CFSR = 0x00008200`：拆成位，0x8000 = bit15 BFARVALID，0x0200 = bit9 PRECISERR，所以是**精确的数据总线错误**，BFAR 有效；
3. `BFAR = 0x3000A000`：访问的地址。F103C8 的 SRAM 在 `0x2000_0000` 起 20 KB，`0x3000_0000` 不存在任何存储器，总线无响应 → BusFault；
4. 栈中的 `R0 = 0x3000A000` 恰好等于 BFAR，说明出错指令是 `ldrb r3, [r0]` 之类、以 R0 为基址的读，**R0 是一个指向无效地址的指针**；
5. `xPSR = 0x61000000`：bit24 = 1（Thumb 正常），IPSR = 0，故障发生在线程代码，不在 ISR 里；
6. 查位置：

```text
$ arm-none-eabi-addr2line -e build/app.elf -f -p 0x08001B2C 0x08001A5C
parse_frame at ../Core/Src/proto.c:87
rx_task at ../Core/Src/app.c:142
```

（输出为示意）`parse_frame(const uint8_t *buf)` 的第 87 行解引用了 `buf`，调用者 `rx_task` 在第 142 行把一个**从未赋值的 `static` 指针**传了进去，它被某次越界写踩成了 `0x3000A000`。修复是：先判断指针并限制长度，同时检查写这个变量邻居的数组有没有越界。

## 深化：栈溢出时栈帧也不可信

如果故障本身就是栈溢出造成的，那么硬件**压栈那一步就可能失败**：CFSR 出现 STKERR（总线）或 MSTKERR（MPU），此时栈里的数据没有写成，`sp[6]` 读到的是别人的变量。判断方法：

- 先看 SP 值是不是落在 RAM 范围内（F103C8 为 `0x2000_0000~0x2000_5000`），超出或碰到 `.bss` 就是溢出；
- 对任务栈（PSP），RTOS 通常提供栈水位 / 溢出钩子（FreeRTOS 的 `vApplicationStackOverflowHook`，见 [FreeRTOS](#/rtos/freertos)）；
- HardFault 处理函数本身要用的栈不能再溢出：在这种场景下可以把 MSP 重新指向一小块专用 RAM 再往下走；
- 量产代码里别 `while(1)`：把 PC、LR、CFSR 写进 [Flash 或备份寄存器](#/periph/storage)，然后复位，下次开机上报，现场才有证据。

> [!TIP] 先开 UsageFault 与除零陷阱
> 开发阶段打开 DIV_0_TRP 与各类 FAULTENA，让错误在离现场最近的地方暴露，比事后追一个升级的 HardFault 容易得多。

## 延伸阅读

- [Cortex-M 内核：寄存器、特权级与异常入栈](#/stm32/cortex-m)：异常入栈的 8 个字、EXC_RETURN 与 PendSV

## 常见坑

1. 在 HardFault 里直接 `printf`：此时栈或串口可能就是坏的，只能先存寄存器值，再用断点读。
2. 调用方用的是 PSP 却取了 MSP，读出一堆无意义的数字；务必先判 EXC_RETURN bit2。
3. 优化等级 -O2/-Os 下行号对应不上：用 `-Og` 复现，或同时看反汇编。
4. 把 `.elf` 和烧进芯片的固件版本弄混，addr2line 给出的行号完全无关。
5. 只看 PC 不看 LR：函数指针跳进垃圾地址时，PC 毫无意义，LR 才指向调用者。
6. 以为 NULL 读取一定会 HardFault：Flash 启动时地址 0 可读，错误会被悄悄「读成功」。
7. 栈溢出只看当前栈帧：压栈失败时栈里的数据根本不是现场。

## 自测题

> [!QUESTION] 为什么 HardFault 里要先判断 LR 的 bit2？
> EXC_RETURN 的 bit2 指示异常前使用的是 MSP 还是 PSP：0 为 MSP，1 为 PSP。取错栈就读不到正确的 PC、LR。

> [!QUESTION] CFSR = 0x00000200 和 CFSR = 0x00008200 有什么区别？
> 0x0200 只有 PRECISERR（精确数据总线错误），但 BFAR 无效；0x8200 同时有 BFARVALID（bit15），BFAR 里是真正的出错地址，可以直接看访问了哪里。

> [!QUESTION] 栈帧里的 PC = 0x08001B2C，LR = 0x08001A5D，各应怎么用？
> PC 直接给 `addr2line` 得到出错指令所在行；LR 最低位是 Thumb 位，用 0x08001A5C 查调用者所在行。

> [!QUESTION] 整数除零，为什么有时候不报 HardFault？
> Cortex-M3/M4 默认不陷阱除零，结果为 0；要置 `SCB->CCR` 的 DIV_0_TRP 才会触发 UsageFault（UFSR.DIVBYZERO），未使能 UsageFault 时再升级为 HardFault。

> [!QUESTION] 为什么在 STM32 上读空指针通常不会立刻出错？
> 从主 Flash 启动时 `0x0000_0000` 被别名到 Flash，读 NULL 实际读到向量表内容；只有写它、或用 NULL 加大偏移访问到无映射地址时才会触发 BusFault。
