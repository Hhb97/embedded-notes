---
level: 进阶
tags: [环形缓冲区, 生产者消费者, 无锁, DMA, 串口接收, FreeRTOS]
summary: 环形缓冲区的下标设计、空满判别三种做法、单生产者单消费者的无锁正确性、ISR 到主循环的数据通路、DMA 循环接收，以及按突发长度算缓冲区大小。
---

# 环形缓冲区与生产者-消费者

> [!ABSTRACT] 一句话版本
> - 环形缓冲区把「中断里快速收、主循环里慢慢处理」解耦：中断只写 head，主循环只写 tail，各改各的就不用关中断。
> - 空和满都会出现 head 与 tail 相遇，必须用「留一格 / 计数 / 自由增长下标」三选一消除歧义；2 的幂大小 + 自由增长下标最简洁。
> - 缓冲区大小不是拍脑袋：字节速率 × 消费者最长停顿时间，再留余量，向上取 2 的幂。

## 一、基本结构与回绕

固定长度数组 + 两个下标：生产者写入位置 `head`，消费者读取位置 `tail`。到数组末尾后回到 0，像一条首尾相接的环。串口收到一个字节就是一次「生产」，主循环解析一个字节就是一次「消费」，两边速度不同，缓冲区吸收差值。

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 1：8 格环形缓冲区的未回绕与已回绕状态，head 与 tail 的位置">
<text class="t" x="38" y="64" text-anchor="middle" dominant-baseline="middle">未回绕</text>
<rect class="b" x="70" y="44" width="70" height="40" rx="3"/>
<rect class="b" x="140" y="44" width="70" height="40" rx="3"/>
<rect class="b2" x="210" y="44" width="70" height="40" rx="3"/>
<rect class="b2" x="280" y="44" width="70" height="40" rx="3"/>
<rect class="b2" x="350" y="44" width="70" height="40" rx="3"/>
<rect class="b2" x="420" y="44" width="70" height="40" rx="3"/>
<rect class="b" x="490" y="44" width="70" height="40" rx="3"/>
<rect class="b" x="560" y="44" width="70" height="40" rx="3"/>
<text class="ts" x="105" y="64" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="175" y="64" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="245" y="64" text-anchor="middle" dominant-baseline="middle">2</text>
<text class="ts" x="315" y="64" text-anchor="middle" dominant-baseline="middle">3</text>
<text class="ts" x="385" y="64" text-anchor="middle" dominant-baseline="middle">4</text>
<text class="ts" x="455" y="64" text-anchor="middle" dominant-baseline="middle">5</text>
<text class="ts" x="525" y="64" text-anchor="middle" dominant-baseline="middle">6</text>
<text class="ts" x="595" y="64" text-anchor="middle" dominant-baseline="middle">7</text>
<line class="la" x1="245" y1="118" x2="245" y2="88" marker-end="url(#arr-a)"/>
<text class="ta" x="245" y="130" text-anchor="middle" dominant-baseline="middle">tail=2 读</text>
<line class="la" x1="525" y1="118" x2="525" y2="88" marker-end="url(#arr-a)"/>
<text class="ta" x="525" y="130" text-anchor="middle" dominant-baseline="middle">head=6 写</text>
<line class="ld" x1="595" y1="162" x2="105" y2="162" marker-end="url(#arr)"/>
<text class="ts" x="350" y="152" text-anchor="middle" dominant-baseline="middle">到 7 之后回到 0：下标 &amp; 掩码</text>
<text class="t" x="38" y="202" text-anchor="middle" dominant-baseline="middle">已回绕</text>
<rect class="b2" x="70" y="182" width="70" height="40" rx="3"/>
<rect class="b2" x="140" y="182" width="70" height="40" rx="3"/>
<rect class="b" x="210" y="182" width="70" height="40" rx="3"/>
<rect class="b" x="280" y="182" width="70" height="40" rx="3"/>
<rect class="b" x="350" y="182" width="70" height="40" rx="3"/>
<rect class="b" x="420" y="182" width="70" height="40" rx="3"/>
<rect class="b2" x="490" y="182" width="70" height="40" rx="3"/>
<rect class="b2" x="560" y="182" width="70" height="40" rx="3"/>
<text class="ts" x="105" y="202" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="175" y="202" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="245" y="202" text-anchor="middle" dominant-baseline="middle">2</text>
<text class="ts" x="315" y="202" text-anchor="middle" dominant-baseline="middle">3</text>
<text class="ts" x="385" y="202" text-anchor="middle" dominant-baseline="middle">4</text>
<text class="ts" x="455" y="202" text-anchor="middle" dominant-baseline="middle">5</text>
<text class="ts" x="525" y="202" text-anchor="middle" dominant-baseline="middle">6</text>
<text class="ts" x="595" y="202" text-anchor="middle" dominant-baseline="middle">7</text>
<line class="la" x1="245" y1="256" x2="245" y2="226" marker-end="url(#arr-a)"/>
<text class="ta" x="245" y="268" text-anchor="middle" dominant-baseline="middle">head=2 写</text>
<line class="la" x1="525" y1="256" x2="525" y2="226" marker-end="url(#arr-a)"/>
<text class="ta" x="525" y="268" text-anchor="middle" dominant-baseline="middle">tail=6 读</text>
<rect class="bg" x="20" y="288" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="301" text-anchor="middle" dominant-baseline="middle">绿色 = 有效数据；两种状态下有效字节数都是 (head − tail) 对 8 取模，head==tail 时空还是满要另行判断</text>
</svg>
<figcaption>图 1：环形缓冲区的未回绕与已回绕状态，数据区总是从 tail 到 head，回绕后分成两段</figcaption>
</figure>

## 二、满与空：三种经典做法

`head == tail` 既可能是「空」（读追上了写），也可能是「写绕一圈追上了读」即「满」。三种消除歧义的做法：

| 做法 | 思路 | 优点 | 缺点 |
| --- | --- | --- | --- |
| 留一格 | `(head+1)%N == tail` 判满，永远空 1 格 | 简单，无额外变量 | 浪费 1 个单元，取模较慢 |
| 计数变量 | 单独 `count`，写 ++，读 -- | 直观 | `count` 被两边改，**读-改-写竞争**，必须关中断 |
| 自由增长下标 | head、tail 一直加，不取模；用时 `& (N-1)`；个数 = `head - tail` | 无浪费，无竞争，满空判断一行 | N 必须是 2 的幂 |

为什么计数变量不安全：`count++`（ISR）和 `count--`（主循环）都编译成「读、改、写」三条指令；主循环读到 5 后被中断打断，ISR 把它改成 6，回来主循环仍写回 4，**丢掉了一次加一**，之后空满判断永远错一位。要么加关中断保护，要么选第三种——它让每个变量只有一个写者。

自由增长下标靠无符号回绕自动正确：`head - tail` 在 `uint32_t` 上即使 head 回绕了 2³²，差值依旧正确，**前提是 N 整除 2³²，也就是 2 的幂**。N 不是 2 的幂时，回绕点处映射到数组的位置会跳变，数据乱掉。

### 完整的小实现（SPSC，字节环）

```c
#define RB_SIZE 256u                       /* 必须是 2 的幂 */
typedef struct {
    uint8_t buf[RB_SIZE];
    volatile uint32_t head;                /* 只有生产者写 */
    volatile uint32_t tail;                /* 只有消费者写 */
    volatile uint32_t drops;               /* 只有生产者写，满时丢弃计数 */
} rb_t;

static inline uint32_t rb_count(const rb_t *r) { return r->head - r->tail; }

static inline int rb_put(rb_t *r, uint8_t b) {        /* 生产者（ISR） */
    if (r->head - r->tail >= RB_SIZE) { r->drops++; return 0; }  /* 满：丢最新 */
    r->buf[r->head & (RB_SIZE - 1u)] = b;
    __DMB();                               /* 先写数据，后发布 head */
    r->head++;
    return 1;
}
static inline int rb_get(rb_t *r, uint8_t *b) {       /* 消费者（主循环） */
    if (r->head == r->tail) return 0;      /* 空 */
    *b = r->buf[r->tail & (RB_SIZE - 1u)];
    __DMB();                               /* 先读完数据，后释放空位 */
    r->tail++;
    return 1;
}
```

## 三、无锁为什么成立，`volatile` 与内存序

SPSC（单生产者、单消费者）下的约定：**head 只被生产者写，tail 只被消费者写，对方只读**。这样两端没有同一变量的写竞争，不用关中断。正确性依赖两条顺序：

1. 生产者必须**先写数据，再推进 head**；否则消费者看到新 head 却读到旧数据；
2. 消费者必须**先读完数据，再推进 tail**；否则生产者覆盖了还没读完的格子。

`volatile` 只保证编译器每次真去内存读写这个变量、不把它缓存在寄存器，**不保证它与别的普通变量访问的先后**——`buf[]` 不是 volatile，编译器完全可能把 `head++` 提前到写 `buf` 之前。所以上面用 `__DMB()`（CMSIS 内建，在 GCC 下带 `memory` 编译器屏障）把顺序钉住；C11 的写法则是 `atomic_store_explicit(&head, v, memory_order_release)` 配对 `memory_order_acquire`。

**单核 Cortex-M（F1/F4 等）**：ISR 与主循环只是时间上交错，没有真正并行，也基本不会乱序提交，编译器屏障 + 32 位对齐变量的原子读写就够用。**多核或带缓存的系统**（双核 STM32H7、ESP32、Cortex-A）：另一个核可能看到乱序的写入，必须用硬件屏障（`DMB`）和缓存一致性处理（共享区设为不可缓存或手动 clean/invalidate），**`volatile` 完全不够**。另外 64 位下标在 32 位核上读写不是原子的，别用。

## 四、ISR 生产、主循环消费

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：UART 接收中断写入、主循环阻塞期间缓冲区占用上升、之后追赶消费的时间线">
<text class="t" x="110" y="68" text-anchor="end" dominant-baseline="middle">ISR 写入</text>
<text class="t" x="110" y="128" text-anchor="end" dominant-baseline="middle">主循环读取</text>
<text class="t" x="110" y="215" text-anchor="end" dominant-baseline="middle">缓冲区占用</text>
<line class="l" x1="120" y1="80" x2="740" y2="80"/>
<rect class="b3" x="147" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="207" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="267" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="327" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="387" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="447" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="507" y="52" width="6" height="28" rx="1"/>
<rect class="b3" x="567" y="52" width="6" height="28" rx="1"/>
<rect class="b2" x="120" y="108" width="60" height="40" rx="5"/>
<rect class="b4" x="180" y="108" width="290" height="40" rx="5"/>
<rect class="b2" x="470" y="108" width="150" height="40" rx="5"/>
<text class="ts" x="150" y="128" text-anchor="middle" dominant-baseline="middle">处理</text>
<text class="t" x="325" y="128" text-anchor="middle" dominant-baseline="middle">OLED 整屏刷新 23 ms，主循环被占用</text>
<text class="ts" x="545" y="128" text-anchor="middle" dominant-baseline="middle">追赶消费</text>
<line class="ld" x1="120" y1="178" x2="740" y2="178"/>
<text class="ts" x="700" y="166" text-anchor="middle" dominant-baseline="middle">容量上限 N</text>
<line class="la" x1="120" y1="250" x2="210" y2="250"/>
<line class="la" x1="210" y1="250" x2="210" y2="238"/>
<line class="la" x1="210" y1="238" x2="270" y2="238"/>
<line class="la" x1="270" y1="238" x2="270" y2="226"/>
<line class="la" x1="270" y1="226" x2="330" y2="226"/>
<line class="la" x1="330" y1="226" x2="330" y2="214"/>
<line class="la" x1="330" y1="214" x2="390" y2="214"/>
<line class="la" x1="390" y1="214" x2="390" y2="202"/>
<line class="la" x1="390" y1="202" x2="450" y2="202"/>
<line class="la" x1="450" y1="202" x2="450" y2="190"/>
<line class="la" x1="450" y1="190" x2="470" y2="190"/>
<line class="la" x1="470" y1="190" x2="620" y2="250"/>
<line class="la" x1="620" y1="250" x2="740" y2="250"/>
<text class="ts" x="545" y="222" text-anchor="middle" dominant-baseline="middle">高水位</text>
<rect class="bg" x="20" y="288" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="301" text-anchor="middle" dominant-baseline="middle">主循环停顿期间只有生产者在写：堆积量 = 字节速率 × 停顿时间，必须小于容量</text>
</svg>
<figcaption>图 2：ISR 持续写入，主循环被慢操作占住时占用线性上升，停顿结束后追赶消费；容量要装得下最高水位</figcaption>
</figure>

典型用法：中断里只收字节，主循环里解析帧（和 [裸机架构与状态机](#/rtos/baremetal) 的「中断置标志、主循环处理」是同一思路）：

```c
static rb_t uart_rx;
void USART1_IRQHandler(void) {                        /* 生产者 */
    if (USART1->SR & USART_SR_RXNE) rb_put(&uart_rx, (uint8_t)USART1->DR);
    /* 其余错误标志（ORE 等）的清除按所用型号手册处理 */
}
void main_loop_step(void) {                           /* 消费者 */
    uint8_t b;
    while (rb_get(&uart_rx, &b)) frame_parser_feed(b);
}
```

**溢出策略**：满时怎么办是产品决策。**丢最新**（上面的做法）：生产者不碰 tail，保持 SPSC 无锁，日志类数据首选；**丢最旧**：需要推进 tail，生产者也写了 tail，破坏了「各写各的」约定，必须关中断保护或改成覆盖式环；无论哪种，**都要计数 `drops`**，调试时一看计数非零就知道缓冲区小了或消费太慢，而不是在协议层追半天丢包。

## 五、DMA 循环接收 + 空闲中断

115200 波特下每字节一次中断，在高波特率或多路串口时开销明显。更好的办法：DMA 循环模式自动把字节搬进缓冲区（相当于硬件生产者，head 就是 DMA 的写位置），再用 UART 空闲线（IDLE）事件告诉你「这一帧收完了」。HAL 里对应 `HAL_UARTEx_ReceiveToIdle_DMA()`（需要较新的 HAL 版本，以所用版本为准）：

```c
#define DMA_BUF 256u
static uint8_t  dma_buf[DMA_BUF];
static uint16_t last_pos;                              /* 上次处理到的位置 */

void rx_start(void) {
    HAL_UARTEx_ReceiveToIdle_DMA(&huart1, dma_buf, DMA_BUF);  /* DMA 通道须配置为 Circular */
    __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);    /* 可选：关半传输中断 */
}
/* 空闲、半满、全满时都会进来；Size = 缓冲区里已累计写到的位置 */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size) {
    if (huart != &huart1) return;
    uint16_t pos = Size;
    if (pos != last_pos) {
        if (pos > last_pos) consume(&dma_buf[last_pos], pos - last_pos);
        else {                                         /* 回绕：分两段 */
            consume(&dma_buf[last_pos], DMA_BUF - last_pos);
            if (pos) consume(&dma_buf[0], pos);
        }
        last_pos = pos;
    }
}
```

这里 DMA 是生产者、回调是消费者，`last_pos` 就是 tail。关键点：**回调里只拷贝或登记，不做耗时解析**，否则 DMA 继续写，追上 `last_pos` 就覆盖了未处理数据。

## 六、手写环 vs FreeRTOS 队列 / 流缓冲

| 对比 | 手写环形缓冲 | Queue | Stream Buffer |
| --- | --- | --- | --- |
| 元素 | 字节 / 任意结构 | 固定大小元素，拷贝入队 | 字节流 |
| 阻塞与唤醒 | 无，需自己轮询 | 有，`xQueueReceive` 超时阻塞 | 有，达到触发水位唤醒 |
| 生产者数量 | SPSC | 多生产者多消费者均可 | **只能单写单读** |
| ISR 接口 | 自己写 | `xQueueSendFromISR` | `xStreamBufferSendFromISR` |
| 开销 | 最小 | 每元素有拷贝与临界区 | 较小 |

上了 RTOS 且需要「收到数据就唤醒任务」时，字节流用 `xStreamBufferSendFromISR(sb, data, len, &woken)` 加 `portYIELD_FROM_ISR(woken)`，任务端用 `xStreamBufferReceive()`（见 [FreeRTOS：任务、同步与优先级反转](#/rtos/freertos)）；带结构的消息（如已解析的帧）用 Queue。裸机或要极致低开销，手写环最合适。

## 例子：按突发长度算缓冲区

场景：UART 115200、8N1，每字节 10 位（起始 + 8 数据 + 停止）：

- 字节速率 = 115200 / 10 = **11 520 B/s**，即每字节 86.8 µs；
- 一帧 64 字节的接收时间 = 64 × 86.8 µs ≈ 5.6 ms；
- 主循环最长停顿：OLED 整屏刷新 23 ms（见 [显示器件：LCD1602、OLED 与 TFT](#/periph/display)），则停顿期间堆积 `11 520 × 0.023 ≈ 265 B`；
- 再加上停顿开始时已有半帧未处理，保守取 265 + 64 ≈ 330 B；留 50% 余量 ≈ 500 B；
- 向上取 2 的幂：**512 字节**。若取 256，23 ms 停顿就会丢约 9 字节。

验证：把 `drops` 通过串口打印，用上位机连续发送 1 分钟的满速数据，`drops` 应为 0；再故意加一个 `HAL_Delay(50)` 复现，`drops` 应明显增长，说明监控有效。

## 深化：覆盖式环与「读到一半被改写」

有些场景（最近 N 条采样、崩溃日志）希望缓冲永远保留**最新**的数据，满时覆盖最旧。此时生产者要推进 tail，head 与 tail 都被生产者写，而消费者又在读 tail 指向的格子——消费者拷贝一个元素的中途，生产者可能正好把它覆盖，读到「半新半旧」的数据。常见解法：每条记录带序号 / 校验和，读完后再比对，不一致就丢弃重读；或让消费者在读取时短暂关中断。覆盖式环要把「读到撕裂数据」当作正常情况来设计，而不是当作偶发 bug。

## 延伸阅读

- [中断服务程序设计：共享数据、临界区与竞态](#/rtos/isr-design)：volatile 不够用的原因、临界区与无锁方案

## 常见坑

1. 缓冲区大小不是 2 的幂却用自由增长下标加掩码，回绕后数据错位。
2. 用一个 `count` 变量，ISR 与主循环都改它，偶发丢计数。
3. 只给下标加 `volatile`，不管数据与下标的写入顺序，开了高优化后偶发读到旧数据。
4. 在消费者里写 head 或在 ISR 里读写 tail 之外的逻辑（例如 ISR 里「顺手」清缓冲），破坏单写者约定。
5. DMA 回调里做耗时解析，DMA 追上未处理数据。
6. 不统计溢出，丢包现象被误判成协议错误。

## 自测题

> [!QUESTION] 为什么自由增长下标要求缓冲区大小是 2 的幂？
> `head - tail` 的正确性靠无符号数在 2³² 处回绕；只有 N 整除 2³²（即 2 的幂），回绕后 `head & (N-1)` 与回绕前的映射才连续，否则回绕点处数据位置会跳变。

> [!QUESTION] 波特率 115200、8N1，主循环最长停顿 30 ms，至少需要多大缓冲区（不含余量，再取 2 的幂）？
> 字节速率 11 520 B/s，30 ms 内堆积 11 520 × 0.03 = 345.6 B，至少 346 字节，取 2 的幂为 512 字节。

> [!QUESTION] `volatile` 为什么不能代替内存屏障？什么时候一定要硬件屏障？
> `volatile` 只禁止编译器缓存该变量，不约束它与其他普通变量访问的顺序，也不管 CPU 乱序与缓存。多核或带缓存的系统（双核 H7、ESP32、Cortex-A）上必须配合 `DMB` 和缓存一致性处理。

> [!QUESTION] 「丢最旧」策略为什么破坏了 SPSC 无锁？
> 丢最旧要推进 tail，生产者也要写 tail，tail 有两个写者，和消费者形成读-改-写竞争，必须关中断或改用带序号校验的覆盖式设计。

> [!QUESTION] `HAL_UARTEx_RxEventCallback` 里 Size 的含义，以及循环 DMA 下怎样得到本次新增数据？
> Size 是缓冲区内已累计写到的位置（不是本次字节数）。本次新增数据是从上次位置 `last_pos` 到 Size；若 Size 小于 `last_pos` 说明回绕，分「last_pos 到末尾」和「0 到 Size」两段处理。
