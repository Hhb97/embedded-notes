---
level: 深入
tags: [FreeRTOS, 队列, 信号量, 互斥量, 任务通知, 中断优先级]
summary: FreeRTOS 通信机制怎么选：队列、信号量、互斥量、事件组、任务通知，加 FromISR 与中断优先级规则，并算出 UART 队列深度。
---

# FreeRTOS 通信深入：队列、信号量、互斥量与任务通知

> [!ABSTRACT] 一句话版本
> - 队列是 ISR 到任务的默认通道；信号量、事件组、任务通知只传「发生了」；互斥量只管「谁独占」，且只能在任务里用。
> - ISR 里只能调 `FromISR` 版本，且该中断的 NVIC 优先级数值必须 ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`。
> - 队列深度用「到达速率 × 最坏延迟」算再留裕量；任务栈用 `uxTaskGetStackHighWaterMark` 实测。

基础见 [FreeRTOS：任务、同步与优先级反转](#/rtos/freertos)，本页补语义细节、ISR 规则、选型与排错。ISR 共享数据见 [中断服务程序设计](#/rtos/isr-design)，裸机队列原型见 [环形缓冲区与生产者-消费者](#/rtos/ringbuffer)。

## 一、队列：传值、阻塞与超时

`xQueueCreate(长度, 单项字节数)` 建出内核管理的 FIFO。`xQueueSend` 把数据**按字节拷贝**进队列，`xQueueReceive` 再拷出来，所以发送方的局部变量发完即可复用；代价是大结构体拷贝贵，那时才考虑传指针。

超时单位是 tick，用 `pdMS_TO_TICKS(ms)` 换算。注意它是整数除法：`configTICK_RATE_HZ` 为 100 时 `pdMS_TO_TICKS(5)` 等于 0，等于**不等**。`portMAX_DELAY` 表示无限等（需 `INCLUDE_vTaskSuspend` 为 1）。只要最新值时，用长度为 1 的队列加 `xQueueOverwrite`。

## 二、信号量与互斥量

**二值信号量**创建后是空的，要先 `Give`；它不累计，ISR 连触发 3 次而任务没来得及跑，只记 1 次。**计数信号量** `xSemaphoreCreateCounting(最大值, 初值)` 每次 Give 加 1，能取 3 次。ISR 里用 `xSemaphoreGiveFromISR`。

| 项目 | 二值信号量 | 互斥量 |
| --- | --- | --- |
| 用途 | 事件同步 | 独占共享资源 |
| 谁释放 | 任意任务或 ISR | **必须是持有者** |
| 优先级继承 | 无 | 有 |
| ISR 中 | 可用 FromISR | **不可用** |

互斥量不能在 ISR 用：它有持有者概念，继承只对任务生效，ISR 也不能阻塞等锁。ISR 要动受保护的资源，就用队列或通知交给任务。

优先级继承能压缩反转时间（见「深化」），但不防死锁，持锁者被别的资源阻塞时也没用，官方建议别把正确性建立在它之上。同一任务要重入同一把锁，用 `xSemaphoreCreateRecursiveMutex()` 加 `xSemaphoreTakeRecursive` / `xSemaphoreGiveRecursive`（需 `configUSE_RECURSIVE_MUTEXES` 为 1），Take 几次就 Give 几次。

## 三、事件组、任务通知与流缓冲

**事件组**是一组标志位：`xEventGroupSetBits` 置位，`xEventGroupWaitBits(组, 位, 退出时清除, 等全部位, 超时)` 等待。`configUSE_16_BIT_TICKS` 为 0 时有 24 个可用位（为 1 时 8 位，以 FreeRTOS 文档为准）。擅长「多条件齐了才继续」和「广播给多任务」。ISR 里用 `xEventGroupSetBitsFromISR`，它委托定时器服务任务执行，开销较大。

**任务通知**直接用任务自带的 32 位通知值，不需要建对象。典型用法是 ISR 里 `vTaskNotifyGiveFromISR(h, &woken)`，任务里 `ulTaskNotifyTake(pdTRUE, portMAX_DELAY)`：`pdTRUE` 返回触发次数并清零（像二值信号量），`pdFALSE` 每次只减 1（像计数信号量）；传位或值用 `xTaskNotify` 配 `xTaskNotifyWait`。它比信号量更省 RAM、更快（官方测试有明显加速，以实测为准）；限制是**只有一个接收任务**、只有 32 位、发送方不能等对方取走。

**流缓冲 / 消息缓冲**（V10.0 起）是字节流或带长度头的消息，限**单写者单读者**，`xStreamBufferCreate(大小, 触发字节数)`，有 `xStreamBufferSendFromISR`。适合 UART 的 DMA 加空闲中断。

## 四、中断安全 API 与优先级阈值

FromISR 版本不阻塞、没有超时，多一个 `pxHigherPriorityTaskWoken`：ISR 唤醒了比当前任务优先级更高的任务时它被置 `pdTRUE`，ISR 末尾用 `portYIELD_FROM_ISR(woken)` 请求切换；漏掉的话，那个任务要等下一个调度点，1 kHz tick 下最多晚 1 ms。

Cortex-M 还有一条硬规则：FreeRTOS 的临界区靠写 BASEPRI 屏蔽中断，屏蔽线就是 `configMAX_SYSCALL_INTERRUPT_PRIORITY`。

<figure class="fig">
<svg viewBox="0 0 760 150" class="dg" role="img" aria-label="图 1：Cortex-M 上中断优先级与 FreeRTOS 可调用 API 的分界">
<text class="ts" x="380" y="18" text-anchor="middle">4 位优先级（16 级）示意：NVIC 数值越小，逻辑优先级越高</text>
<text class="ta" x="260" y="42" text-anchor="middle">configMAX_SYSCALL_INTERRUPT_PRIORITY = 5（示例值）</text>
<rect class="b4" x="60" y="56" width="200" height="34" rx="6"/>
<rect class="b2" x="260" y="56" width="440" height="34" rx="6"/>
<text class="t" x="160" y="73" text-anchor="middle" dominant-baseline="middle">0 … 4</text>
<text class="t" x="480" y="73" text-anchor="middle" dominant-baseline="middle">5 … 15</text>
<line class="ld" x1="260" y1="48" x2="260" y2="138"/>
<text class="ts" x="160" y="112" text-anchor="middle">不被 BASEPRI 屏蔽</text>
<text class="ts" x="160" y="130" text-anchor="middle">禁调任何 FreeRTOS API</text>
<text class="ts" x="480" y="112" text-anchor="middle">可调 FromISR API</text>
<text class="ts" x="480" y="130" text-anchor="middle">内核临界区内会被屏蔽</text>
</svg>
<figcaption>图 1：数值 ≥ 阈值的中断才能调 FromISR API；数值更小的延迟最低，但与 FreeRTOS 隔离</figcaption>
</figure>

任务优先级数字大者高，NVIC 数字小者高，两套相反；STM32 要把优先级分组设成全抢占位（HAL 的 `NVIC_PRIORITYGROUP_4`）。阈值的编码与取值以所用移植层和 `FreeRTOSConfig.h` 为准。

## 五、选型表

| 机制 | 传什么 | ISR 发送 | 结论 |
| --- | --- | --- | --- |
| 队列 | N 份数据副本 | `xQueueSendFromISR` | **默认选择** |
| 二值信号量 | 有 / 无，不累计 | `xSemaphoreGiveFromISR` | 一对一唤醒，次数会丢 |
| 计数信号量 | 事件次数 | `xSemaphoreGiveFromISR` | 次数不能丢 |
| 互斥量 | 独占权 | 不可用 | 保护 I2C，带继承 |
| 事件组 | 24 个标志位 | `xEventGroupSetBitsFromISR` | 等多条件，或广播 |
| 任务通知 | 32 位值 / 计数 / 位 | `vTaskNotifyGiveFromISR` | 一对一唤醒首选，**仅一个接收任务** |

## 六、排错：栈、断言与死锁

**栈**：`xTaskCreate` 的栈深度单位是 word（Cortex-M 上 4 字节）。先给宽裕值（256 word = 1 KB），最坏负载下跑，用 `uxTaskGetStackHighWaterMark(NULL)` 读历史最小剩余 word 数（需 `INCLUDE_uxTaskGetStackHighWaterMark` 为 1）。剩 40 word 即用掉 216 word = 864 B，上线取用量加 25%～50%，约 320 word。`configCHECK_FOR_STACK_OVERFLOW` 设 1 或 2 并实现 `vApplicationStackOverflowHook`，但它只在上下文切换时检查，水位线仍是主要手段。

**断言**：开发阶段务必定义 `configASSERT(x)`（失败时关中断并死循环），FromISR 优先级错这类误用靠它暴露。

**死锁**：A 先拿锁 1 再等锁 2，B 反过来，继承帮不上。对策是全工程固定加锁顺序（如 LCD 锁先于 I2C 锁），并且 Take 都带有限超时，超时就记日志。

## 例子：UART 接收 ISR → 队列 → 解析任务

约定 115200 bps、8N1，每字节线上 10 bit（起始位、8 数据位、停止位）。

<figure class="fig">
<svg viewBox="0 0 760 110" class="dg" role="img" aria-label="图 2：128 字节 UART 接收队列的深度预算">
<text class="ts" x="20" y="16" text-anchor="start">RXNE 中断入队 → 队列 128 × 1 B → parser 任务</text>
<rect class="b3" x="20" y="34" width="290" height="30"/>
<rect class="b1" x="310" y="34" width="290" height="30"/>
<rect class="b" x="600" y="34" width="60" height="30"/>
<text class="ts" x="165" y="49" text-anchor="middle" dominant-baseline="middle">5 ms 积压 58 B</text>
<text class="ts" x="455" y="49" text-anchor="middle" dominant-baseline="middle">2 倍裕量再留 58 B</text>
<text class="ts" x="630" y="49" text-anchor="middle" dominant-baseline="middle">凑整 12</text>
<text class="ts" x="20" y="84" text-anchor="middle">0</text>
<text class="ts" x="310" y="84" text-anchor="middle">58</text>
<text class="ts" x="600" y="84" text-anchor="middle">116</text>
<text class="ts" x="660" y="84" text-anchor="middle">128 槽</text>
</svg>
<figcaption>图 2：队列预算：5 ms 内最多到 58 字节，再乘 2 倍裕量，取 128</figcaption>
</figure>

```text
每字节 = 10 bit / 115200 bit/s = 86.8 µs ≈ 87 µs（11 520 B/s）
5 ms 内到达 = 5000 / 86.8 = 57.6 → 58 字节
2 倍裕量 = 116 → 取 128（内存 128 B 加队列控制块，以所用版本为准）
ISR 负载：假设每字节 ISR 加入队共 5 µs（假设值，须实测）→ 5 / 86.8 ≈ 5.8 %
```

「5 ms」是解析任务最坏多久没机会跑（高优先级任务连续运行加关中断的最长一段），靠实测或分析得出。放到 921600 bps：每字节 10.85 µs，5 µs 的 ISR 占 46 %，逐字节中断撑不住，应改 DMA 加空闲中断，整块交给流缓冲。

```c
void USART1_IRQHandler(void) {
    BaseType_t woken = pdFALSE;
    if (uart_rx_ready()) {                    // 伪函数：RXNE 置位
        uint8_t b = uart_read_byte();         // 读 DR 并清标志
        if (xQueueSendFromISR(rx_q, &b, &woken) != pdTRUE) {
            g_rx_drop++;                      // 满了：计数后丢弃
        }
    }
    portYIELD_FROM_ISR(woken);
}
void parser_task(void *arg) {                 // rx_q = xQueueCreate(128, 1);
    uint8_t b;
    for (;;) {
        if (xQueueReceive(rx_q, &b, pdMS_TO_TICKS(100)) == pdTRUE) parser_feed(b);
        else parser_reset();                  // 100 ms 无数据：丢半帧
    }
}   // HAL_NVIC_SetPriority(USART1_IRQn, 6, 0)：数值须 ≥ 阈值（示例 5）
```

上线后记录 `uxQueueMessagesWaiting(rx_q)` 的最大值：远小于 58 说明估算偏保守，逼近 128 先查谁占着 CPU。溢出错误标志（ORE）的清除以芯片手册为准。

## 深化：优先级继承到底省多少时间

低任务持有互斥量，临界区共 3 ms，已执行 1 ms（t = 1 ms）时高任务就绪并等锁，同时中任务也就绪，要连续跑 10 ms。

<figure class="fig">
<svg viewBox="0 0 760 140" class="dg" role="img" aria-label="图 3：有无优先级继承时高优先级任务的等待时间对比">
<text class="ta" x="380" y="22" text-anchor="middle">t = 1 ms：高、中同时就绪（低还需 2 ms）</text>
<line class="ld" x1="140" y1="32" x2="140" y2="138"/>
<text class="ts" x="20" y="67" text-anchor="start">无继承</text>
<rect class="b1" x="100" y="52" width="40" height="30"/>
<rect class="b3" x="140" y="52" width="400" height="30"/>
<rect class="b1" x="540" y="52" width="80" height="30"/>
<rect class="b4" x="620" y="52" width="100" height="30"/>
<text class="ts" x="120" y="67" text-anchor="middle" dominant-baseline="middle">低</text>
<text class="ts" x="340" y="67" text-anchor="middle" dominant-baseline="middle">中：连续占 CPU 10 ms</text>
<text class="ts" x="580" y="67" text-anchor="middle" dominant-baseline="middle">低 放锁</text>
<text class="ts" x="670" y="67" text-anchor="middle" dominant-baseline="middle">高 才能跑</text>
<text class="ts" x="20" y="117" text-anchor="start">有继承</text>
<rect class="b1" x="100" y="102" width="40" height="30"/>
<rect class="b2" x="140" y="102" width="80" height="30"/>
<rect class="b4" x="220" y="102" width="100" height="30"/>
<rect class="b3" x="320" y="102" width="240" height="30"/>
<text class="ts" x="120" y="117" text-anchor="middle" dominant-baseline="middle">低</text>
<text class="ts" x="180" y="117" text-anchor="middle" dominant-baseline="middle">低 升级</text>
<text class="ts" x="270" y="117" text-anchor="middle" dominant-baseline="middle">高 开跑</text>
<text class="ts" x="440" y="117" text-anchor="middle" dominant-baseline="middle">中：之后才轮到</text>
</svg>
<figcaption>图 3：高任务被挡的时间，无继承 12 ms（1 → 13），有继承 2 ms（1 → 3），只剩持锁者的剩余临界区</figcaption>
</figure>

无继承：高等待 = 低剩余 2 ms + 中 10 ms = 12 ms。有继承：低被抬到高的优先级，中抢不走，等待 = 2 ms。差距是整个中任务的时长，与锁无关，这就是「反转」的代价。但这 2 ms 仍是高任务的最坏阻塞时间，要并入实时性预算：临界区越短越好，持锁时不调用可能阻塞的函数。

## 常见坑

1. ISR 里调普通 `xQueueSend`、`xSemaphoreTake`，或对互斥量调 FromISR。
2. ISR 的 NVIC 数值小于阈值却调 FromISR API，偶发死机。
3. 忘了 `portYIELD_FROM_ISR(woken)`，高优先级任务晚一个 tick 才响应。
4. 用二值信号量当锁（无继承），或在 A 任务 Take 互斥量、B 任务 Give。

## 自测题

> [!QUESTION] 为什么 ISR 里不能用互斥量，应改用什么？
> 互斥量有持有者、靠任务优先级继承工作，ISR 不是任务也不能阻塞。ISR 用队列、通知或信号量交给任务，由任务去拿锁。

> [!QUESTION] 阈值为 5 时，优先级 3 和 7 的中断哪个能调 `xQueueSendFromISR`？
> 7 可以（数值 ≥ 5）。3 高于阈值，不被 BASEPRI 屏蔽，调 API 会破坏内核数据结构。

> [!QUESTION] 115200 bps、8N1，解析任务最坏 5 ms 才跑一次，每项 1 字节的队列至少多深？
> 每字节 ≈ 86.8 µs，5000 / 86.8 ≈ 57.6，下限 58；2 倍裕量 116，凑整 128。

> [!QUESTION] ISR 连触发 3 次、任务一次没跑，二值信号量、计数信号量、任务通知各记几次？
> 二值信号量 1 次；计数信号量 3 次；任务通知值累计 3，`ulTaskNotifyTake(pdTRUE, …)` 一次取走并返回 3。
