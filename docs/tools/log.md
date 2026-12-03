---
level: 进阶
tags: [日志, printf, 串口, 环形缓冲, ITM, RTT]
summary: 把 printf 重定向到串口，理解阻塞打印对时序的破坏，用环形缓冲加中断 / DMA 做非阻塞日志，并对比 SWO/ITM、RTT 等无侵入方案。
---

# 日志与串口打印调试

> [!ABSTRACT] 一句话版本
> - `printf` 到串口只需实现 `_write`（GCC）或 `fputc`（Keil），但默认是**阻塞**发送：115200 波特率下每字节约 87 µs，一行 40 字符要 3.5 ms。
> - 在中断里或高实时代码里阻塞打印，会拖延别的中断、漏掉定时节拍，甚至让原来的 bug「加了打印就消失」。
> - 稳妥做法：日志先写进环形缓冲，由 TXE 中断或 DMA 慢慢发；再配上级别开关、时间戳、断言与十六进制转储。

## 一、把 printf 接到串口

C 库的 `printf` 最终调用底层「写一个字符」的钩子，嵌入式要自己把它接到 UART。

GCC（newlib / newlib-nano，CubeIDE 与大多数 CMake 工程）：实现 `_write`：

```c
extern UART_HandleTypeDef huart1;
int _write(int fd, char *ptr, int len) {
    (void)fd;
    HAL_UART_Transmit(&huart1, (uint8_t *)ptr, len, 100);   // 最简版：阻塞发送
    return len;
}
```

Keil（ARMCC / AC6）：勾选 Use MicroLIB，或重写 `fputc`：

```c
int fputc(int ch, FILE *f) {
    (void)f;
    HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, 100);
    return ch;
}
```

几个现场常见的坑：

- **半主机（semihosting）**：链接了 `rdimon.specs` 或 Keil 没有重定向时，`printf` 会触发 `BKPT` 指令与调试器通信；**没接调试器就卡死或 HardFault**。GCC 工程用 `--specs=nosys.specs` 并自己实现 `_write`，不要同时开 semihosting。
- **行缓冲**：newlib 的 `stdout` 默认遇到 `\n` 才刷出，没换行的提示不显示；可在启动时调用 `setvbuf(stdout, NULL, _IONBF, 0)` 关掉缓冲，或打印总以 `\r\n` 结尾。
- **浮点不输出**：`--specs=nano.specs` 的 `printf` 默认不支持 `%f`，输出空白；需链接选项 `-u _printf_float`（CubeIDE 勾选「Use float with printf from newlib-nano」），代价是 Flash 多约 10 KB 量级（以实测为准）。省空间的办法是自己拆成整数：`printf("%d.%02d", v/100, v%100)`（负数要单独处理符号）。
- **栈占用**：`printf` 内部格式化会用几百字节栈，开浮点更多，小栈任务里用它容易溢出（见 [内存、栈与堆优化](#/advanced/memory)）。

## 二、阻塞打印的代价

串口 8N1 每字节 10 位（起始 + 8 数据 + 停止）：

```text
115200 bps：10 / 115200 = 86.8 µs / 字节  → 40 字符一行 ≈ 3.47 ms
921600 bps：10 / 921600 = 10.9 µs / 字节  → 40 字符一行 ≈ 0.43 ms
```

在主循环里偶尔打印还能忍；在**中断服务函数**里调用，就是在中断里等 3.47 ms。这期间同优先级或更低优先级的中断全部被挡住（见 [NVIC 与外部中断](#/stm32/nvic)）。如果恰好是 1 kHz 的控制节拍，就会连丢 2~3 个 tick：

<figure class="fig">
<svg viewBox="0 0 760 316" class="dg" role="img" aria-label="图 1：1 kHz 定时中断里阻塞打印 40 字节，ISR 被拖长到约 3.47 ms，中间 3 个节拍只剩 1 个被响应">
<text class="ts" x="20" y="60" dominant-baseline="middle">中断请求</text>
<text class="ts" x="20" y="130" dominant-baseline="middle">正常 ISR</text>
<text class="ts" x="20" y="200" dominant-baseline="middle">ISR 内 printf</text>
<line class="l" x1="110" y1="40" x2="110" y2="76"/>
<line class="ld" x1="215" y1="40" x2="215" y2="76"/>
<line class="ld" x1="320" y1="40" x2="320" y2="76"/>
<line class="ld" x1="425" y1="40" x2="425" y2="76"/>
<line class="l" x1="530" y1="40" x2="530" y2="76"/>
<line class="l" x1="635" y1="40" x2="635" y2="76"/>
<rect class="b2" x="108" y="118" width="8" height="24" rx="2"/>
<rect class="b2" x="213" y="118" width="8" height="24" rx="2"/>
<rect class="b2" x="318" y="118" width="8" height="24" rx="2"/>
<rect class="b2" x="423" y="118" width="8" height="24" rx="2"/>
<rect class="b2" x="528" y="118" width="8" height="24" rx="2"/>
<rect class="b2" x="633" y="118" width="8" height="24" rx="2"/>
<rect class="b4" x="110" y="186" width="364" height="28" rx="4"/>
<text class="ts" x="292" y="200" text-anchor="middle" dominant-baseline="middle">printf 40 字节 ≈ 3.47 ms（115200 bps）</text>
<rect class="b3" x="474" y="188" width="8" height="24" rx="2"/>
<rect class="b2" x="528" y="188" width="8" height="24" rx="2"/>
<rect class="b2" x="633" y="188" width="8" height="24" rx="2"/>
<text class="ts" x="262" y="104" text-anchor="middle" dominant-baseline="middle">每 1 ms 一次，约 20 µs 就结束</text>
<rect class="bg" x="110" y="232" width="630" height="30" rx="7"/>
<text class="ts" x="425" y="247" text-anchor="middle" dominant-baseline="middle">t = 1、2、3 ms 的请求只剩 1 个挂起位，等 ISR 返回才补跑 1 次：少执行 2 次</text>
<line class="l" x1="110" y1="282" x2="740" y2="282"/>
<line class="l" x1="110" y1="278" x2="110" y2="286"/>
<line class="l" x1="215" y1="278" x2="215" y2="286"/>
<line class="l" x1="320" y1="278" x2="320" y2="286"/>
<line class="l" x1="425" y1="278" x2="425" y2="286"/>
<line class="l" x1="530" y1="278" x2="530" y2="286"/>
<line class="l" x1="635" y1="278" x2="635" y2="286"/>
<text class="ts" x="110" y="300" text-anchor="middle">0</text>
<text class="ts" x="215" y="300" text-anchor="middle">1</text>
<text class="ts" x="320" y="300" text-anchor="middle">2</text>
<text class="ts" x="425" y="300" text-anchor="middle">3</text>
<text class="ts" x="530" y="300" text-anchor="middle">4</text>
<text class="ts" x="635" y="300" text-anchor="middle">5 ms</text>
</svg>
<figcaption>图 1：1 kHz 定时中断里阻塞打印 40 字节，ISR 被拖长到约 3.47 ms，中间 3 个节拍只剩 1 个被响应</figcaption>
</figure>

更隐蔽的是 **HAL 的带超时发送**：`HAL_UART_Transmit(..., timeout)` 的超时依赖 `HAL_GetTick()`，即 SysTick 计数。若在比 SysTick 优先级高的中断里调用，计数不会前进，超时形同虚设，发送卡住时直接死等。所以中断里打印的原则是：**要么不打，要么只往缓冲里写**。

## 三、非阻塞日志：环形缓冲 + 中断 / DMA 发送

思路：打印函数只把字节拷进环形缓冲（几微秒），立刻返回；真正的发送交给 TXE 中断（或 DMA）在后台完成。数据通路如图：

<figure class="fig">
<svg viewBox="0 0 760 236" class="dg" role="img" aria-label="图 2：日志数据通路：应用代码格式化后写入环形缓冲，由 TXE 中断或 DMA 后台发送到串口">
<rect class="b1" x="20" y="40" width="100" height="56" rx="9"/>
<rect class="b5" x="144" y="40" width="100" height="56" rx="9"/>
<rect class="b2" x="268" y="40" width="100" height="56" rx="9"/>
<rect class="b3" x="392" y="40" width="100" height="56" rx="9"/>
<rect class="b" x="516" y="40" width="100" height="56" rx="9"/>
<rect class="b1" x="640" y="40" width="100" height="56" rx="9"/>
<line class="l" x1="120" y1="68" x2="144" y2="68" marker-end="url(#arr)"/>
<line class="l" x1="244" y1="68" x2="268" y2="68" marker-end="url(#arr)"/>
<line class="l" x1="368" y1="68" x2="392" y2="68" marker-end="url(#arr)"/>
<line class="l" x1="492" y1="68" x2="516" y2="68" marker-end="url(#arr)"/>
<line class="l" x1="616" y1="68" x2="640" y2="68" marker-end="url(#arr)"/>
<text class="ts" x="70" y="58" text-anchor="middle" dominant-baseline="middle">应用代码</text>
<text class="ts" x="70" y="78" text-anchor="middle" dominant-baseline="middle">LOGI(...)</text>
<text class="ts" x="194" y="58" text-anchor="middle" dominant-baseline="middle">格式化</text>
<text class="ts" x="194" y="78" text-anchor="middle" dominant-baseline="middle">snprintf</text>
<text class="ts" x="318" y="58" text-anchor="middle" dominant-baseline="middle">环形缓冲</text>
<text class="ts" x="318" y="78" text-anchor="middle" dominant-baseline="middle">head 写入</text>
<text class="ts" x="442" y="58" text-anchor="middle" dominant-baseline="middle">TXE 中断</text>
<text class="ts" x="442" y="78" text-anchor="middle" dominant-baseline="middle">或 DMA 搬运</text>
<text class="ts" x="566" y="58" text-anchor="middle" dominant-baseline="middle">UART TX</text>
<text class="ts" x="566" y="78" text-anchor="middle" dominant-baseline="middle">87 µs / 字节</text>
<text class="ts" x="690" y="58" text-anchor="middle" dominant-baseline="middle">PC 终端</text>
<text class="ts" x="690" y="78" text-anchor="middle" dominant-baseline="middle">时间戳存盘</text>
<rect class="bg" x="20" y="122" width="348" height="34" rx="7"/>
<rect class="bg" x="392" y="122" width="348" height="34" rx="7"/>
<text class="ts" x="194" y="139" text-anchor="middle" dominant-baseline="middle">前台：只格式化 + 拷贝，约几十 µs，不等串口</text>
<text class="ts" x="566" y="139" text-anchor="middle" dominant-baseline="middle">后台：按串口速率慢慢排空，tail 读出</text>
<rect class="b4" x="20" y="180" width="720" height="38" rx="9"/>
<text class="ts" x="380" y="199" text-anchor="middle" dominant-baseline="middle">缓冲满了怎么办：丢弃新日志并累计 drop 计数，绝不回头阻塞业务代码</text>
</svg>
<figcaption>图 2：日志数据通路：应用代码格式化后写入环形缓冲，由 TXE 中断或 DMA 后台发送到串口</figcaption>
</figure>

下面是一个可直接套用的 `_write`（GCC），缓冲大小取 2 的幂，用位与取模；`head` 由生产者（主循环 / 中断）写，`tail` 由发送中断读：

```c
#define LOG_BUF_SIZE 1024u                       // 必须是 2 的幂
static uint8_t           log_buf[LOG_BUF_SIZE];
static volatile uint16_t log_head, log_tail;
static volatile uint32_t log_drop;               // 丢弃的字节数，便于发现缓冲太小

int _write(int fd, char *ptr, int len) {
    (void)fd;
    uint32_t primask = __get_PRIMASK();          // 主循环和中断都可能打印：加短临界区
    __disable_irq();
    for (int i = 0; i < len; i++) {
        uint16_t next = (log_head + 1u) & (LOG_BUF_SIZE - 1u);
        if (next == log_tail) { log_drop += (uint32_t)(len - i); break; }   // 满：丢弃
        log_buf[log_head] = (uint8_t)ptr[i];
        log_head = next;
    }
    __set_PRIMASK(primask);
    __HAL_UART_ENABLE_IT(&huart1, UART_IT_TXE);  // 打开发送中断，让后台开始发
    return len;
}

void USART1_IRQHandler(void) {
    if (__HAL_UART_GET_IT_SOURCE(&huart1, UART_IT_TXE) && __HAL_UART_GET_FLAG(&huart1, UART_FLAG_TXE)) {
        if (log_tail != log_head) {
            huart1.Instance->DR = log_buf[log_tail];          // F1/F4 的数据寄存器是 DR，其它系列以手册为准
            log_tail = (log_tail + 1u) & (LOG_BUF_SIZE - 1u);
        } else {
            __HAL_UART_DISABLE_IT(&huart1, UART_IT_TXE);       // 发空了：关中断，避免一直进 ISR
        }
        return;
    }
    HAL_UART_IRQHandler(&huart1);                              // 其余事件（如接收）交给 HAL
}
```

用 DMA 发送的版本思路类似：`_write` 只入队，**发送完成回调里**再把环形缓冲里连续的一段交给 `HAL_UART_Transmit_DMA`，环绕处分两段发。DMA 版 CPU 占用更低（见 [USART 与 DMA](#/stm32/usart-dma)），但实现要多处理回绕与「正在发送」状态；环形缓冲的更多设计见 [环形缓冲区与生产者-消费者](#/rtos/ringbuffer)。

## 四、日志宏：级别、编译开关、时间戳、断言

日志不能只是 `printf`。统一用宏，带级别和时间，在发布版里整条编译掉：

```c
enum { LOG_LVL_ERROR, LOG_LVL_WARN, LOG_LVL_INFO, LOG_LVL_DEBUG };
#ifndef LOG_LEVEL
#define LOG_LEVEL LOG_LVL_INFO                     // 编译选项 -DLOG_LEVEL=LOG_LVL_DEBUG 覆盖
#endif
#define LOG_OUT(tag, fmt, ...) \
    printf("[%8lu][%s] " fmt "  (%d)\r\n", (unsigned long)HAL_GetTick(), tag, ##__VA_ARGS__, __LINE__)

#define LOGE(fmt, ...) LOG_OUT("E", fmt, ##__VA_ARGS__)
#if LOG_LEVEL >= LOG_LVL_WARN
#define LOGW(fmt, ...) LOG_OUT("W", fmt, ##__VA_ARGS__)
#else
#define LOGW(fmt, ...) ((void)0)
#endif
#if LOG_LEVEL >= LOG_LVL_INFO
#define LOGI(fmt, ...) LOG_OUT("I", fmt, ##__VA_ARGS__)
#else
#define LOGI(fmt, ...) ((void)0)
#endif
#if LOG_LEVEL >= LOG_LVL_DEBUG
#define LOGD(fmt, ...) LOG_OUT("D", fmt, ##__VA_ARGS__)
#else
#define LOGD(fmt, ...) ((void)0)
#endif

#define ASSERT(expr) do { if (!(expr)) { \
    printf("ASSERT %s:%d  %s\r\n", __FILE__, __LINE__, #expr); log_flush(); __BKPT(0); while (1) {} } } while (0)
```

要点：

- `##__VA_ARGS__` 是 GNU 扩展，GCC 与 ARMCC 都支持；`LOG_LEVEL` 设低后，被关掉的日志**连参数表达式都不会求值**，Flash 里也不会留字符串；
- **时间戳**：`HAL_GetTick()` 精度 1 ms；要微秒级用 DWT 周期计数器（M3/M4 常见，具体以手册为准）：`CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk; DWT->CYCCNT = 0; DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;`，72 MHz 时 32 位计数器约 59.6 s 回绕，168 MHz 约 25.6 s；
- `__FILE__` 通常是完整路径，每条日志都会占 Flash；可用编译选项 `-ffile-prefix-map=` 缩短，或只打印标签与 `__LINE__`；
- `ASSERT` 里要先 `log_flush()`（关中断、轮询 TXE 把缓冲发空，自己实现几行即可）再停机，否则缓冲里的断言信息永远发不出去；
- 十六进制转储用于看报文：

```c
void log_hex(const char *tag, const uint8_t *p, size_t n) {
    for (size_t i = 0; i < n; i += 16) {
        printf("%s %04X:", tag, (unsigned)i);
        for (size_t j = i; j < i + 16 && j < n; j++) printf(" %02X", p[j]);
        printf("\r\n");
    }
}
```

## 五、不占串口的替代方案

| 方案 | 需要的引脚 | 速度与代价 | 适用场景 |
| --- | --- | --- | --- |
| 串口 + 环形缓冲 | TX 引脚 + USB 转串口 | 受波特率限制，需要中断 / DMA | 现场长期记录、没有调试器时 |
| SWO / ITM | SWO（F1/F4 常在 PB3，以手册为准） | 速率可达数 MHz 量级，几乎不占 CPU；需调试器和 trace 时钟配置 | 开发期、高频打印、与断点配合 |
| SEGGER RTT | 无，走 SWD | 通过 RAM 控制块交换，非常快，可设为非阻塞丢弃；需 J-Link 或兼容工具 | 开发期，ISR 里也能放心打 |
| GPIO 打点 + 逻辑分析仪 | 1~2 个 IO | 单条指令级开销，只能看边沿，不能看内容 | 测 ISR 耗时、竞态时序 |

SWO 的最简实现是把 `_write` 接到 `ITM_SendChar`：

```c
int _write(int fd, char *ptr, int len) {
    for (int i = 0; i < len; i++) ITM_SendChar((uint32_t)ptr[i]);   // 调试器不在时会被硬件忽略
    return len;
}
```

使用前要在调试器软件里设置正确的核心时钟与 SWO 速率，并使能 ITM 通道 0（Keil 的 Trace 配置，CubeIDE / OpenOCD 的 SWV 设置）；SEGGER RTT 则是 `SEGGER_RTT_WriteString(0, "hello\r\n")`、`SEGGER_RTT_printf(0, ...)`，用 J-Link RTT Viewer 查看。**这两个方案在不接调试器的量产设备上拿不到日志**，所以现场依然要靠串口。

## 六、PC 端怎么收日志

- 串口助手：PuTTY（Session → Logging 记到文件）、Tera Term（Log 对话框可勾选 Timestamp）、Windows 上的 minicom 替代品等；
- 自己写脚本最灵活，能给每行加 PC 时间并存盘，事后好对照 [调试：仿真器、逻辑分析仪与示波器](#/tools/debug) 里仪器的时间轴：

```python
import serial, time
ser = serial.Serial('COM5', 115200, timeout=0.1)       # 端口号按实际填写
with open('log.txt', 'a', encoding='utf-8') as f:
    while True:
        line = ser.readline()
        if line:
            ts = time.strftime('%H:%M:%S') + '.%03d' % (int(time.time() * 1000) % 1000)
            text = ts + ' ' + line.decode(errors='replace').rstrip()
            print(text); f.write(text + '\n'); f.flush()
```

注意设备时间戳（`HAL_GetTick`）与 PC 时间戳是两个时钟，分析间隔时用设备端的；PC 端时间受 USB 转串口缓冲影响，精度只在几毫秒量级。

## 例子：日志缓冲取多大，阻塞会吃掉多少 CPU

假设 115200 波特率、每行平均 40 字节、稳态每秒打印 50 行，开机时有一次 20 行的突发。

```text
串口有效带宽  = 115200 / 10 = 11520 B/s
稳态负载      = 50 × 40 = 2000 B/s     → 2000 / 11520 ≈ 17.4 %（链路利用率）
突发数据量    = 20 × 40 = 800 B        → 发空需要 800 × 86.8 µs ≈ 69.4 ms
缓冲大小      ≥ 800 B（发送期间几乎没有新增）→ 取 2 的幂 1024 B
```

阻塞版：每行 3.47 ms × 50 行 = 173.6 ms / 秒，即 **CPU 有约 17.4 % 的时间卡在等串口**。非阻塞版（示意估算，实测为准）：每行格式化 + 拷贝约 30 µs，发送中断每字节约 1 µs，合计 50 × 30 µs + 2000 × 1 µs ≈ 3.5 ms / 秒，约 **0.35 %**。若缓冲只开 512 B，突发 800 B 时会丢约 288 字节左右，`log_drop` 会非零，这就是要保留丢弃计数的原因。

## 深化：为什么中断里不要直接 printf，哪怕有缓冲

即使缓冲非阻塞，直接在 ISR 调用 `printf` 仍有问题：newlib 的 `printf` 首次使用会用 `malloc` 分配缓冲，`malloc` 不可重入，ISR 与主循环同时进入就可能破坏堆；格式化本身需要几百字节栈，而中断用的是 MSP，会吃掉主栈余量；`%f` 之类还很慢。正确做法是在 ISR 里只写**定长二进制记录**（事件号、参数、时间戳）进缓冲，由主循环空闲时再格式化成文本，这样 ISR 里只多几条指令，也不用关心 `printf` 可重入。有 RTOS 时，把日志做成独立任务，其它任务发队列消息给它。

## 常见坑

1. 没接调试器时 `printf` 卡死：开了 semihosting，需改用 `nosys.specs` 并实现 `_write`。
2. 打印浮点只显示空白：没开 `-u _printf_float`，或改成整数拆分。
3. 日志没有换行，串口助手不显示：stdout 行缓冲，加 `\r\n` 或关缓冲。
4. 在高优先级中断里 `HAL_UART_Transmit`：超时依赖 SysTick，可能死等。
5. 环形缓冲大小不是 2 的幂却用位与取模，指针回绕后数据错位。
6. `ASSERT` 里没有 `log_flush`，最关键的断言信息留在缓冲里发不出去。
7. 发布版没把 `LOG_LEVEL` 调低，日志字符串占满 Flash，打印拖慢实时任务。

## 自测题

> [!QUESTION] 115200 8N1 下发送一个字节要多久？一行 60 字符要多久？
> 每字节 10 位，10 / 115200 ≈ 86.8 µs；60 字符约 60 × 86.8 µs ≈ 5.2 ms。

> [!QUESTION] 为什么没接调试器时 printf 会卡死或 HardFault？
> 链接了半主机库，printf 通过 `BKPT` 指令请求调试器代为输出；无调试器时该指令导致死等或 HardFault。解决：重定向 `_write` / `fputc`，使用 `nosys.specs`。

> [!QUESTION] 环形缓冲日志的核心做法是什么？满了怎么办？
> 打印只把字节写进缓冲，由 TXE 中断或 DMA 在后台发；缓冲满时丢弃新日志并累计 drop 计数，不能反过来阻塞调用者。

> [!QUESTION] 为什么 nano 版 printf 打印不出 `%f`？怎么办？
> `nano.specs` 为省 Flash 不带浮点格式化，需链接 `-u _printf_float`（多占约 10 KB 量级），或把浮点乘以 100 拆成整数打印。

> [!QUESTION] SWO/ITM 和 RTT 相比串口的优缺点？
> 优点是不占串口、速度快、几乎不阻塞；缺点是需要调试器连接，量产设备脱离调试器时拿不到日志，所以现场仍需串口日志。
