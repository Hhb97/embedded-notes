---
level: 进阶
tags: [面试, C 语言, 外设, RTOS, 调试, 答题方法]
summary: 按主题整理 30 道嵌入式高频面试题，每题给出要点、一个具体数字或例子和可能的追问，并讲怎样组织答案、怎样诚实地讲项目。
---

# 嵌入式面试高频题与答题思路

> [!ABSTRACT] 一句话版本
> - 面试官想听的不是背诵，而是「你理解到哪一层」：先结论，再原理，再例子，最后说取舍。
> - 每道题备一个**具体数字**或**亲手踩过的例子**，比十句概念更有说服力。
> - 项目要诚实：分清「我做的」和「团队做的」，讲清取舍与失败，讲不到底层的地方直接说明查证方法。

## 一、怎样组织答案、怎样讲项目

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：答题结构流程：结论、原理、例子、取舍，以 volatile 为例">
<rect class="b1" x="20" y="40" width="150" height="120" rx="10"/>
<rect class="b2" x="210" y="40" width="150" height="120" rx="10"/>
<rect class="b3" x="400" y="40" width="150" height="120" rx="10"/>
<rect class="b5" x="590" y="40" width="150" height="120" rx="10"/>
<line class="la" x1="170" y1="100" x2="210" y2="100" marker-end="url(#arr-a)"/>
<line class="la" x1="360" y1="100" x2="400" y2="100" marker-end="url(#arr-a)"/>
<line class="la" x1="550" y1="100" x2="590" y2="100" marker-end="url(#arr-a)"/>
<text class="tb" x="95" y="62" text-anchor="middle" dominant-baseline="middle">① 结论</text>
<text class="ts" x="95" y="92" text-anchor="middle" dominant-baseline="middle">一句话先答</text>
<text class="ts" x="95" y="112" text-anchor="middle" dominant-baseline="middle">禁止编译器</text>
<text class="ts" x="95" y="132" text-anchor="middle" dominant-baseline="middle">缓存这个变量</text>
<text class="tb" x="285" y="62" text-anchor="middle" dominant-baseline="middle">② 原理</text>
<text class="ts" x="285" y="92" text-anchor="middle" dominant-baseline="middle">为什么会这样</text>
<text class="ts" x="285" y="112" text-anchor="middle" dominant-baseline="middle">优化把读写</text>
<text class="ts" x="285" y="132" text-anchor="middle" dominant-baseline="middle">合并或删除</text>
<text class="tb" x="475" y="62" text-anchor="middle" dominant-baseline="middle">③ 例子</text>
<text class="ts" x="475" y="92" text-anchor="middle" dominant-baseline="middle">带数字或现象</text>
<text class="ts" x="475" y="112" text-anchor="middle" dominant-baseline="middle">-O2 下 while(!f)</text>
<text class="ts" x="475" y="132" text-anchor="middle" dominant-baseline="middle">变成死循环</text>
<text class="tb" x="665" y="62" text-anchor="middle" dominant-baseline="middle">④ 取舍</text>
<text class="ts" x="665" y="92" text-anchor="middle" dominant-baseline="middle">边界与代价</text>
<text class="ts" x="665" y="112" text-anchor="middle" dominant-baseline="middle">不保证原子</text>
<text class="ts" x="665" y="132" text-anchor="middle" dominant-baseline="middle">不是同步手段</text>
<rect class="bg" x="20" y="176" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="189" text-anchor="middle" dominant-baseline="middle">每步 20～40 秒；卡住就说「这点我不确定，我会这样查」</text>
</svg>
<figcaption>图 1：答题结构。结论先行让面试官立刻判断方向，例子与取舍体现你的实战深度</figcaption>
</figure>

**讲项目的诚实原则**：

- 用「我负责……，团队其他人负责……」划清边界；被追问就要能讲到寄存器、时序或数据一级。
- 讲**一个问题的完整链条**：现象 → 假设 → 验证 → 根因 → 修复 → 防再发。比罗列十个功能强。
- 主动讲取舍与遗憾（「当时没做 OTA 回滚，后来出过一次现场问题」），可信度高于完美叙事。
- 不会就说不会，并给出查证路径（看哪份手册、测什么），不要编造。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：面试主题地图，六个主题分别链接到本站对应章节">
<rect class="b1" x="20" y="14" width="220" height="32" rx="8"/>
<text class="tb" x="130" y="30" text-anchor="middle" dominant-baseline="middle">C 语言与内存</text>
<a href="#/start/c-embedded"><rect class="b" x="20" y="52" width="220" height="30" rx="7"/><text class="ts" x="130" y="67" text-anchor="middle" dominant-baseline="middle">C 语言（嵌入式写法）</text></a>
<a href="#/advanced/memory"><rect class="b" x="20" y="88" width="220" height="30" rx="7"/><text class="ts" x="130" y="103" text-anchor="middle" dominant-baseline="middle">内存、栈与堆优化</text></a>
<rect class="b2" x="270" y="14" width="220" height="32" rx="8"/>
<text class="tb" x="380" y="30" text-anchor="middle" dominant-baseline="middle">中断与 DMA</text>
<a href="#/stm32/nvic"><rect class="b" x="270" y="52" width="220" height="30" rx="7"/><text class="ts" x="380" y="67" text-anchor="middle" dominant-baseline="middle">NVIC 中断与优先级</text></a>
<a href="#/stm32/usart-dma"><rect class="b" x="270" y="88" width="220" height="30" rx="7"/><text class="ts" x="380" y="103" text-anchor="middle" dominant-baseline="middle">串口与 DMA</text></a>
<rect class="b3" x="520" y="14" width="220" height="32" rx="8"/>
<text class="tb" x="630" y="30" text-anchor="middle" dominant-baseline="middle">总线与模拟</text>
<a href="#/periph/i2c-spi"><rect class="b" x="520" y="52" width="220" height="30" rx="7"/><text class="ts" x="630" y="67" text-anchor="middle" dominant-baseline="middle">I2C 与 SPI</text></a>
<a href="#/periph/adc-dma"><rect class="b" x="520" y="88" width="220" height="30" rx="7"/><text class="ts" x="630" y="103" text-anchor="middle" dominant-baseline="middle">ADC 与 DMA</text></a>
<rect class="b5" x="20" y="150" width="220" height="32" rx="8"/>
<text class="tb" x="130" y="166" text-anchor="middle" dominant-baseline="middle">RTOS 与架构</text>
<a href="#/rtos/freertos"><rect class="b" x="20" y="188" width="220" height="30" rx="7"/><text class="ts" x="130" y="203" text-anchor="middle" dominant-baseline="middle">FreeRTOS 与优先级反转</text></a>
<a href="#/rtos/baremetal"><rect class="b" x="20" y="224" width="220" height="30" rx="7"/><text class="ts" x="130" y="239" text-anchor="middle" dominant-baseline="middle">裸机架构与状态机</text></a>
<rect class="b4" x="270" y="150" width="220" height="32" rx="8"/>
<text class="tb" x="380" y="166" text-anchor="middle" dominant-baseline="middle">调试与可靠性</text>
<a href="#/tools/hardfault"><rect class="b" x="270" y="188" width="220" height="30" rx="7"/><text class="ts" x="380" y="203" text-anchor="middle" dominant-baseline="middle">HardFault 排查</text></a>
<a href="#/advanced/reliability"><rect class="b" x="270" y="224" width="220" height="30" rx="7"/><text class="ts" x="380" y="239" text-anchor="middle" dominant-baseline="middle">实时性、EMC 与可靠性</text></a>
<rect class="b1" x="520" y="150" width="220" height="32" rx="8"/>
<text class="tb" x="630" y="166" text-anchor="middle" dominant-baseline="middle">系统与功耗</text>
<a href="#/tools/bootloader"><rect class="b" x="520" y="188" width="220" height="30" rx="7"/><text class="ts" x="630" y="203" text-anchor="middle" dominant-baseline="middle">Bootloader 与升级</text></a>
<a href="#/advanced/low-power"><rect class="b" x="520" y="224" width="220" height="30" rx="7"/><text class="ts" x="630" y="239" text-anchor="middle" dominant-baseline="middle">低功耗设计</text></a>
<text class="ts" x="380" y="282" text-anchor="middle">点击方块跳到对应章节；行为面试题没有章节，靠你自己的项目积累</text>
</svg>
<figcaption>图 2：面试主题地图。每个主题都有对应章节，答不上来就回到那一页补原理</figcaption>
</figure>

## 二、C 语言与内存

> [!QUESTION] Q1　volatile 有什么用？
> **答**：告诉编译器这个变量可能被「程序之外」改变，每次都必须真实读写，不能缓存进寄存器或删除。三个典型场景：外设寄存器、ISR 与主循环共享的标志、DMA 缓冲区。例：`while(!flag);` 在 `-O2` 下若 flag 非 volatile，编译器只读一次，变成死循环。注意 volatile **不保证原子性**，也不是同步机制。
>
> **追问**：`volatile int cnt; cnt++` 原子吗？——不是，它是读改写三步，要关中断或用 LDREX/STREX。

> [!QUESTION] Q2　static 有哪几种用法？
> **答**：① 文件级：限制符号只在本文件可见（内部链接），避免命名冲突；② 函数内静态局部变量：生命周期是整个程序，存在 .data / .bss，函数重入时共享，**不可重入**；③ static 函数：同①。
>
> **追问**：静态局部变量何时初始化？——编译期常量初始化，由启动代码清零或从 Flash 拷到 RAM，不是首次调用时。

> [!QUESTION] Q3　`const int *p`、`int *const p`、`const volatile` 分别是什么？
> **答**：从变量名向左读。`const int *p`：指向的数据只读；`int *const p`：指针本身不可变；`const volatile`：只读但随时可能变，用于硬件状态寄存器。全局 const 表放 .rodata（Flash）。例：1 KB 查表数组不加 const 会占 1 KB RAM，在 20 KB RAM 的芯片上就是 5 %。
>
> **追问**：为什么字符串常量应该用 `const char *`？——它在 Flash 中，写入会 HardFault。

> [!QUESTION] Q4　指针有哪些常见陷阱？
> **答**：野指针 / 未初始化；越界；返回局部变量地址；`sizeof(数组形参)` 得到指针大小（Cortex-M 是 4 字节）；把字节流强转为 `uint32_t *` 造成**非对齐访问**——Cortex-M0 会直接 HardFault，M3/M4 对部分指令也不允许。安全做法：`memcpy` 或逐字节移位拼接。
>
> **追问**：为什么强转类型指针可能违反 strict aliasing？——编译器可假设不同类型指针不指向同一对象而重排访问，用 `memcpy` 或 union 规避。

> [!QUESTION] Q5　栈与堆的区别？嵌入式为什么常禁用 malloc？
> **答**：栈自动分配 / 释放、LIFO、速度快、大小固定（启动文件里如 `Stack_Size = 0x400` 即 1 KB），溢出会悄悄踩坏数据；堆动态分配，易碎片化、耗时不确定。长期运行的设备用 malloc 可能运行几周后失败，所以多用静态内存或固定块内存池。例：在 1 KB 栈上声明 `char buf[2048]` 立即溢出。
>
> **追问**：怎么检测栈溢出？——栈底填 0xA5 看水位线、FreeRTOS 的 `uxTaskGetStackHighWaterMark` 与 `configCHECK_FOR_STACK_OVERFLOW`、MPU 保护页。

> [!QUESTION] Q6　结构体的 sizeof 是多少？为什么？
> **答**：`struct{char a; int b; char c;}` 在 32 位 ARM 上是 12 字节（1 + 3 填充 + 4 + 1 + 3 填充），调整成 `int b; char a; char c;` 只要 8 字节。`__attribute__((packed))` 去掉填充，但会产生非对齐访问，M0 可能 HardFault、其他核变慢。通信帧应显式按字节序列化，不要直接 memcpy 结构体。
>
> **追问**：协议结构体直接强转缓冲区有什么风险？——字节序、对齐、编译器填充三者都可能不同。

> [!QUESTION] Q7　大端小端是什么？怎么判断？
> **答**：多字节数在内存中的字节顺序。Cortex-M 为小端，网络字节序为大端。判断：`uint16_t x = 1; *(uint8_t *)&x == 1` 则为小端。例：Modbus 的 16 位寄存器高字节在前，解析时要交换字节。
>
> **追问**：位域能保证跨平台吗？——不能，位序与填充由实现定义，协议用移位掩码代替。

## 三、MCU 外设与中断

> [!QUESTION] Q8　中断延迟由哪几部分组成？
> **答**：当前指令完成（多周期的 LDM/STM 可被打断）、硬件压栈（Cortex-M3/M4 约 12 个周期）、更高优先级中断或关中断时间、Flash 等待周期。例：72 MHz 下 12 周期 ≈ 167 ns，真正拖后腿的往往是别处长时间关中断。
>
> **追问**：怎样缩短最坏延迟？——缩短临界区、合理分配优先级、把耗时处理推给主循环或任务。

> [!QUESTION] Q9　中断服务函数里该做什么、不该做什么？
> **答**：只做「清标志、取数据、置信号」，快进快出。禁止阻塞、`printf`、`malloc`、长循环、等待 Flash 写入。与主循环共享的变量用 volatile 并保证原子；用 RTOS 时只能调 `FromISR` 版本 API，且中断优先级不能高于 `configMAX_SYSCALL_INTERRUPT_PRIORITY` 的设置。
>
> **追问**：为什么 ISR 里不能 `HAL_Delay`？——依赖 SysTick，若 SysTick 优先级不高于当前 ISR 就永远等不到。

> [!QUESTION] Q10　DMA 解决什么问题？使用时要注意什么？
> **答**：外设与内存之间无 CPU 参与地搬运数据。例：ADC 100 kSPS 若每次采样进一次中断，每次约 1 µs，CPU 占用约 10 %；用 DMA 后只在半满 / 全满时中断。注意：缓冲区地址对齐与生命周期、CPU 与 DMA 的总线竞争、带 Cache 的内核（如 M7）要清理 / 无效化 Cache。
>
> **追问**：怎么做双缓冲？——循环模式 + 半传输 / 传输完成两个中断，各处理半个缓冲区。

> [!QUESTION] Q11　I2C、SPI、UART 怎么选？
> **答**：I2C 两线、有地址、多从机、开漏需上拉、常见 100 / 400 kHz；SPI 四线（含片选）、全双工、无地址、可到数十 MHz；UART 异步点对点、双方需约定波特率。例：OLED 刷新大块数据选 SPI，同一总线挂几个温湿度传感器选 I2C，与 PC 调试选 UART。
>
> **追问**：I2C 从机把 SDA 拉死怎么办？——手动给 SCL 发 9 个脉冲再发 STOP，必要时断电复位从机。

> [!QUESTION] Q12　I2C 上拉电阻如何选择？
> **答**：上限由上升时间决定：t_r ≈ 0.8473 × R × C_b。400 kHz 要求 t_r ≤ 300 ns，总线电容 100 pF 时 R ≤ 300 ns / (0.8473 × 100 pF) ≈ 3.5 kΩ；下限由灌电流决定：(3.3 V − 0.4 V) / 3 mA ≈ 970 Ω。取 2.2～3.3 kΩ，低功耗再适当放大并降速。
>
> **追问**：总线电容太大怎么办？——降速、减少设备数、用缓冲器或更小的上拉。

> [!QUESTION] Q13　ADC 精度受哪些因素影响？怎样提高？
> **答**：12 位、3.3 V 参考时 1 LSB ≈ 3.3 / 4096 ≈ 0.81 mV。影响因素：参考电压噪声与漂移、源阻抗过大导致采样电容充不满、电源噪声、布局。对策：加大采样时间、RC 抗混叠滤波、过采样平均（N 次平均噪声约降为 1/√N，16 次约降 4 倍）、校准。有效位数 ENOB 通常低于标称位数。
>
> **追问**：如何判断采样时间够不够？——改变采样时间看读数是否还变。

> [!QUESTION] Q14　定时器怎样产生 1 kHz、25 % 占空比的 PWM？
> **答**：f = f_timer / ((PSC + 1) × (ARR + 1))。72 MHz 时取 PSC = 71（得 1 MHz 计数）、ARR = 999，则 1 kHz；占空比 25 % 即 CCR = 250。分辨率为 1000 级（约 10 位），频率越高分辨率越低。
>
> **追问**：改变占空比为何要用预装载？——避免在周期中途改 CCR 造成毛刺。

## 四、RTOS

> [!QUESTION] Q15　RTOS 任务有哪几种状态？怎么转换？
> **答**：Running、Ready、Blocked、Suspended。任务等延时 / 队列 / 信号量时进入 Blocked，事件到达或超时回 Ready，调度器在 Ready 中选最高优先级运行。Suspended 只能被显式 resume，没有超时。
>
> **追问**：同优先级任务怎么调度？——时间片轮转（可配置）。

> [!QUESTION] Q16　什么是优先级反转？怎么解决？
> **答**：低优先级任务 L 持有互斥锁，高优先级 H 等待，中优先级 M 抢占 L，导致 H 被 M 间接阻塞。1997 年火星探路者就因此反复复位。解决：优先级继承（FreeRTOS 的 mutex 支持，L 临时升到 H 的优先级）、优先级天花板、缩短临界区、避免共享资源。二值信号量没有继承。
>
> **追问**：优先级继承能避免死锁吗？——不能，它只缓解反转。

> [!QUESTION] Q17　互斥量与信号量有什么区别？
> **答**：互斥量有所有者，必须由取得者释放，带优先级继承，用于保护共享资源；信号量无所有者，用于事件同步或计数，可在 ISR 中释放。例：多任务共用 UART 发送用 mutex，ISR 通知任务有数据用二值信号量或任务通知。
>
> **追问**：ISR 里能用 mutex 吗？——不能，ISR 没有任务上下文可继承或阻塞。

> [!QUESTION] Q18　死锁的四个必要条件？怎么避免？
> **答**：互斥、占有且等待、不可剥夺、循环等待。例：A 先拿 M1 再拿 M2，B 反过来拿，各占一把等另一把。避免：全局固定加锁顺序、带超时的获取（如 `xSemaphoreTake(m, pdMS_TO_TICKS(50))`）、一次拿全、减少嵌套锁。
>
> **追问**：现场怎么定位死锁？——看各任务状态与等待对象，超时失败时记录日志。

> [!QUESTION] Q19　任务栈大小怎么定？
> **答**：不要拍脑袋：先给较大值运行，用 `uxTaskGetStackHighWaterMark` 读历史最小剩余，再按实测最大使用量加 25 %～50 % 余量；注意 `printf`、浮点和深层调用会吃栈。例：任务给 512 字，水位线显示最小剩余 40 字，说明已经很危险。
>
> **追问**：中断用哪个栈？——Cortex-M 的 ISR 使用主栈 MSP。

> [!QUESTION] Q20　什么时候该上 RTOS？
> **答**：多个有时限的并发活动、有协议栈（TCP、USB、BLE）、团队协作需要模块解耦时。代价：数 KB RAM、调度开销、更难调试的并发问题。简单项目用「中断 + 状态机 + 主循环」更可预测，见 [裸机架构与状态机](#/rtos/baremetal)。
>
> **追问**：RTOS 能保证实时吗？——只是工具，优先级与临界区设计不当照样超时。

## 五、调试与可靠性

> [!QUESTION] Q21　HardFault 怎么排查？
> **答**：步骤：① 读 CFSR、HFSR、MMFAR、BFAR 判断类型（总线错、用法错、内存管理错）；② 从压栈的寄存器取出出错时的 PC 与 LR，对照 map / 反汇编定位；③ 看常见原因：空指针 / 野指针、栈溢出、非对齐访问（M0）、除零（需使能陷阱）、调用无效函数指针、向量表地址错。详见 [HardFault 排查](#/tools/hardfault)。
>
> **追问**：压栈的 PC 一定是出错指令吗？——精确总线错是，不精确总线错（写缓冲）PC 可能晚几条。

> [!QUESTION] Q22　独立看门狗怎么用？超时怎么算？
> **答**：IWDG 由内部低速 RC（LSI）驱动，启动后不可关闭。超时 ≈ 预分频 × 重载值 / LSI 频率，例：LSI 按 32 kHz，预分频 32、重载 1000，则 32 × 1000 / 32 000 = 1 s（LSI 实际频率与精度以手册为准）。要在确认关键任务都正常后才喂，并记录复位原因。
>
> **追问**：窗口看门狗有什么不同？——喂早了也复位，能发现「跑飞」与「太快」。

> [!QUESTION] Q23　什么是竞态条件？举例并给出解决办法。
> **答**：主循环和 ISR（或两个任务）同时读写同一数据，结果取决于时序。例：8 位机读 16 位计数器，读完低字节时 ISR 更新了值，得到半新半旧的结果；Cortex-M 上 32 位对齐读写是原子的，但 64 位或多字段结构不是。办法：短暂关中断、双缓冲、原子指令、通过队列传递而不是共享。
>
> **追问**：关中断多久算长？——以不超过最紧迫中断的容忍延迟为界，一般应在微秒级。

> [!QUESTION] Q24　偶发、难复现的问题怎么定位？
> **答**：先让现场留证据：带时间戳的环形日志、HardFault 现场与复位原因存备份区；再用 GPIO 打点配合逻辑分析仪缩小范围；用断言守护假设；最后二分法减少变量。例：某设备每隔几小时丢一帧，打点发现总在 Flash 擦除期间，根因是擦除阻塞了串口中断。
>
> **追问**：怎么证明修好了？——在原触发条件下长时间压测（如 72 小时）无复现。

## 六、系统：Bootloader、OTA、低功耗

> [!QUESTION] Q25　Bootloader 做什么？跳转到应用要注意什么？
> **答**：复位后先运行，校验应用（CRC 或签名）后跳转，或接收新固件。跳转步骤：关中断并清 pending、去初始化外设、设置 `SCB->VTOR` 为应用向量表地址、把 MSP 设为向量表第 0 项、跳到第 1 项（复位向量）。应用的链接地址要与此一致。例：Flash 前 32 KB 给 Bootloader，应用从 0x08008000 开始。
>
> **追问**：VTOR 有对齐要求吗？——有，按向量表大小对齐，具体以手册为准。

> [!QUESTION] Q26　OTA 怎样保证掉电不变砖？
> **答**：A/B 双分区：新固件写入非活动分区，校验通过后才改启动标志，新固件首次启动未确认就回滚。单分区方案风险高：写到一半掉电就坏。标志与元数据放独立扇区并带 CRC。例：512 KB Flash 可分 32 KB Bootloader + 两个约 224 KB 应用区。再加签名校验，防止恶意固件。
>
> **追问**：升级包断点续传怎么做？——记录已写偏移，校验整体 CRC。

> [!QUESTION] Q27　电池设备怎样降低功耗？
> **答**：先做电流预算再优化：占空比平均电流 = (I_active × t_active + I_sleep × t_sleep) / T。手段：Stop / Standby + RTC 唤醒、外设时钟用完即关、未用 GPIO 设模拟输入、快跑快睡、传感器断电、查板级漏电（LDO 静态电流、分压电阻）。例：40 ms 活动加 10 s 周期约 33 µA，活动占 79 % 电荷。详见 [低功耗设计](#/advanced/low-power)。
>
> **追问**：调试器接着为什么测到的电流偏大？——调试模块让内核无法进入最低功耗。

> [!QUESTION] Q28　Flash 里的配置参数怎样保证掉电不丢、不磨损？
> **答**：双槽位轮流写，带序号和 CRC，启动时选序号最大且 CRC 正确的一份；擦写寿命一般约 1 万次量级（以手册为准），频繁写要做磨损均衡或改用 EEPROM / FRAM。写前要擦除整页，擦除期间 CPU 可能被阻塞，要避开实时任务。见 [Flash、EEPROM 与数据存储](#/periph/storage)。
>
> **追问**：每秒写一次 Flash 能撑多久？——1 万次约 2.8 小时，必须换方案。

## 七、行为面试

> [!QUESTION] Q29　讲一个你解决过的最难的 bug。
> **答**：按 STAR 讲：背景（什么设备、什么现象）→ 假设与排除（试了什么、为什么错）→ 根因 → 修复 → 复盘。要有数字：「每 6 小时丢一帧，打点发现与 Flash 擦除同步，把擦除放到空闲窗口，压测 72 小时无丢帧」。强调你**怎么缩小范围**，而不是运气。
>
> **追问**：现在回头看，怎样更早发现？——加日志、加断言、提前做压力测试。

> [!QUESTION] Q30　需求不明确或时间不够时你怎么办？
> **答**：先把不确定项列清单与对方确认，给出带假设的方案；时间不够时与产品对齐优先级，砍功能而不是砍测试，并把风险（如未做回滚）写明留档。例：OTA 未做回滚，提前说明现场可能需要人工恢复。
>
> **追问**：有没有因此失败过？——诚实讲一次，并说明学到了什么。

## 例子：把「优先级反转」答成满分

1. **结论**：低优先级持锁、高优先级等待、中优先级抢占，导致高优先级被间接阻塞。
2. **原理**：调度只看优先级，不知道 L 在持有 H 要的锁。
3. **例子**：火星探路者 1997 年看门狗反复复位，根因即此；或者自己的项目里「显示任务」被「日志任务」拖死。
4. **取舍**：优先级继承（FreeRTOS mutex 自带）；继承不解决死锁；最好缩短临界区、减少共享资源。
5. **主动延伸**：二值信号量没有继承，所以保护资源应该用 mutex——这一句通常能让面试官跳到更深的问题。

## 深化：面试官在追问时真正想确认什么

追问不是刁难，而是在**逐层下探**：第一层问「是什么」，第二层问「为什么」，第三层问「如果……会怎样」，第四层问「你怎么验证」。准备时对每个知识点自问四次，能答到第四层的才算真正掌握。例如 volatile：是什么 → 为什么编译器会优化 → 不加会怎样（死循环）→ 你怎么验证（对比 -O0 与 -O2 的反汇编）。会反汇编、会看 map 文件、会用逻辑分析仪的人，比背熟概念的人更受青睐，因为他们**手里有验证手段**。

## 常见坑

1. 背定义不举例，追问一句就露馅
2. 项目里把「我们」说成「我」，被问细节时答不上来
3. 概念混淆：互斥量当信号量用，说不清优先级继承
4. 只讲成功，不讲取舍与失败
5. 不会的问题硬编，不如说「这点我没做过，会这样查」
6. 简历写「精通」，细节却只停在 HAL 调用

## 自测题

模拟面试：先自己限时 30 秒口答，再对照示例答案。

> [!QUESTION] 模拟题 1：请解释 volatile，并说明它能不能替代关中断。
> volatile 禁止编译器缓存与优化对该变量的读写，用于外设寄存器、ISR 共享标志、DMA 缓冲区。它不保证原子性，`cnt++` 仍是读改写三步，所以不能替代关中断或原子指令。例：`-O2` 下 `while(!flag);` 不加 volatile 会变成死循环。

> [!QUESTION] 模拟题 2：设备每隔几小时随机复位一次，你怎么排查？
> 先看复位原因（看门狗、欠压、软件复位、HardFault）；若是看门狗，查哪个任务没签到；若是 HardFault，读 CFSR 与压栈 PC 定位；若是欠压，用示波器看电源跌落与 LDO 余量。同时加环形日志与 GPIO 打点留证据，定位后用长时间压测（如 72 小时）验证修复。

> [!QUESTION] 模拟题 3：I2C 总线上两个传感器偶尔读到 0xFF，你怎么分析？
> 0xFF 常说明总线被释放或从机未响应。排查：示波器看 SDA / SCL 的上升沿（上拉是否过大，400 kHz 要求 t_r ≤ 300 ns）、地址冲突、从机是否仍在上电或休眠、主机是否在读取时被中断打断、总线是否被拉死。做法：降速到 100 kHz 对比，加错误计数与超时恢复（发 9 个 SCL 脉冲）。

> [!QUESTION] 模拟题 4：用 3 分钟介绍你的一个项目，面试官打断你说「这部分是你做的吗」，你怎么答？
> 先坦率区分：「这部分是我负责的 I2C 驱动与上报逻辑，电源板与上位机是同事做的」；然后给出只有亲手做过才知道的细节，如「传感器读失败时我上报 stale 状态位而不是旧值，因为曾因此误判过」，必要时讲一次踩坑与修复。不夸大，不把团队成果算在自己头上。

> [!QUESTION] 模拟题 5：RTOS 里两个任务共享一个 SPI 外设，你怎么设计？
> 用互斥量保护外设访问（带优先级继承），或更好的做法是让一个「SPI 服务任务」独占外设，其他任务通过队列提交请求，彻底避免共享。设置获取超时并记录失败，防止死锁；DMA 完成用信号量或任务通知唤醒；注意互斥量不能在 ISR 中使用。
