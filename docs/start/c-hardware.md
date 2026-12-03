---
level: 基础
tags: [C语言, volatile, 位运算, 内存, 硬件基础]
summary: 嵌入式 C 语言的关键不是语法，而是位运算、volatile、指针与内存布局如何映射到真实硬件。
---

# C 语言与硬件基础

> [!ABSTRACT] 一句话版本
> - 单片机程序本质是对**寄存器地址**读写，C 的位运算和指针正好表达这件事。
> - `volatile` 用来告诉编译器「这个地址的值会被硬件改变」，不能优化掉重复读取。
> - 栈、堆、全局区在单片机上空间有限；不理解布局，迟早遇到莫名复位。

## 一、寄存器就是内存地址

外设寄存器被映射到统一的地址空间。往某个地址写 1，就是把引脚拉高；读某个地址，就是读取引脚电平。

```c
#define P1  (*(volatile unsigned char *)0x90)
P1 = 0x01;        // 最低位输出高电平
P1 |= 0x02;       // 置位第 1 位，不影响其他位
P1 &= ~0x04;      // 清位第 2 位
```

这三行分别是**赋值、置位、清位**。后面的驱动代码几乎都是它们的组合。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：固件里的四类内存，栈和堆最容易在小 MCU 上出问题">
<text class="ts" x="380" y="24" text-anchor="middle">寄存器是地址，变量是内存，代码也是内存</text>
<rect class="b1" x="30" y="65" width="150" height="50" rx="9"/>
<rect class="b2" x="215" y="65" width="150" height="50" rx="9"/>
<rect class="b3" x="400" y="65" width="150" height="50" rx="9"/>
<rect class="b5" x="585" y="65" width="145" height="50" rx="9"/>
<line class="l" x1="180" y1="90" x2="215" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="90" x2="400" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="90" x2="585" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="105" y="81" text-anchor="middle" dominant-baseline="middle">Flash</text>
<text class="ts" x="105" y="100" text-anchor="middle" dominant-baseline="middle">代码 / 常量</text>
<text class="ts" x="290" y="81" text-anchor="middle" dominant-baseline="middle">全局区</text>
<text class="ts" x="290" y="100" text-anchor="middle" dominant-baseline="middle">全局 / static</text>
<text class="ts" x="475" y="81" text-anchor="middle" dominant-baseline="middle">栈</text>
<text class="ts" x="475" y="100" text-anchor="middle" dominant-baseline="middle">局部变量 / 调用</text>
<text class="ts" x="657" y="81" text-anchor="middle" dominant-baseline="middle">堆</text>
<text class="ts" x="657" y="100" text-anchor="middle" dominant-baseline="middle">malloc</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">栈溢出 ≈ 随机复位 · 堆碎片 ≈ 用着用着就分配失败</text>
</svg>
<figcaption>图 1：固件里的四类内存，栈和堆最容易在小 MCU 上出问题</figcaption>
</figure>

## 二、位运算的四个常用动作

| 动作 | 写法 | 说明 |
| --- | --- | --- |
| 置位 | `x |= (1<<n)` | 只把第 n 位设为 1 |
| 清位 | `x &= ~(1<<n)` | 只把第 n 位设为 0 |
| 翻转 | `x ^= (1<<n)` | 第 n 位取反 |
| 判位 | `if (x & (1<<n))` | 检查第 n 位 |

> [!TIP] 用宏给位起名字
> `#define LED_PIN (1<<0)` 比裸写 `0x01` 可读得多，改引脚时只改一处。

## 三、volatile 什么时候必须加

- 被硬件改变的状态寄存器（如串口接收标志）；
- 在中断里修改、主循环里读取的变量；
- 内存映射外设寄存器。

不加 `volatile` 时，编译器可能把「重复读同一个地址」优化成一次读，程序表现为你永远看不到标志变化。

## 四、内存布局初识

- **全局区 / 静态区**：编译时确定，放全局变量与 `static`。
- **栈**：局部变量、函数调用现场。中断嵌套和多任务都会吃栈。
- **堆**：`malloc` 的区域。小内存 MCU 上尽量少用，碎片化后很难回收。

STM32 的启动文件里定义了栈和堆大小，栈溢出通常表现为随机的硬故障或复位，见 [内存、栈与堆优化](#/advanced/memory)。

## 例子：用位操作改寄存器

假设 P1 接了 4 个 LED，当前值是 `0xA5`，要把第 2 位置 1、第 3 位清 0，其他位不变：

```c
unsigned char p1 = 0xA5;          // 1010 0101
p1 |=  (1 << 2);                  // 1010 0101 → 1010 0101（本来就是 1）
p1 &= ~(1 << 3);                  // 1010 0101 → 1001 0101
```

再看一个中断共享变量的例子：

```c
volatile unsigned char rx_done = 0;   // 中断里置 1，主循环里查询
void uart_isr(void) interrupt 4 { rx_done = 1; }
```

去掉 `volatile` 后，编译器可能把主循环里的 `while(!rx_done);` 优化成死循环——因为它认为这个变量没人改。

## 深化：位操作是对的，类型宽度不一定是

- 51 的 `int` 常是 16 位，STM32 上是 32 位；跨芯片移植时不要假设宽度。
- 用 `<stdint.h>` 里的 `uint8_t` / `uint32_t` 明确宽度，寄存器操作尤其如此。
- 中断里修改的变量要加 `volatile`，多字节变量还要考虑原子性。

> [!TIP] 跨芯片先定类型宽度
> 同样一句 `int x = 65535;`，在两种芯片上结果可能完全不同。

## 进阶：原子操作与内存屏障

8 位机上对一个 16 位变量赋值不是原子操作：中断可能在写低字节后、写高字节前到来，主循环读到高低字节来自两个时刻的值。

```c
volatile uint16_t counter;
__disable_irq();
counter++;
__enable_irq();
```

更优雅的做法是用 `LDREX/STREX`（Cortex-M3 以上）或关中断的临界区宏。

另一个容易忽略的是**编译器重排**：`volatile` 保证不被优化掉，但不保证多变量顺序。外设寄存器访问顺序敏感时，需要编译器屏障 `__asm volatile("" ::: "memory")`，或用 CMSIS 提供的 `__DSB()` / `__ISB()`。

## 常见坑

1. 用 `=` 改寄存器把其他位一起清掉
2. 该加 volatile 的标志位没加
3. 在大栈上开大数组
4. 在整个项目里随意使用 malloc
5. 假设 int 在所有 MCU 上都是 32 位

## 自测题

> [!QUESTION] 寄存器置位和清位应该怎么写？
> 置位用 `x |= (1<<n)`，清位用 `x &= ~(1<<n)`，翻转用 `x ^= (1<<n)`；避免直接赋值影响其他位。

> [!QUESTION] volatile 的作用是什么？
> 告诉编译器该变量可能被硬件或中断改变，不能优化掉重复读取；常用于状态寄存器和中断共享标志。

> [!QUESTION] 51 与 STM32 上 C 语言最容易踩的类型坑是什么？
> int 宽度不同（常见 16 位与 32 位）；跨芯片代码应使用 stdint.h 的固定宽度类型。

> [!QUESTION] 为什么小内存 MCU 上要少用 malloc？
> 堆空间有限且容易产生碎片，分配失败难以预测；能用静态缓冲区就别动态分配。
