---
level: 进阶
tags: [中断, ISR, 临界区, volatile, 竞态, 原子操作]
summary: ISR 该做什么、中断延迟由什么构成，以及共享变量为什么会被撕裂、volatile 为什么不够，并给出关中断、BASEPRI、无锁队列等修法与选型。
---

# 中断服务程序设计：共享数据、临界区与竞态

> [!ABSTRACT] 一句话版本
> - ISR 只搬运数据、清标志、置标志，重活留给主循环或任务；不阻塞、不 printf、不 malloc。
> - `volatile` 只保证「每次都真去读写」，不保证「读-改-写」不被打断；多字节或 `++` 都需要额外保护。
> - 保护手段按代价选：无锁环形缓冲优先，其次 BASEPRI / 短关中断，需要阻塞等待才上 RTOS 互斥量。

## 一、ISR 该做什么、不该做什么

ISR 会打断一切优先级比它低的代码，它每多跑 1 µs，别人的响应就晚 1 µs。原则就一条：**短**。

| 做法 | 评价 | 原因 |
| --- | --- | --- |
| 读数据寄存器、清标志、置标志 | 应该 | 几条指令 |
| 把数据写进环形缓冲 | 应该 | 时间固定，O(1) |
| `printf`、阻塞式串口发送 | 不要 | 115200 下一字节 86.8 µs，一行日志是毫秒级 |
| `malloc` / `free` | 不要 | 不可重入，耗时不定 |
| `while` 等标志、延时、长循环 | 不要 | 同级及更低优先级的中断全被挡住 |
| 调 RTOS 普通 API | 不行 | 只能用 `FromISR` 版本，见 [FreeRTOS](#/rtos/freertos) |

两种常用结构：**标志 + 主循环**（事件稀疏，如按键）和 **ISR 填环形缓冲、主循环解析**（数据流，如串口收包）。

<figure class="fig">
<svg viewBox="0 0 760 150" class="dg" role="img" aria-label="图 1：ISR 填缓冲、主循环解析的分工">
<rect class="b1" x="20" y="24" width="150" height="46" rx="8"/>
<rect class="b3" x="210" y="24" width="150" height="46" rx="8"/>
<rect class="b5" x="400" y="24" width="150" height="46" rx="8"/>
<rect class="b2" x="590" y="24" width="150" height="46" rx="8"/>
<line class="l" x1="170" y1="47" x2="210" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="360" y1="47" x2="400" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="47" x2="590" y2="47" marker-end="url(#arr)"/>
<text class="ts" x="95" y="47" text-anchor="middle" dominant-baseline="middle">外设事件</text>
<text class="ts" x="285" y="47" text-anchor="middle" dominant-baseline="middle">ISR：搬运、清标志</text>
<text class="ts" x="475" y="47" text-anchor="middle" dominant-baseline="middle">缓冲 / 标志</text>
<text class="ts" x="665" y="47" text-anchor="middle" dominant-baseline="middle">主循环：解析处理</text>
<rect class="bg" x="20" y="92" width="720" height="40" rx="9"/>
<text class="ta" x="380" y="112" text-anchor="middle" dominant-baseline="middle">缓冲是唯一的共享点：谁写哪个索引要事先说死</text>
</svg>
<figcaption>图 1：ISR 与主循环通过缓冲或标志交接，业务逻辑全留在主循环</figcaption>
</figure>

```c
#define RB_SIZE 64u                       // 必须是 2 的幂
static volatile uint8_t  rb_buf[RB_SIZE];
static volatile uint16_t rb_head;         // 只有 ISR 写
static volatile uint16_t rb_tail;         // 只有主循环写

void USART1_IRQHandler(void) {            // 示意：F1/F4 读 DR 会清 RXNE
    uint8_t  b = uart_read_byte();
    uint16_t next = (rb_head + 1u) & (RB_SIZE - 1u);
    if (next == rb_tail) return;          // 满了：丢弃（可计数）
    rb_buf[rb_head] = b;
    rb_head = next;                       // 数据写完才推进 head
}

int rb_get(uint8_t *out) {                // 主循环调用
    if (rb_tail == rb_head) return 0;
    *out = rb_buf[rb_tail];
    rb_tail = (rb_tail + 1u) & (RB_SIZE - 1u);
    return 1;
}
```

这是单生产者单消费者（SPSC）的无锁写法，原理与边界见[环形缓冲区与生产者-消费者](#/rtos/ringbuffer)。标志法同理：主循环里**先清标志再处理**，这样处理期间新来的事件不会丢。

## 二、中断延迟由什么构成

从「事件发生」到「ISR 第一条指令」，延迟由三段相加：

1. **硬件入口**：按 ARM 文档，Cortex-M3 约 12 个周期（零等待存储器）。72 MHz 下 12 / 72 MHz ≈ 167 ns，168 MHz 下 ≈ 71 ns。
2. **更高优先级中断占着 CPU**：它多长，你就多等多长。
3. **别处的长临界区**：主循环或别的 ISR 关了中断的那一段，从关到开都挡着你。

所以**最坏延迟 ≈ 最长关中断时间 + 更高优先级 ISR 的最长执行时间 + 入口周期数**。第 1 项可忽略，要控制的是第 2、3 项，这是 ISR 要短、临界区要短的数字依据。

## 三、共享变量的竞态

**`volatile` 必要，但不充分**。必要：没有它，编译器会把 `while (!flag);` 的读取提到循环外，变成死循环。不充分：它只保证每次访问都真读真写，不管一条 C 语句拆成几条指令。

`g_cnt++` 在 Cortex-M 上是三条指令：`LDR` 读、`ADDS` 加、`STR` 写。中断恰好插进去，就会丢计数：

<figure class="fig">
<svg viewBox="0 0 760 190" class="dg" role="img" aria-label="图 2：g_cnt++ 被中断打断导致丢失一次计数">
<text class="ts" x="30" y="60" dominant-baseline="middle">主循环</text>
<text class="ts" x="30" y="124" dominant-baseline="middle">ISR</text>
<rect class="b1" x="100" y="42" width="150" height="36" rx="6"/>
<text class="ts" x="175" y="60" text-anchor="middle" dominant-baseline="middle">LDR：R3 ← 5</text>
<rect class="b1" x="400" y="42" width="150" height="36" rx="6"/>
<text class="ts" x="475" y="60" text-anchor="middle" dominant-baseline="middle">ADDS：R3 = 6</text>
<rect class="b4" x="570" y="42" width="170" height="36" rx="6"/>
<text class="ts" x="655" y="60" text-anchor="middle" dominant-baseline="middle">STR：g_cnt ← 6</text>
<rect class="b3" x="250" y="106" width="150" height="36" rx="6"/>
<text class="ts" x="325" y="124" text-anchor="middle" dominant-baseline="middle">ISR：g_cnt 5→6</text>
<line class="ld" x1="250" y1="78" x2="250" y2="106"/>
<line class="ld" x1="400" y1="106" x2="400" y2="78"/>
<text class="ta" x="380" y="170" text-anchor="middle">期望 7，实际 6：ISR 那次加 1 被主循环的 STR 盖掉了</text>
</svg>
<figcaption>图 2：读-改-写被打断，后写的一方用旧值覆盖了前一方的结果</figcaption>
</figure>

分三种情况：

- **Cortex-M 上对齐的 32 位读写是原子的**（单条 `LDR` / `STR`），所以单独读一个 `uint32_t` 不会撕裂；但 `++`、`+=`、`|=` 这类读-改-写不是。64 位（`uint64_t`、`double`）要两次访问，读写本身就会撕裂。
- **8 位单片机上 16 位变量**：8051 一次只能搬 8 位，读 `unsigned int` 要读两个字节，中间被中断改了就拼出一个「从未存在过」的值（图 3）。
- **同一时刻只有一方写、另一方读的单字节标志**：不需要额外保护，这也是标志法能工作的原因。

<figure class="fig">
<svg viewBox="0 0 760 170" class="dg" role="img" aria-label="图 3：8051 读 16 位计数器时被中断撕裂">
<rect class="b1" x="20" y="24" width="150" height="46" rx="8"/>
<rect class="b3" x="210" y="24" width="150" height="46" rx="8"/>
<rect class="b1" x="400" y="24" width="150" height="46" rx="8"/>
<rect class="b4" x="590" y="24" width="150" height="46" rx="8"/>
<line class="l" x1="170" y1="47" x2="210" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="360" y1="47" x2="400" y2="47" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="47" x2="590" y2="47" marker-end="url(#arr)"/>
<text class="ts" x="95" y="47" text-anchor="middle" dominant-baseline="middle">读高字节 = 0x01</text>
<text class="ts" x="285" y="47" text-anchor="middle" dominant-baseline="middle">ISR：0x01FF→0x0200</text>
<text class="ts" x="475" y="47" text-anchor="middle" dominant-baseline="middle">读低字节 = 0x00</text>
<text class="ts" x="665" y="47" text-anchor="middle" dominant-baseline="middle">拼出 0x0100</text>
<rect class="bg" x="20" y="92" width="720" height="60" rx="9"/>
<text class="ts" x="380" y="110" text-anchor="middle" dominant-baseline="middle">真实值 0x0200 = 512，读到 0x0100 = 256，差 256 个计数</text>
<text class="ta" x="380" y="134" text-anchor="middle" dominant-baseline="middle">只在低字节进位那一次才错，几分钟一次、极难复现</text>
</svg>
<figcaption>图 3：撕裂值既不是旧值也不是新值，而且只在进位瞬间出现</figcaption>
</figure>

## 四、修法与选型

**1. 短暂关中断**（几条指令的临界区）。关键是**保存再恢复**，不要无条件打开：

```c
static volatile uint64_t total_us;

uint64_t read_total(void) {
    uint32_t primask = __get_PRIMASK();   // 记下关之前的状态
    __disable_irq();
    uint64_t v = total_us;                // 两次 32 位访问，必须保护
    __set_PRIMASK(primask);               // 原来关着就继续关着
    return v;
}
```

无条件 `__enable_irq()` 会把外层临界区提前打开，是隐蔽的 bug。

**2. BASEPRI 分级屏蔽**（M3/M4，M0 没有）：只挡优先级数值大于等于阈值的中断，更紧急的 ISR 照常响应，这正是 RTOS 临界区的做法：

```c
uint32_t old = __get_BASEPRI();
__set_BASEPRI(5u << (8u - __NVIC_PRIO_BITS));  // 屏蔽优先级数值 >= 5
/* 访问与优先级 5–15 的 ISR 共享的数据 */
__set_BASEPRI(old);
```

**3. 双读重试**：反复读到两次一致为止，不关中断，适合只读不写的计数器：`do { a = cnt16; b = cnt16; } while (a != b);`。前提是两次读之间计数器至多变一次。

**4. 无锁**：SPSC 环形缓冲（见一）；或 M3/M4 的独占访问，`__LDREXW` / `__STREXW` 是 CMSIS 名，`STREX` 返回 0 才算成功，被打断会失败并重试，M0 没有这对指令：

```c
do { v = __LDREXW(p) + 1u; } while (__STREXW(v, p) != 0u);  // 原子加 1
```

| 方案 | 代价 | 适用 | 局限 |
| --- | --- | --- | --- |
| 关全局中断（PRIMASK） | 几个周期，但挡住所有中断 | 几条指令的临界区 | 越长越伤实时性 |
| BASEPRI | 同上，只挡低优先级 | 与 RTOS 可管理的 ISR 共享 | 仅 M3/M4；高优先级 ISR 不得碰共享数据 |
| 无锁（SPSC / LDREX） | 几乎无开销 | 一写一读的队列、计数 | 只能一个生产者一个消费者 |
| RTOS 互斥量 | 微秒级，可阻塞、有优先级继承 | 任务与任务之间 | ISR 里不能用 |

**选型结论**：任务对 ISR 先想无锁队列；做不到就用 BASEPRI 或最短的 PRIMASK 临界区；互斥量只用来保护任务之间的资源，见 [FreeRTOS 通信深入](#/rtos/rtos-ipc)。

## 五、嵌套、重入与清标志

- **嵌套**：同一中断不会打断自己，抢占优先级相同的也不会互相打断；但高优先级 ISR 能打断低优先级 ISR，**两个 ISR 之间照样有读-改-写竞态**，抢占规则见 [NVIC 与外部中断](#/stm32/nvic)。
- **重入**：`printf`、`malloc`、`strtok`、`rand` 都带内部静态状态，主程序与 ISR 同时调用会互相破坏。Keil C51 默认把局部变量静态覆盖，同一函数既被主程序又被 ISR 调用时要标 `reentrant` 或干脆避免。
- **清标志**：忘了清，ISR 一返回就再次进入，几乎一条主循环指令都跑不到：现象是「进了一次中断，之后 main 再也不动」，调试时 PC 总在 ISR、看门狗最后把它复位。排查看外设状态寄存器与 NVIC 的挂起位。
- **写缓冲**：清标志后立刻返回，有时会让中断多进一次；可读回该寄存器一次，是否需要以芯片手册和勘误为准。

## 例子：8051 读 16 位毫秒计数器的撕裂概率

条件：12 MHz 晶振的经典 8051，机器周期 1 µs；1 kHz 定时器 ISR 每 1 ms 给 `unsigned int ms` 加 1；主循环读取 `t = ms;`，编译成两条字节读，读高字节与读低字节之间的窗口约 2 个机器周期，即 2 µs（以所用编译器的实际汇编为准）。

1. 中断落进窗口的概率：2 µs / 1000 µs = 0.002。
2. 落进去后只有低字节进位（0xFF→0x00）才会读错，概率 1/256。
3. 单次读出错概率：0.002 × 1/256 ≈ 7.8 × 10⁻⁶。
4. 若主循环每秒读 100 次：每秒 7.8 × 10⁻⁴，平均 1 / 7.8×10⁻⁴ ≈ 1280 s，约 21 分钟错一次；读 1 kHz 约 128 秒一次；读 10 kHz 约 13 秒一次。错误幅度是约 ±256 ms 的跳变。

修法：读之前保存 `EA` 再清零，读完恢复，临界区只有几个机器周期：

```c
unsigned int read_ms(void) {
    unsigned int t;
    bit ea = EA;      // 先记下
    EA = 0;
    t = ms;           // 两个字节读完才允许 ISR 进来
    EA = ea;          // 恢复
    return t;
}
```

代价：定时器中断最多晚 2 µs，远小于 1 ms 周期。

## 深化：临界区预算怎么算

以串口 115200、8N1 为例，一个字节 10 位，10 / 115200 ≈ 86.8 µs。若 USART 没有 FIFO，接收 ISR 必须在下一个字节到来前把数据读走，否则溢出。设最长关中断 20 µs、更高优先级 ISR 最长 30 µs，则最坏延迟约 20 + 30 + 0.2 ≈ 50 µs，余量 36 µs；再多一处 40 µs 的临界区就会丢字节。因此**把每个临界区的最长时间写进注释**，并用 DWT 周期计数器实测。

## 常见坑

1. 以为加了 `volatile` 就线程安全，`g_cnt++` 照样丢计数。
2. 用 `__enable_irq()` 无条件开中断，破坏了外层临界区。
3. ISR 里 `printf`、`delay`，导致最坏延迟变成毫秒级。
4. 忘了清中断标志，ISR 反复进入，main 饿死。
5. 用 BASEPRI 保护的数据，又被不受屏蔽的高优先级 ISR 访问。

## 自测题

> [!QUESTION] `volatile uint32_t g_cnt; g_cnt++` 在 ISR 与主循环里都执行，为什么会丢计数？
> `++` 是 LDR、ADDS、STR 三条指令，主循环读到 5 后被中断，ISR 把 5 改成 6，返回后主循环仍用旧值 5 加成 6 写回，丢了一次；volatile 无法阻止指令之间被打断。

> [!QUESTION] 图 3 中 8051 在 12 MHz 下，窗口 2 µs、1 kHz 计数，每秒读 100 次，平均多久撕裂一次？
> 单次概率 2/1000 × 1/256 ≈ 7.8×10⁻⁶，每秒 7.8×10⁻⁴，约 1280 秒，即 21 分钟左右。

> [!QUESTION] 关中断为什么要用 `__get_PRIMASK()` 保存后再恢复，而不是直接 `__enable_irq()`？
> 函数可能被调用时中断已经是关的（处于外层临界区），无条件开中断会提前结束外层临界区，让本该受保护的代码暴露。

> [!QUESTION] 单个对齐的 `uint32_t` 在 Cortex-M 上读一次需要关中断吗？`uint64_t` 呢？
> 不需要，对齐的 32 位 LDR / STR 是单次访问，原子；`uint64_t` 要两次 32 位访问，必须保护或用双读重试。

> [!QUESTION] 进了一次串口中断后主循环再也不运行，最先查什么？
> 先查中断标志是否被清除，再看 NVIC 挂起位与 ISR 是否在反复进入。
