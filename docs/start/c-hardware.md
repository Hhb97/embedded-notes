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

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：四种位操作分别只影响目标位，其余位保持不变">
<text class="th" x="380" y="30" text-anchor="middle">四个位操作，各自只动一位</text>
<text class="ts" x="110" y="98" dominant-baseline="middle">x = 0xA5</text>
<text class="ts" x="198" y="58" text-anchor="middle">b7</text>
<rect class="b1" x="170" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="198" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="260" y="58" text-anchor="middle">b6</text>
<rect class="b1" x="232" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="260" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="322" y="58" text-anchor="middle">b5</text>
<rect class="b1" x="294" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="322" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="384" y="58" text-anchor="middle">b4</text>
<rect class="b1" x="356" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="384" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="446" y="58" text-anchor="middle">b3</text>
<rect class="b1" x="418" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="446" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="508" y="58" text-anchor="middle">b2</text>
<rect class="b1" x="480" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="508" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="570" y="58" text-anchor="middle">b1</text>
<rect class="b1" x="542" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="570" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="632" y="58" text-anchor="middle">b0</text>
<rect class="b1" x="604" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="632" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<rect class="b2" x="60" y="134" width="320" height="58" rx="9"/>
<text class="tb" x="84" y="158" dominant-baseline="middle">置位</text>
<text class="tm" x="134" y="158" dominant-baseline="middle">x |= (1&lt;&lt;3)</text>
<text class="ts" x="220" y="180" text-anchor="middle" dominant-baseline="middle">b3 变 1，其余七位不动</text>
<rect class="b4" x="400" y="134" width="320" height="58" rx="9"/>
<text class="tb" x="424" y="158" dominant-baseline="middle">清位</text>
<text class="tm" x="474" y="158" dominant-baseline="middle">x &amp;= ~(1&lt;&lt;5)</text>
<text class="ts" x="560" y="180" text-anchor="middle" dominant-baseline="middle">b5 变 0，其余七位不动</text>
<rect class="b3" x="60" y="204" width="320" height="58" rx="9"/>
<text class="tb" x="84" y="228" dominant-baseline="middle">翻转</text>
<text class="tm" x="134" y="228" dominant-baseline="middle">x ^= (1&lt;&lt;0)</text>
<text class="ts" x="220" y="250" text-anchor="middle" dominant-baseline="middle">b0 取反，其余七位不动</text>
<rect class="b5" x="400" y="204" width="320" height="58" rx="9"/>
<text class="tb" x="424" y="228" dominant-baseline="middle">判位</text>
<text class="tm" x="474" y="228" dominant-baseline="middle">if (x &amp; (1&lt;&lt;7))</text>
<text class="ts" x="560" y="250" text-anchor="middle" dominant-baseline="middle">只读不改，b7 为 1 则成立</text>
<rect class="bg" x="40" y="276" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="294" text-anchor="middle" dominant-baseline="middle">错误写法 x = 0x08 会把另外七位一起清掉，而这七位可能正控制着别的外设</text>
<text class="ts" x="380" y="312" text-anchor="middle" dominant-baseline="middle">改寄存器永远是「读—改—写」：用 |= &amp;= ^= ，而不是 =</text>
</svg>
<figcaption>图 2：四种位操作与它们各自影响的位。记住它们，驱动代码就写掉一大半</figcaption>
</figure>

四个动作里，最容易出事的是**用 `=` 代替 `|=`**：

```c
P1 = 0x08;        // 错：b3 置 1 的同时，另外七位全被清成 0
P1 |= 0x08;       // 对：只动 b3
```

在只接了一个 LED 的练习板上，这两行看起来效果一样，所以坑会一直埋着。等到同一个端口上还挂着继电器或片选信号时，一句 `P1 = 0x08` 就会把它们一起关掉，而现象往往是「改了 LED 的代码，结果屏幕黑了」。

> [!WARNING] 读—改—写不是原子的
> `P1 |= 0x08` 展开后是「读 P1 → 或上 0x08 → 写回 P1」三步。如果中断在中间修改了 P1 的其他位，写回时会把中断的修改覆盖掉。多处代码共用一个端口时，要么关中断保护，要么用芯片提供的位寻址（51 的 `P1_3 = 1`）。

## 三、volatile 什么时候必须加

- 被硬件改变的状态寄存器（如串口接收标志）；
- 在中断里修改、主循环里读取的变量；
- 内存映射外设寄存器。

不加 `volatile` 时，编译器可能把「重复读同一个地址」优化成一次读。看这段等标志的代码：

```c
uint8_t flag;                 // 漏了 volatile
void main(void) {
    while (flag == 0) { }     // 等中断把 flag 置 1
    do_work();
}
```

编译器看到循环体里没人改 `flag`，就把它读一次装进寄存器，循环里只比较寄存器——于是中断改了内存里的 `flag` 也没用，**程序永远卡在这个 while**。

这个坑有两个讨厌之处：一是 `-O0` 下常常「正常」，开了优化才出问题，于是容易误判成「编译器 bug」；二是加上 `volatile` 后现象立刻消失，但如果不理解原因，下次换个地方还会再犯。

反过来也别滥用。`volatile` 会禁止编译器把变量放进寄存器，循环里每次都要访存。一个只在主循环里用的计数器加上 `volatile`，白白慢几倍。判断标准只有一条：**这个变量会不会在「当前这段代码」之外被改变**——会，就加；不会，就别加。

## 四、内存布局初识

- **全局区 / 静态区**：编译时确定，放全局变量与 `static`。
- **栈**：局部变量、函数调用现场。中断嵌套和多任务都会吃栈。
- **堆**：`malloc` 的区域。小内存 MCU 上尽量少用，碎片化后很难回收。

STM32 的启动文件里定义了栈和堆大小，栈溢出通常表现为随机的硬故障或复位，见 [内存、栈与堆优化](#/advanced/memory)。

**栈到底要多大？** 粗略估法：把调用最深的那条路径上每个函数的局部变量加起来，再加上中断现场（Cortex-M 自动压 8 个字 = 32 字节，加上 ISR 自己的局部变量），最后乘 1.5 留余量。举个数：主路径占 400 字节，最深的 ISR 占 200 字节，允许一层嵌套，那就是 (400 + 200×2) × 1.5 = 1200 字节，栈配 1.5 KB 比较稳妥。

**栈溢出长什么样？** 它不会报错，而是悄悄把栈底下方的全局变量改掉。典型现象是：某个和当前代码毫无关系的全局变量莫名其妙变了值，或者函数返回后跑飞（返回地址被覆盖）。一旦出现「只有在调用某个深层函数之后才出问题」，就该怀疑栈。

> [!TIP] 用填充法量实际栈深度
> 启动时把整个栈区填成固定值（比如 `0xAA`），跑一段时间后看还有多少没被覆盖，> 就知道实际用掉了多少。这比估算准得多，很多 RTOS 自带这个功能。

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
