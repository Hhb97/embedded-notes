---
level: 进阶
tags: [STM32, 启动文件, 向量表, 链接脚本, map, VTOR]
summary: 复位到 main() 之间发生了什么：BOOT 引脚、向量表、启动文件如何搬 .data 清 .bss，链接脚本的段与内存区域，以及怎么读 size 与 map。
---

# 启动流程：启动文件、向量表与链接脚本

> [!ABSTRACT] 一句话版本
> - 复位后内核只做两件事：从地址 0 读出初始 SP 与 Reset_Handler 地址，然后跳过去；`main()` 之前的所有准备工作都是启动文件写的汇编。
> - 启动文件把已初始化全局变量（`.data`）从 Flash 搬到 RAM、把 `.bss` 清零，再调用 `SystemInit`、`__libc_init_array`，最后才进 `main()`。
> - 链接脚本决定每个段放在哪、栈顶在哪；会看 `size` 与 `.map`，才知道 RAM 还剩多少、栈和堆够不够。

## 一、复位之后到底发生了什么

`main()` 之前，芯片已经跑了几十到几百条指令。不理解这一段，就解释不了：全局变量 `int a = 5;` 为什么上电就是 5（RAM 上电是随机的，谁写进去的？）；未赋初值的全局为什么一定是 0；改了链接脚本程序就「跑飞」；中断函数名拼错一个字母就死循环。

Cortex-M 的复位行为极其简单（ARMv7-M 规定）：

1. 复位释放后，内核从地址 `0x0000_0000` 读 **第 0 个字**，装入 **MSP**（主栈指针）；
2. 再读 **第 1 个字**，装入 **PC**，这就是 `Reset_Handler` 的入口地址（最低位为 1，表示 Thumb 状态）；
3. 开始取指执行。

所以「地址 0」处必须放着向量表。STM32 的 Flash 实际在 `0x0800_0000`，靠 **BOOT 引脚** 决定把哪块存储器别名到地址 0。

<figure class="fig">
<svg viewBox="0 0 760 232" class="dg" role="img" aria-label="图 1：从复位到 main 的启动流程，上排由硬件完成，下排由启动文件的汇编完成">
<text class="ts" x="380" y="20" text-anchor="middle">上排：硬件自动完成　下排：startup_stm32xxx.s 里的 Reset_Handler</text>
<rect class="b1" x="30" y="44" width="150" height="56" rx="9"/>
<rect class="b1" x="215" y="44" width="150" height="56" rx="9"/>
<rect class="b3" x="400" y="44" width="150" height="56" rx="9"/>
<rect class="b3" x="585" y="44" width="145" height="56" rx="9"/>
<line class="l" x1="180" y1="72" x2="215" y2="72" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="72" x2="400" y2="72" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="72" x2="585" y2="72" marker-end="url(#arr)"/>
<text class="ts" x="105" y="62" text-anchor="middle" dominant-baseline="middle">复位 / 上电</text>
<text class="ts" x="105" y="82" text-anchor="middle" dominant-baseline="middle">寄存器回到默认</text>
<text class="ts" x="290" y="62" text-anchor="middle" dominant-baseline="middle">采样 BOOT0/1</text>
<text class="ts" x="290" y="82" text-anchor="middle" dominant-baseline="middle">选存储器映射到 0</text>
<text class="ts" x="475" y="62" text-anchor="middle" dominant-baseline="middle">读地址 0x0 → MSP</text>
<text class="ts" x="475" y="82" text-anchor="middle" dominant-baseline="middle">栈顶 = _estack</text>
<text class="ts" x="657" y="62" text-anchor="middle" dominant-baseline="middle">读地址 0x4 → PC</text>
<text class="ts" x="657" y="82" text-anchor="middle" dominant-baseline="middle">Reset_Handler</text>
<line class="l" x1="657" y1="100" x2="657" y2="124"/>
<line class="l" x1="657" y1="124" x2="90" y2="124"/>
<line class="l" x1="90" y1="124" x2="90" y2="148" marker-end="url(#arr)"/>
<rect class="b2" x="30" y="148" width="120" height="60" rx="9"/>
<rect class="b2" x="180" y="148" width="120" height="60" rx="9"/>
<rect class="b5" x="330" y="148" width="120" height="60" rx="9"/>
<rect class="b5" x="480" y="148" width="120" height="60" rx="9"/>
<rect class="bf" x="630" y="148" width="100" height="60" rx="9"/>
<line class="l" x1="150" y1="178" x2="180" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="178" x2="330" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="178" x2="480" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="178" x2="630" y2="178" marker-end="url(#arr)"/>
<text class="ts" x="90" y="168" text-anchor="middle" dominant-baseline="middle">复制 .data</text>
<text class="ts" x="90" y="188" text-anchor="middle" dominant-baseline="middle">Flash → RAM</text>
<text class="ts" x="240" y="168" text-anchor="middle" dominant-baseline="middle">清零 .bss</text>
<text class="ts" x="240" y="188" text-anchor="middle" dominant-baseline="middle">RAM 全写 0</text>
<text class="ts" x="390" y="168" text-anchor="middle" dominant-baseline="middle">SystemInit()</text>
<text class="ts" x="390" y="188" text-anchor="middle" dominant-baseline="middle">FPU / 时钟 / VTOR</text>
<text class="ts" x="540" y="168" text-anchor="middle" dominant-baseline="middle">C 库初始化</text>
<text class="ts" x="540" y="188" text-anchor="middle" dominant-baseline="middle">__libc_init_array</text>
<text class="tw" x="680" y="178" text-anchor="middle" dominant-baseline="middle">main()</text>
</svg>
<figcaption>图 1：从复位到 main 的启动流程，上排由硬件完成，下排由启动文件的汇编完成</figcaption>
</figure>

## 二、BOOT 引脚与启动模式

STM32F1 / F4 的经典配置是 BOOT0 + BOOT1 两个引脚（F4 常见 BOOT1 复用在 PB2，具体以手册为准），复位时采样：

| BOOT0 | BOOT1 | 映射到地址 0 的存储器 | 典型用途 |
| --- | --- | --- | --- |
| 0 | 任意 | 主 Flash（`0x0800_0000`） | 正常运行，最小系统板默认下拉 |
| 1 | 0 | 系统存储器（出厂 Bootloader） | 用串口 ISP 下载，F103 约在 `0x1FFF_F000` 一带 |
| 1 | 1 | 内置 SRAM（`0x2000_0000`） | 在 RAM 里调试 / 跑代码，掉电即失 |

系统存储器的具体起始地址、支持哪些接口（USART / USB DFU / CAN）因型号而异，**以所用芯片手册和 AN2606 为准**。

> [!NOTE] Flash 在 0x0800_0000 为什么能从 0 启动
> 选主 Flash 启动时，芯片把 Flash 同时别名到 `0x0000_0000`，内核读地址 0 实际读到的是 `0x0800_0000` 的内容；向量表里的 Reset_Handler 地址仍是 `0x08xx_xxxx` 形式。

## 三、向量表：地址 0 处的那张表

向量表是 **32 位字数组**，不是指令；偏移 = 异常号 × 4：

| 偏移 | 内容 | 偏移 | 内容 |
| --- | --- | --- | --- |
| 0x00 | 初始 MSP（`_estack`） | 0x18 | UsageFault |
| 0x04 | Reset_Handler（最低位必为 1） | 0x2C / 0x38 / 0x3C | SVC / PendSV / SysTick |
| 0x08 / 0x0C | NMI / HardFault | 0x40 起 | 外设 IRQ0、IRQ1 …（芯片相关） |
| 0x10 / 0x14 | MemManage / BusFault | 0x1C~0x28 | 保留 |

启动文件里用 `.word` 列表把它放进 `.isr_vector` 段，并为每个处理函数定义**弱符号**：

```asm
    .section .isr_vector,"a",%progbits
g_pfnVectors:
    .word _estack, Reset_Handler, NMI_Handler, HardFault_Handler  /* ……其余略 */
    .weak      NMI_Handler
    .thumb_set NMI_Handler, Default_Handler   /* 你不写，就落到默认死循环 */
```

在 `stm32f1xx_it.c` 里写同名强符号 `USART1_IRQHandler` 即可覆盖；名字必须与启动文件**一字不差**，大小写错一个字母就成了「没人调用的函数」，中断一来卡在 `Default_Handler`（`b .`）。0x04 项最低位为 0 会让 CPU 试图进入 ARM 状态而触发 UsageFault。

## 四、Reset_Handler：启动文件的真正工作

以 GCC 启动文件为例（CubeMX 生成的 `.s` 大同小异，`SystemInit` 的位置因版本而异，以自己工程为准）：

```asm
Reset_Handler:
    ldr   sp, =_estack            /* 有的版本显式设一次 SP */
    ldr   r0, =_sdata             /* .data 在 RAM 的起点 */
    ldr   r1, =_edata
    ldr   r2, =_sidata            /* .data 初值在 Flash 的位置 */
1:  cmp   r0, r1
    bcs   2f
    ldr   r3, [r2], #4            /* 从 Flash 读一个字 */
    str   r3, [r0], #4            /* 写进 RAM */
    b     1b
2:  ldr   r0, =_sbss              /* 清零 .bss */
    ldr   r1, =_ebss
    movs  r3, #0
3:  cmp   r0, r1
    bcs   4f
    str   r3, [r0], #4
    b     3b
4:  bl    SystemInit              /* 系统初始化：FPU、时钟复位、VTOR */
    bl    __libc_init_array       /* 静态构造函数 / constructor 属性函数 */
    bl    main
    b     .                       /* main 返回就停在这 */
```

逐步回答「为什么需要」：

| 步骤 | 解决什么问题 | 不做会怎样 |
| --- | --- | --- |
| 复制 `.data` | C 语言保证 `int a = 5;` 开机即 5，初值只能存在 Flash（掉电不丢） | 全局变量是 RAM 随机值，初始化「失效」 |
| 清零 `.bss` | C 语言保证未初始化的全局 / `static` 为 0 | 状态机初值、计数器莫名其妙不是 0 |
| `SystemInit` | F4 上开 FPU 访问、复位 RCC 到默认、设置 `SCB->VTOR` | 浮点指令触发 UsageFault；向量表指错位置 |
| `__libc_init_array` | 执行 `.init_array` 里的函数：C++ 全局对象构造、`__attribute__((constructor))` | C++ 全局对象未构造就被使用 |
| `main` | 用户程序 | — |

> [!WARNING] main 之前别依赖全局变量
> `.data` 复制与 `.bss` 清零完成前，全局变量都不可靠；有的版本把 `SystemInit` 放在复制 `.data` 之前，它内部就不能依赖有初值的全局变量。

## 五、链接脚本：段放在哪里

链接脚本（`STM32F103C8Tx_FLASH.ld` 之类）回答三个问题：**芯片有哪些存储区域、每个段放进哪个区域、栈顶放在哪**。

```text
MEMORY
{
  FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 64K   /* F103C8 示例，以手册为准 */
  RAM   (xrw) : ORIGIN = 0x20000000, LENGTH = 20K
}
_estack         = ORIGIN(RAM) + LENGTH(RAM);        /* 0x20005000，栈顶 */
_Min_Heap_Size = 0x200;  _Min_Stack_Size = 0x400;   /* 链接期检查用的最小值 */

SECTIONS
{
  .isr_vector : { KEEP(*(.isr_vector)) } >FLASH     /* 向量表必须在最前 */
  .text       : { *(.text*) *(.rodata*) } >FLASH    /* 代码与常量 */
  _sidata = LOADADDR(.data);
  .data : { _sdata = .; *(.data*) _edata = .; } >RAM AT> FLASH
  .bss  : { _sbss = .; *(.bss*) *(COMMON) _ebss = .; } >RAM
  ._user_heap_stack : { . = . + _Min_Heap_Size; . = . + _Min_Stack_Size; } >RAM
}
```

要点：

- `>RAM AT> FLASH` 表示 `.data` 的**运行地址（VMA）在 RAM，装载地址（LMA）在 Flash**，启动代码正是把 LMA 处的内容搬到 VMA。
- `KEEP` 防止 `--gc-sections` 把没有被引用的向量表当垃圾删掉（删了就是「烧录成功但完全不运行」）。
- `_user_heap_stack` 并不分配真正的堆栈，它只是**占位并做链接期检查**：`.data + .bss + 最小堆 + 最小栈` 超过 RAM，链接就报 `region 'RAM' overflowed`。运行时的堆由 newlib 的 `_sbrk` 从 `.bss` 末尾（符号 `end`）向上长，栈从 `_estack` 向下长，二者在中间相遇时**没有任何硬件保护**。

<figure class="fig">
<svg viewBox="0 0 760 346" class="dg" role="img" aria-label="图 2：F103C8（64 KB Flash，20 KB RAM）的内存布局，.data 在 Flash 中有一份初值镜像">
<text class="th" x="210" y="20" text-anchor="middle">Flash（上电保留）</text>
<text class="th" x="540" y="20" text-anchor="middle">SRAM（上电随机）</text>
<rect class="b3" x="100" y="40" width="220" height="36" rx="4"/>
<rect class="b1" x="100" y="76" width="220" height="70" rx="4"/>
<rect class="b5" x="100" y="146" width="220" height="40" rx="4"/>
<rect class="b2" x="100" y="186" width="220" height="36" rx="4"/>
<rect class="bg" x="100" y="222" width="220" height="60" rx="4"/>
<text class="t" x="210" y="58" text-anchor="middle" dominant-baseline="middle">.isr_vector 向量表</text>
<text class="t" x="210" y="111" text-anchor="middle" dominant-baseline="middle">.text 代码</text>
<text class="t" x="210" y="166" text-anchor="middle" dominant-baseline="middle">.rodata 常量</text>
<text class="t" x="210" y="204" text-anchor="middle" dominant-baseline="middle">.data 初值镜像 (LMA)</text>
<text class="ts" x="210" y="252" text-anchor="middle" dominant-baseline="middle">空闲</text>
<text class="tm" x="92" y="40" text-anchor="end" dominant-baseline="middle">0x08000000</text>
<text class="tm" x="92" y="186" text-anchor="end" dominant-baseline="middle">0x08005D08</text>
<text class="tm" x="92" y="282" text-anchor="end" dominant-baseline="middle">0x08010000</text>
<rect class="b2" x="440" y="40" width="200" height="36" rx="4"/>
<rect class="b1" x="440" y="76" width="200" height="60" rx="4"/>
<rect class="b3" x="440" y="136" width="200" height="50" rx="4"/>
<rect class="bg" x="440" y="186" width="200" height="50" rx="4"/>
<rect class="b4" x="440" y="236" width="200" height="50" rx="4"/>
<text class="t" x="540" y="58" text-anchor="middle" dominant-baseline="middle">.data 1148 B (VMA)</text>
<text class="t" x="540" y="106" text-anchor="middle" dominant-baseline="middle">.bss 7892 B</text>
<text class="t" x="540" y="161" text-anchor="middle" dominant-baseline="middle">heap ↑ 2 KB（示例）</text>
<text class="ts" x="540" y="211" text-anchor="middle" dominant-baseline="middle">空闲 5296 B</text>
<text class="t" x="540" y="261" text-anchor="middle" dominant-baseline="middle">stack ↓ 4 KB（示例）</text>
<text class="tm" x="648" y="40" dominant-baseline="middle">0x20000000</text>
<text class="tm" x="648" y="76" dominant-baseline="middle">0x2000047C</text>
<text class="tm" x="648" y="136" dominant-baseline="middle">0x20002350</text>
<text class="tm" x="648" y="286" dominant-baseline="middle">0x20005000</text>
<line class="la" x1="320" y1="204" x2="440" y2="58" marker-end="url(#arr-a)"/>
<text class="ta" x="395" y="150" text-anchor="middle">启动代码复制</text>
<rect class="bg" x="20" y="306" width="720" height="28" rx="7"/>
<text class="ts" x="380" y="320" text-anchor="middle" dominant-baseline="middle">高度不按比例 · 栈顶 _estack = RAM 末尾 · 堆栈在 RAM 中间相遇时没有硬件保护</text>
</svg>
<figcaption>图 2：F103C8（64 KB Flash，20 KB RAM）的内存布局，.data 在 Flash 中有一份初值镜像</figcaption>
</figure>

## 六、读懂 size 与 map

编译后最先该看的是 `arm-none-eabi-size`：

```text
$ arm-none-eabi-size build/project.elf
   text    data     bss     dec     hex filename
  23816    1148    7892   32856    8058 project.elf
```

- **text**：只读内容，含 `.isr_vector`、`.text`、`.rodata`，占 Flash；
- **data**：已初始化全局变量，**同时占 Flash（初值）和 RAM（运行）**；
- **bss**：未初始化全局变量，只占 RAM；
- 因此 **Flash 用量 = text + data，静态 RAM 用量 = data + bss**。`dec` 是三者之和，没有物理意义，别拿它当 Flash 用量。

想知道谁最占地方，让链接器输出 `.map`（`-Wl,-Map=build/project.map`，并开启 `-Wl,--gc-sections`），其中片段长这样：

```text
.data           0x20000000      0x47c load address 0x08005d08
 *(.data*)
 .data.SystemCoreClock  0x20000000  0x4 system_stm32f1xx.o
.bss            0x2000047c     0x1ed4
 .bss.rx_buf    0x20000480    0x400  usart.o
 *fill*
```

用 `arm-none-eabi-nm -S --size-sort -r project.elf | head` 可以按大小列出符号，一眼看到「谁是 1 KB 的大数组」。

## 七、VTOR：向量表可以搬家

`SCB->VTOR` 保存向量表的基地址，复位值为 0。写入新值后，之后的异常都从新地址取向量。典型场景：

- **Bootloader + App**：App 链接在 `0x0800_8000` 之类的地址，向量表跟着在那里，跳转前必须让 VTOR 指向它；
- **把向量表放进 RAM**，运行时动态改中断入口（需要先把表复制到 RAM，对齐满足手册要求，一般按表大小向上取 2 的幂对齐，以所用内核手册为准）。

HAL 工程里 `system_stm32xxxx.c` 的 `SystemInit` 会写 `SCB->VTOR = FLASH_BASE | VECT_TAB_OFFSET`，所以 App 端有两处必须同步修改：链接脚本的 `FLASH ORIGIN` 与 `VECT_TAB_OFFSET`。完整跳转流程见 [烧录与 Bootloader](#/tools/bootloader)，最小骨架是：读新 App 向量表第 0 项设 MSP、写 `SCB->VTOR = app_addr`、再跳到第 1 项（先 `__disable_irq()`，关掉 Bootloader 用过的外设与 SysTick）。

## 例子：用 size 输出算 RAM 还剩多少

上面的示例工程跑在 F103C8（RAM 20 KB = 20480 B，Flash 64 KB = 65536 B），`size` 给出 text=23816、data=1148、bss=7892。

```text
Flash 用量 = text + data = 23816 + 1148 = 24964 B   → 24964 / 65536 ≈ 38.1 %
静态 RAM   = data + bss  = 1148 + 7892  = 9040 B    →  9040 / 20480 ≈ 44.1 %
堆栈可用   = 20480 - 9040 = 11440 B (= 0x2CB0)
```

- `.bss` 终点（符号 `end`）= `0x2000_0000 + 0x47C + 0x1ED4 = 0x2000_2350`；
- 栈顶 `_estack = 0x2000_5000`，二者之差 `0x5000 - 0x2350 = 0x2CB0 = 11440 B`，正好吻合；
- 若把 heap 定 2048 B、stack 定 4096 B，总计 6144 B，**余量 11440 - 6144 = 5296 B**，约 26 % RAM 留作安全空间。

这个余量不是奢侈：中断嵌套、`printf` 的内部缓冲与浮点格式化都会瞬间吃掉几百字节栈。若余量算出来是负数，链接器会直接报错；若余量只剩几十字节，说明系统「能链接、不稳定」，应优先去掉大数组或改用 `static` 池（见 [内存、栈与堆优化](#/advanced/memory)）。

## 深化：栈溢出为什么不报错，而是悄悄改写别人的变量

栈向低地址增长，堆向高地址增长。栈如果越过中间空闲区继续向下，会先踩到堆，再踩到 `.bss` 里排在最后的变量，而 Cortex-M3/M4 的 SRAM 没有默认保护。现象是：**某个全局变量莫名其妙变值，且每次都是在调用深层函数之后**，调试器断点、查表都找不到原因。

三种检查办法：启动后把空闲区填魔术字 `0xA5A5A5A5`，运行后从下往上找第一个被改的字得到**栈水位**；用 `-fstack-usage` 看每个函数栈帧；在有 MPU 的芯片上给栈底设保护窗口，越界即触发 MemManage（见 [HardFault 排查](#/tools/hardfault)）。

## 延伸阅读

- [Cortex-M 内核：寄存器、特权级与异常入栈](#/stm32/cortex-m)：异常入栈的 8 个字、EXC_RETURN 与 PendSV

## 常见坑

1. 修改链接脚本 `FLASH ORIGIN` 却忘了同步 `VECT_TAB_OFFSET`，App 从 Bootloader 跳转后第一次中断就 HardFault。
2. 中断函数名拼错（如 `USART1_IRQhandler`），编译不报错，运行时落进 `Default_Handler` 死循环。
3. 自己写的启动代码漏掉清 `.bss`，全局变量「有时是 0 有时不是」，热复位与冷启动表现不同。
4. 大数组放在函数内局部变量里，栈瞬间爆掉；应改为 `static` 或放进 `.bss`。
5. 只看 `size` 的 `dec` 当 Flash 用量；忘了 `.data` 的初值镜像也要占 Flash。
6. 开了 `--gc-sections` 却没给向量表加 `KEEP`，下载成功、芯片完全不起动。

## 自测题

> [!QUESTION] 复位后内核从哪里取得 MSP 和 PC 的初值？
> 从向量表：地址 `0x0000_0000` 的第 0 个字装入 MSP，第 1 个字（`0x0000_0004`）装入 PC，即 Reset_Handler 入口，其最低位为 1 表示 Thumb 状态。主 Flash 启动时 `0x0800_0000` 被别名到 0。

> [!QUESTION] 为什么启动文件必须把 .data 从 Flash 复制到 RAM？
> 掉电后 RAM 内容丢失，已初始化全局变量的初值只能存在 Flash；启动时由启动代码按 `_sidata → _sdata.._edata` 复制到 RAM，`int a = 5;` 才能在 `main` 之前就是 5。

> [!QUESTION] `size` 输出 text=23816、data=1148、bss=7892，Flash 和静态 RAM 各用多少？
> Flash = text + data = 24964 B；静态 RAM = data + bss = 9040 B。`data` 在 Flash 与 RAM 各占一份，`bss` 只占 RAM。

> [!QUESTION] 20 KB RAM、静态占用 9040 B，堆栈最多能分到多少？
> 20480 - 9040 = 11440 B。若堆 2048 B、栈 4096 B，余量 5296 B。余量过小说明栈溢出风险高。

> [!QUESTION] 中断服务函数写了却从不被调用，最常见的原因是什么？
> 函数名与启动文件向量表里的符号不一致（拼写或大小写），弱符号没被覆盖，中断仍落到 `Default_Handler`；也可能是没有使能 NVIC 对应通道。
