---
level: 基础
tags: [C 语言, 位操作, volatile, 指针, 结构体, 字节序]
summary: 嵌入式 C 的高频考点：位掩码、volatile、定宽整数、寄存器指针、结构体对齐与字节序、函数指针，附 12 位 ADC 打包例子。
---

# 嵌入式 C 语言必会：位操作、volatile、指针与结构体

> [!ABSTRACT] 一句话版本
> - 寄存器、标志位、协议字段都是「几个 bit」：置位、清零、翻转、测试加掩码，就能写出不伤其他位的代码。
> - `volatile` 不是性能开关，而是告诉编译器「这个值会在你看不见的地方变」；漏写它，`-O0` 正常、`-O2` 死循环。
> - 结构体有填充、整数有字节序、有符号溢出是未定义行为：这三件事决定代码能否跨平台、跨优化级别跑对。

[C 语言与硬件基础](#/start/c-hardware)讲了「寄存器就是地址」；这一页展开驱动里天天碰到的 C 细节。

## 一、位操作：四个套路加一个掩码

```c
REG |=  (1u << n);          // 置位：该位变 1，其余不变
REG &= ~(1u << n);          // 清零：该位变 0，其余不变
REG ^=  (1u << n);          // 翻转
if (REG & (1u << n)) { }    // 测试：非 0 即该位为 1
```

<figure class="fig">
<svg viewBox="0 0 760 304" class="dg" role="img" aria-label="图 1：置位、清零、翻转都靠掩码，只动目标位">
<text class="ts" x="380" y="20" text-anchor="middle">蓝色行是掩码，橙色格是被改动的位</text>
<rect class="b" x="280" y="53" width="320" height="26"/>
<text class="tm" x="300" y="70" textLength="296" lengthAdjust="spacing">0 1 0 1 0 0 0 1</text>
<text class="t" x="30" y="70" text-anchor="start">REG 原值</text>
<text class="tb" x="626" y="70" text-anchor="start">0x51</text>
<rect class="b1" x="280" y="87" width="320" height="26"/>
<rect class="b3" x="444" y="89" width="34" height="22"/>
<text class="tm" x="300" y="104" textLength="296" lengthAdjust="spacing">0 0 0 0 1 0 0 0</text>
<text class="t" x="30" y="104" text-anchor="start">置位  REG |= (1u &lt;&lt; 3)</text>
<text class="tb" x="626" y="104" text-anchor="start">0x08</text>
<rect class="b2" x="280" y="121" width="320" height="26"/>
<rect class="b3" x="444" y="123" width="34" height="22"/>
<text class="tm" x="300" y="138" textLength="296" lengthAdjust="spacing">0 1 0 1 1 0 0 1</text>
<text class="t" x="30" y="138" text-anchor="start">结果</text>
<text class="tb" x="626" y="138" text-anchor="start">0x59</text>
<rect class="b1" x="280" y="155" width="320" height="26"/>
<rect class="b3" x="326" y="157" width="34" height="22"/>
<text class="tm" x="300" y="172" textLength="296" lengthAdjust="spacing">1 0 1 1 1 1 1 1</text>
<text class="t" x="30" y="172" text-anchor="start">清零  REG &amp;= ~(1u &lt;&lt; 6)</text>
<text class="tb" x="626" y="172" text-anchor="start">0xBF</text>
<rect class="b2" x="280" y="189" width="320" height="26"/>
<rect class="b3" x="326" y="191" width="34" height="22"/>
<text class="tm" x="300" y="206" textLength="296" lengthAdjust="spacing">0 0 0 1 1 0 0 1</text>
<text class="t" x="30" y="206" text-anchor="start">结果</text>
<text class="tb" x="626" y="206" text-anchor="start">0x19</text>
<rect class="b1" x="280" y="223" width="320" height="26"/>
<rect class="b3" x="563" y="225" width="34" height="22"/>
<text class="tm" x="300" y="240" textLength="296" lengthAdjust="spacing">0 0 0 0 0 0 0 1</text>
<text class="t" x="30" y="240" text-anchor="start">翻转  REG ^= (1u &lt;&lt; 0)</text>
<text class="tb" x="626" y="240" text-anchor="start">0x01</text>
<rect class="b2" x="280" y="257" width="320" height="26"/>
<rect class="b3" x="563" y="259" width="34" height="22"/>
<text class="tm" x="300" y="274" textLength="296" lengthAdjust="spacing">0 0 0 1 1 0 0 0</text>
<text class="t" x="30" y="274" text-anchor="start">结果</text>
<text class="tb" x="626" y="274" text-anchor="start">0x18</text>
<text class="ts" x="300" y="48" text-anchor="start">bit7</text>
<text class="ts" x="596" y="48" text-anchor="end">bit0</text>
</svg>
<figcaption>图 1：同一个寄存器连续三次操作（0x51 → 0x59 → 0x19 → 0x18），只有掩码点名的位变化</figcaption>
</figure>

为什么不直接 `REG = 0x08`？那是**整体覆盖**，其他位一起被清掉，现象是「点亮这个灯，另一个灯莫名其妙灭了」。三个必踩的坑：

1. **整型提升**：`uint8_t a = 0x80;` 时 `~a` 是 `int`（32 位平台为 `0xFFFFFF7F`），`if (~a == 0x7F)` 为假；应写 `(uint8_t)~a == 0x7F`。
2. **移位宽度**：Keil C51 的 `int` 只有 16 位，`1 << 15` 已溢出符号位，`1 << 16` 是未定义行为；位号可能 ≥ 15 时写 `1UL << n`。
3. **多位字段先清后写**：

```c
#define MODE_POS  4u
#define MODE_MSK  (0x7u << MODE_POS)               // bit6:4，共 3 位
REG = (REG & ~MODE_MSK) | (((uint32_t)mode << MODE_POS) & MODE_MSK);
```

新值也要 `& MSK`，防止 `mode` 越界冲进邻居位。位域（`struct { unsigned a : 3; }`）的位序由编译器决定，**寄存器与通信协议一律用掩码**。

## 二、volatile：让编译器别自作聪明

编译器假设「没人在背后改我的变量」。下面的代码 `-O0` 正常，`-O2` 卡死：

```c
uint8_t flag;                                // 缺 volatile
void EXTI0_IRQHandler(void) { flag = 1; }    // 中断里置位
int main(void) { while (!flag) { } }         // 等中断
```

循环体里没人写 `flag`，读一次就够了。优化后大致相当于（示意性的 Cortex-M 风格汇编）：

```text
    ldrb r3, [flag]     ; 只读这一次
loop:
    cmp  r3, #0
    beq  loop           ; r3 永远不变 → 原地死循环
```

写成 `volatile uint8_t flag;` 后，`ldrb` 回到循环内部，每轮重新访问内存。必须加 `volatile` 的三类场景：**外设寄存器**（轮询忙标志、连读两次不能合并）、**ISR 与主循环共享的变量**（标志位、环形缓冲 `head/tail`）、**被 DMA 改写的缓冲**。

`volatile` **不保证原子性**：8 位的 51 读 16 位变量要两次访问，中间被中断改了就读到「撕裂」的值，要用临界区。写法上，`volatile uint32_t *p` 是「指向 volatile 数据」（寄存器指针要这种），`uint32_t * volatile p` 是指针本身 volatile；只读状态寄存器可写 `const volatile uint32_t *`。

## 三、const、static 与定宽整数

`static` 局部变量寿命是整个程序、占 RAM、函数不可重入；`const` 全局在 Cortex-M 上放 Flash，Keil C51 要写 `code` 才进程序存储器。`int` 宽度随平台变（C51 为 16 位，Cortex-M 为 32 位），硬件与协议相关的变量一律用 `uint8_t`、`int16_t`、`uint32_t`。

```c
uint8_t i;
for (i = 10; i >= 0; i--) { }   // 死循环：无符号数永远 >= 0
if (-1 < 1u) { }                // 假：-1 转成 unsigned 变成 4294967295
```

无符号溢出是**回绕**（有定义）；有符号溢出是**未定义行为**，编译器可假设它不发生。毫秒计数 `uint32_t` 约 49.7 天回绕（2^32 ms ≈ 4.29×10^9 ms），超时判断要用减法：

```c
if ((uint32_t)(now - start) >= timeout) { }   // 回绕时仍正确
if (now >= start + timeout) { }               // 回绕时失效：start+timeout 先溢出变小
```

## 四、指针与内存映射 IO

用宏把地址变成可读写的左值（STM32F103 的 GPIOA 基址 0x40010800、ODR 偏移 0x0C，以手册为准）；或像 CMSIS 一样用结构体覆盖整个寄存器块，成员顺序必须与手册偏移一致：

```c
#define GPIOA_ODR  (*(volatile uint32_t *)0x4001080CUL)
GPIOA_ODR |= (1u << 5);                       // PA5 输出高

typedef struct { volatile uint32_t CRL, CRH, IDR, ODR, BSRR, BRR, LCKR; } GPIO_Regs;
#define GPIOA_P  ((GPIO_Regs *)0x40010800UL)  // GPIOA_P->ODR 即偏移 0x0C
```

8051 用 Keil 扩展 `sfr P1 = 0x90;`、`sbit LED = P1^0;`（非标准 C）。指针的坑：野指针、返回局部变量地址、数组越界；还有 Cortex-M 上地址 0 是合法的（Flash 或向量表别名），读空指针**不会立刻崩溃**，后面才炸，定位见 [HardFault 排查](#/tools/hardfault)。

## 五、结构体对齐与字节序

编译器让每个成员落在「自身大小的整数倍」地址上，结构体总大小补齐到最大成员对齐的倍数。

<figure class="fig">
<svg viewBox="0 0 760 172" class="dg" role="img" aria-label="图 2：结构体成员的填充与重排">
<text class="ts" x="380" y="16" text-anchor="middle">数字是字节偏移；虚线框是编译器插入的填充字节</text>
<rect class="b2" x="170" y="48" width="44" height="36"/>
<text class="ts" x="192" y="70" text-anchor="middle">a</text>
<rect class="bg" x="214" y="48" width="132" height="36"/>
<text class="ts" x="280" y="70" text-anchor="middle">pad ×3</text>
<rect class="b1" x="346" y="48" width="176" height="36"/>
<text class="ts" x="434" y="70" text-anchor="middle">b：uint32_t</text>
<rect class="b2" x="522" y="48" width="44" height="36"/>
<text class="ts" x="544" y="70" text-anchor="middle">c</text>
<rect class="bg" x="566" y="48" width="44" height="36"/>
<text class="ts" x="588" y="70" text-anchor="middle">pad</text>
<rect class="b3" x="610" y="48" width="88" height="36"/>
<text class="ts" x="654" y="70" text-anchor="middle">d：uint16_t</text>
<text class="ts" x="20" y="62" text-anchor="start">a, b, c, d 顺序</text>
<text class="tb" x="20" y="80" text-anchor="start">sizeof = 12</text>
<text class="ts" x="170" y="42" text-anchor="middle">0</text>
<text class="ts" x="214" y="42" text-anchor="middle">1</text>
<text class="ts" x="346" y="42" text-anchor="middle">4</text>
<text class="ts" x="522" y="42" text-anchor="middle">8</text>
<text class="ts" x="566" y="42" text-anchor="middle">9</text>
<text class="ts" x="610" y="42" text-anchor="middle">10</text>
<text class="ts" x="698" y="42" text-anchor="middle">12</text>
<rect class="b1" x="170" y="124" width="176" height="36"/>
<text class="ts" x="258" y="146" text-anchor="middle">b：uint32_t</text>
<rect class="b3" x="346" y="124" width="88" height="36"/>
<text class="ts" x="390" y="146" text-anchor="middle">d：uint16_t</text>
<rect class="b2" x="434" y="124" width="44" height="36"/>
<text class="ts" x="456" y="146" text-anchor="middle">a</text>
<rect class="b2" x="478" y="124" width="44" height="36"/>
<text class="ts" x="500" y="146" text-anchor="middle">c</text>
<text class="ts" x="20" y="138" text-anchor="start">按大小重排</text>
<text class="tb" x="20" y="156" text-anchor="start">sizeof = 8</text>
<text class="ts" x="170" y="118" text-anchor="middle">0</text>
<text class="ts" x="346" y="118" text-anchor="middle">4</text>
<text class="ts" x="434" y="118" text-anchor="middle">6</text>
<text class="ts" x="478" y="118" text-anchor="middle">7</text>
<text class="ts" x="522" y="118" text-anchor="middle">8</text>
</svg>
<figcaption>图 2：32 位 ARM 上成员按自身大小对齐，顺序不同 sizeof 就不同；重排省 4 字节</figcaption>
</figure>

`__attribute__((packed))` 能去掉填充，代价是未对齐访问：Cortex-M0/M0+ 直接 HardFault，M3/M4 允许但更慢。**通信帧不要整块 `memcpy` 结构体**，按字段逐字节序列化，才不受填充与字节序影响。

字节序：`0x12345678` 在 STM32（Cortex-M，小端）内存里从低地址到高地址是 `78 56 34 12`，在 Keil C51（大端）里是 `12 34 56 78`。

## 六、函数指针、宏与未定义行为

函数指针用于回调和命令表，比一长串 `switch` 好扩展；状态机常写成「状态 × 事件 → 处理函数」的表，见 [裸机架构与状态机](#/rtos/baremetal)。

```c
typedef void (*handler_t)(void);
typedef struct { uint8_t cmd; handler_t run; } cmd_item_t;
static const cmd_item_t table[] = { {0x01, led_on}, {0x02, led_off} };   // led_on/off 为已定义的函数
// 查表：if (table[i].cmd == c && table[i].run) table[i].run();   // 调用前判空
```

宏没有类型检查，参数会被重复求值：`#define MAX(a, b) ((a) > (b) ? (a) : (b))` 里 `MAX(i++, j)` 的 `i++` 可能执行两次。能用 `static inline` 或 `enum` 就不用宏；多语句宏包成 `do { ... } while (0)`。

未定义行为（UB）的特点是 `-O0` 正常、`-O2` 才炸。常见的有：有符号溢出（`INT_MAX + 1`）、移位越界（32 位上 `x << 32`）、数组越界、未初始化的局部变量、类型双关（`*(uint32_t *)&f`，应改用 `memcpy`）。

## 例子：把 12 位 ADC 值和两个状态位打包成 2 字节

约定 16 位字：bit15 = OVR（溢出）、bit14 = RDY（有效）、bit13:12 保留、bit11:0 = ADC 值。

```c
#define ST_OVR  (1u << 15)
#define ST_RDY  (1u << 14)

uint16_t pack(uint16_t adc, uint8_t rdy, uint8_t ovr) {
    return (adc & 0x0FFFu)                // 先限幅，防止多余位冲进状态位
         | (rdy ? ST_RDY : 0) | (ovr ? ST_OVR : 0);
}
```

手算：ADC = 2748 = 0xABC，RDY = 1，OVR = 0。

```text
w = (0xABC & 0x0FFF) | 0x4000 = 0x4ABC       即 0100 1010 1011 1100
线上字节：0x4A 0xBC（高字节在先）
解包：adc = 0x4ABC & 0x0FFF = 0xABC = 2748；rdy = (w >> 14) & 1 = 1；ovr = (w >> 15) & 1 = 0
电压 = 2748 / 4095 × 3.3 V ≈ 2.215 V
```

发送时用 `p[0] = w >> 8; p[1] = w;` 逐字节写，两个平台顺序一致；若直接发 `&w` 指向的两字节，STM32 先发 `BC`、C51 先发 `4A`，对端会解出 `0xBC4A`。

## 深化：`REG |= x` 不是原子操作

`REG |= x` 在 Cortex-M 上是「读 → 或 → 写」三步。主循环刚读完，中断改了同一寄存器，主循环再写回，中断的修改就丢了：现象是「偶尔某个输出位莫名恢复」，极难复现。

- STM32 的 GPIO 有 `BSRR`：`GPIOA->BSRR = 1u << 5` 置位、`GPIOA->BSRR = 1u << (5 + 16)` 清零，一次写完成，没有读-改-写。
- 共享变量 `count++` 也是读-改-写：最稳是**只让一方写**；必须双方写时用关中断临界区（`__disable_irq()` / `__enable_irq()`）包住，并尽量短。

## 延伸阅读

- [嵌入式 C 的陷阱：整数提升、对齐、字节序与未定义行为](#/advanced/c-ub)：这页的现象背后常见的 C 语言原因

## 常见坑

1. 用 `REG = 值` 改单个位，同寄存器其他位被一起清掉。
2. 对 `uint8_t` 取反后直接和常量比较，忘了整型提升。
3. ISR 与主循环共享的标志没写 `volatile`。
4. 无符号数倒数循环写成 `i >= 0`。
5. 结构体整块 `memcpy` 当通信帧，换平台后字节序与填充全变。

## 自测题

> [!QUESTION] `uint8_t a = 0x80;` 时 `if (~a == 0x7F)` 为什么是假？怎么改？
> `a` 先提升为 `int`，`~a` 是 `0xFFFFFF7F`，不等于 `0x7F`。改成 `(uint8_t)~a == 0x7F`。

> [!QUESTION] 主循环 `while (!flag);` 在 `-O2` 下卡死、`-O0` 正常，原因与修复？
> 编译器假设没人改 `flag`，把它读进寄存器后只比较寄存器，形成死循环。声明 `volatile` 后每轮都重新读内存。

> [!QUESTION] `struct { uint8_t a; uint32_t b; uint8_t c; uint16_t d; }` 在 32 位 ARM 上多大？怎么变小？
> 12 字节：a@0，填充 3，b@4，c@8，填充 1，d@10。按 b、d、a、c 重排后 4+2+1+1 = 8 字节，无需 packed。

> [!QUESTION] 毫秒计数是 `uint32_t`，为什么超时要写成 `now - start >= timeout`？
> 约 49.7 天后计数回绕。无符号减法在回绕时仍给出正确的经过时间；`start + timeout` 先溢出变小，会立刻判超时。

