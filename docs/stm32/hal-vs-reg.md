---
level: 基础
tags: [STM32, 寄存器, 标准库, HAL, LL, CubeMX]
summary: 用同一个任务（翻转 GPIO、配置串口波特率）对比寄存器、标准库、HAL/LL 三种写法，讲清怎么从 HAL 读到寄存器、CubeMX 工程怎么放用户代码，以及学习路线怎么选。
---

# 寄存器、标准库与 HAL：怎么选

> [!ABSTRACT] 一句话版本
> - 三种写法最终都是在读写同一批外设寄存器，区别只在「谁替你查手册、替你判断参数、替你写位」。
> - 寄存器最快最小但最费脑，标准库已停止更新，HAL 好移植但厚，LL 是薄封装，介于两者之间。
> - 学习建议：用 HAL 做项目，同时学会读手册和 HAL 源码，对时序敏感的地方换 LL 或直接寄存器。

## 一、为什么会有三套写法

STM32 的外设（GPIO、USART、TIM……）都是一组内存映射寄存器，直接写某个地址就能控制硬件。这是最底层的方式，但每个系列的寄存器布局不同（F1 的 GPIO 用 CRL/CRH，F4 用 MODER/OTYPER/OSPEEDR/PUPDR），换一颗芯片就要重写。于是 ST 在寄存器之上先后提供了：

- **标准外设库（SPL）**：`stm32f10x_gpio.h` 一类，函数 + 初始化结构体；ST 已不再维护，只覆盖 F0/F1/F2/F3/F4/L1 等老系列；
- **HAL**（Hardware Abstraction Layer）：跨系列统一接口，配合 CubeMX 生成工程，目前 ST 的主推；
- **LL**（Low Layer）：与 HAL 同一发行包，几乎是寄存器操作的内联函数，没有句柄与状态机。

所以「怎么选」本质是在 **开发效率、运行效率、可移植性** 之间取舍。下面用同一个任务把三种写法摆在一起：翻转 PC13 上的 LED，并把 USART1 配成 115200 8N1。

## 二、写法一：直接操作寄存器（F103 示例）

```c
RCC->APB2ENR |= RCC_APB2ENR_IOPCEN | RCC_APB2ENR_IOPAEN | RCC_APB2ENR_USART1EN;  // 先开时钟
// PC13 属于 CRH（引脚 8~15），每脚 4 位：CNF[1:0] MODE[1:0]；PC13 占 bit23:20
GPIOC->CRH = (GPIOC->CRH & ~(0xFu << 20)) | (0x2u << 20);   // MODE=10 (2 MHz) CNF=00 推挽输出
GPIOC->BSRR = GPIO_BSRR_BS13;   // 输出 1（BSRR 低 16 位置位）
GPIOC->BSRR = GPIO_BSRR_BR13;   // 输出 0（BSRR 高 16 位复位）
// PA9 复用推挽 50 MHz：CNF=10 MODE=11 → 0xB，占 CRH bit7:4；PA10 复位默认浮空输入
GPIOA->CRH = (GPIOA->CRH & ~(0xFu << 4)) | (0xBu << 4);
USART1->BRR = (39u << 4) | 1u;                  // 72 MHz / (16 × 115200) = 39.0625 → 整数 39，小数 0.0625×16 = 1
USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
while (!(USART1->SR & USART_SR_TXE));           // 发送一个字节前等 TXE
USART1->DR = 'A';
```

要点：

- **先使能时钟**再配寄存器，否则写入无效（见 [STM32 选型与时钟树](#/stm32/clock)）；
- 波特率寄存器 BRR 的算式、PC13 在 CRH 的哪几位，都得自己查参考手册；F4 上则是 `GPIOC->MODER` 每脚 2 位，`01` 表示输出；
- `BSRR` 原子地置位 / 复位某一位，比 `ODR |= ...` 的读改写安全，中断里改同一端口不会互相覆盖。

## 三、写法二：标准外设库（SPL，已停止更新）

```c
RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC, ENABLE);
GPIO_InitTypeDef g;
g.GPIO_Pin   = GPIO_Pin_13;
g.GPIO_Mode  = GPIO_Mode_Out_PP;
g.GPIO_Speed = GPIO_Speed_2MHz;
GPIO_Init(GPIOC, &g);
GPIO_SetBits(GPIOC, GPIO_Pin_13);
GPIO_ResetBits(GPIOC, GPIO_Pin_13);

USART_InitTypeDef u;
u.USART_BaudRate = 115200;  u.USART_WordLength = USART_WordLength_8b;
u.USART_StopBits = USART_StopBits_1;  u.USART_Parity = USART_Parity_No;
u.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
u.USART_Mode = USART_Mode_Rx | USART_Mode_Tx;
USART_Init(USART1, &u);   USART_Cmd(USART1, ENABLE);
```

可读性比寄存器好得多，波特率由库函数算好。缺点是：库只有 F0/F1/F2/F3/F4/L1 等，**新型号没有**；老教程和老项目（尤其 F103）大量使用，维护旧代码时会遇到。新项目不建议再选。

## 四、写法三：HAL 与 LL（CubeMX 生成）

```c
__HAL_RCC_GPIOC_CLK_ENABLE();
GPIO_InitTypeDef g = {0};
g.Pin = GPIO_PIN_13;  g.Mode = GPIO_MODE_OUTPUT_PP;  g.Speed = GPIO_SPEED_FREQ_LOW;
HAL_GPIO_Init(GPIOC, &g);
HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);
HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);

UART_HandleTypeDef huart1;
huart1.Instance = USART1;                 huart1.Init.BaudRate = 115200;
huart1.Init.WordLength = UART_WORDLENGTH_8B;  huart1.Init.StopBits = UART_STOPBITS_1;
huart1.Init.Parity = UART_PARITY_NONE;    huart1.Init.Mode = UART_MODE_TX_RX;
huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
HAL_UART_Init(&huart1);                   // 内部回调 HAL_UART_MspInit：开时钟、配 PA9/PA10
```

LL 的写法与寄存器几乎一一对应，但有函数名保护：`LL_GPIO_SetOutputPin(GPIOC, LL_GPIO_PIN_13)`、`LL_GPIO_TogglePin(...)`、`LL_APB2_GRP1_EnableClock(...)`。LL 的函数多为 `__STATIC_INLINE`，编译后与手写寄存器相当。

> [!NOTE] 串口时钟与引脚在哪里配
> HAL 把外设时钟、引脚复用放进 `HAL_UART_MspInit()`（在 `stm32f1xx_hal_msp.c`），`HAL_UART_Init()` 只负责串口本身。「串口初始化了却没输出」时，先去看 Msp 里时钟与 GPIO 是否都开了。

## 五、四种方案对比

| 维度 | 寄存器 | 标准库 SPL | HAL | LL |
| --- | --- | --- | --- | --- |
| 代码体积 | 最小 | 中等 | 最大（含句柄、状态机、超时、参数检查） | 接近寄存器 |
| 运行速度 | 最快 | 较慢（函数调用） | 较慢（多层调用 + 校验） | 接近寄存器 |
| 可移植性 | 差（换系列重写） | 差（已停止更新） | 好（同接口跨系列） | 一般（接口相似，参数随系列有差异） |
| 学习成本 | 高（要读手册位定义） | 中 | 低（有 CubeMX） | 中 |
| 可调试性 | 好：寄存器即真相 | 好：源码短 | 中：层次深，但源码完整可单步 | 好 |
| 适合 | 极限性能、极小 Flash、学原理 | 维护旧项目 | 大多数新项目、快速出样 | 时序敏感、要省 Flash |

> [!TIP] 可以混用
> HAL 与 LL 可以在同一工程里并存，CubeMX 的「Project Manager → Advanced Settings」里可以按外设选 HAL 或 LL 驱动。外设用 HAL 初始化，高频翻转引脚那几行换成直接写 `BSRR` 是很常见的做法。

<figure class="fig">
<svg viewBox="0 0 760 262" class="dg" role="img" aria-label="图 1：软件分层与 HAL_GPIO_WritePin 一路下沉到 BSRR 寄存器的过程">
<text class="th" x="180" y="18" text-anchor="middle">软件分层</text>
<text class="th" x="580" y="18" text-anchor="middle">HAL_GPIO_WritePin 一路下沉</text>
<rect class="b1" x="30" y="36" width="300" height="44" rx="8"/>
<rect class="b2" x="30" y="92" width="96" height="44" rx="8"/>
<rect class="b2" x="132" y="92" width="96" height="44" rx="8"/>
<rect class="b" x="234" y="92" width="96" height="44" rx="8"/>
<rect class="b5" x="30" y="148" width="300" height="44" rx="8"/>
<rect class="b3" x="30" y="204" width="300" height="44" rx="8"/>
<text class="t" x="180" y="58" text-anchor="middle" dominant-baseline="middle">应用代码 main.c / 你的驱动</text>
<text class="t" x="78" y="114" text-anchor="middle" dominant-baseline="middle">HAL</text>
<text class="t" x="180" y="114" text-anchor="middle" dominant-baseline="middle">LL</text>
<text class="t" x="282" y="114" text-anchor="middle" dominant-baseline="middle">SPL 旧</text>
<text class="t" x="180" y="170" text-anchor="middle" dominant-baseline="middle">CMSIS 寄存器定义 GPIOC-&gt;BSRR</text>
<text class="t" x="180" y="226" text-anchor="middle" dominant-baseline="middle">硬件外设 GPIOC</text>
<line class="l" x1="180" y1="80" x2="180" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="180" y1="136" x2="180" y2="148" marker-end="url(#arr)"/>
<line class="l" x1="180" y1="192" x2="180" y2="204" marker-end="url(#arr)"/>
<rect class="b2" x="420" y="36" width="320" height="44" rx="8"/>
<rect class="b" x="420" y="92" width="320" height="44" rx="8"/>
<rect class="b5" x="420" y="148" width="320" height="44" rx="8"/>
<rect class="b3" x="420" y="204" width="320" height="44" rx="8"/>
<text class="ts" x="580" y="50" text-anchor="middle" dominant-baseline="middle">HAL_GPIO_WritePin(GPIOC,</text>
<text class="ts" x="580" y="67" text-anchor="middle" dominant-baseline="middle">GPIO_PIN_13, GPIO_PIN_SET)</text>
<text class="ts" x="580" y="114" text-anchor="middle" dominant-baseline="middle">断言检查参数，判断 PinState</text>
<text class="ts" x="580" y="170" text-anchor="middle" dominant-baseline="middle">GPIOx-&gt;BSRR = GPIO_Pin（置位）</text>
<text class="ts" x="580" y="226" text-anchor="middle" dominant-baseline="middle">PC13 输出 1</text>
<line class="l" x1="580" y1="80" x2="580" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="580" y1="136" x2="580" y2="148" marker-end="url(#arr)"/>
<line class="l" x1="580" y1="192" x2="580" y2="204" marker-end="url(#arr)"/>
<line class="ld" x1="330" y1="170" x2="420" y2="170"/>
</svg>
<figcaption>图 1：软件分层与 HAL_GPIO_WritePin 一路下沉到 BSRR 寄存器的过程</figcaption>
</figure>

## 六、怎么从 HAL 一路读到寄存器

不要把 HAL 当黑盒。方法：在 IDE 里对函数名按 F12（跳转到定义），读到出现 `->` 的那一行。以 `HAL_GPIO_WritePin` 为例（F1 / F4 实现大同小异，具体以所用版本的 `stm32xxxx_hal_gpio.c` 为准）：

```c
void HAL_GPIO_WritePin(GPIO_TypeDef *GPIOx, uint16_t GPIO_Pin, GPIO_PinState PinState) {
    assert_param(IS_GPIO_PIN(GPIO_Pin));            // 只有定义了 USE_FULL_ASSERT 才会检查
    if (PinState != GPIO_PIN_RESET) GPIOx->BSRR = GPIO_Pin;                   // 低 16 位：置位
    else                            GPIOx->BSRR = (uint32_t)GPIO_Pin << 16U;  // 高 16 位：复位
}
```

读法是：**函数最后落在哪个寄存器的哪个位**，再对照参考手册该寄存器的位说明。这样就能回答「为什么这样配 PC13 灯不亮」「超时是怎么判断的」。同样，`HAL_UART_Transmit` 本质是循环检查 `SR` 的 TXE 标志、写 `DR`，每步带超时（超时依赖 `HAL_GetTick()`，即 SysTick 中断计数，**在比 SysTick 优先级更高的中断里调用带超时的 HAL 函数会死等**）。

调试时再打开调试器的外设寄存器视图（SFR / Peripheral Registers），对着看一次 `GPIOC->ODR`，比任何猜测都准。

## 七、什么时候该用 LL 或直接寄存器

- **要翻转得快**：模拟时序（软件 SPI / 单总线 / WS2812）、ISR 里要尽快拉引脚，HAL 的调用开销太大；
- **Flash 吃紧**：F103C6（32 KB）这类小容量，整套 HAL 的 UART / DMA 会占掉大半；
- **需要原子操作**：想一次同时改一个端口上的多个位（写 `BSRR` 一次完成），HAL 逐引脚调用做不到；
- **HAL 里没有的功能或 HAL 的行为不满足**（如 DMA 到一半想改地址）：直接读写寄存器。

反之，涉及时钟树、USB、以太网、SD 这类配置繁杂、出错成本高的外设，用 HAL / 中间件更省事。

## 八、CubeMX 工程结构与用户代码放哪里

```text
Core/Inc   main.h  stm32f1xx_hal_conf.h  stm32f1xx_it.h
Core/Src   main.c  stm32f1xx_it.c  stm32f1xx_hal_msp.c  system_stm32f1xx.c
Drivers/   STM32F1xx_HAL_Driver/   CMSIS/
startup_stm32f103xb.s    STM32F103C8Tx_FLASH.ld    project.ioc
```

CubeMX 每次生成会**重写**这些文件，只保留成对标记之间的内容：

<figure class="fig">
<svg viewBox="0 0 760 316" class="dg" role="img" aria-label="图 2：main.c 中蓝色为 CubeMX 重新生成时会被覆盖的区域，绿色 USER CODE 区间会被保留">
<rect class="b1" x="30" y="34" width="420" height="28" rx="6"/>
<rect class="b2" x="30" y="68" width="420" height="28" rx="6"/>
<rect class="b1" x="30" y="102" width="420" height="28" rx="6"/>
<rect class="b2" x="30" y="136" width="420" height="28" rx="6"/>
<rect class="b1" x="30" y="170" width="420" height="28" rx="6"/>
<rect class="b2" x="30" y="204" width="420" height="28" rx="6"/>
<rect class="b1" x="30" y="238" width="420" height="28" rx="6"/>
<rect class="b2" x="30" y="272" width="420" height="28" rx="6"/>
<text class="ts" x="240" y="48" text-anchor="middle" dominant-baseline="middle">#include 与外设句柄 huart1（生成）</text>
<text class="ts" x="240" y="82" text-anchor="middle" dominant-baseline="middle">USER CODE BEGIN PV：你的全局变量</text>
<text class="ts" x="240" y="116" text-anchor="middle" dominant-baseline="middle">HAL_Init · SystemClock_Config · MX_xxx_Init（生成）</text>
<text class="ts" x="240" y="150" text-anchor="middle" dominant-baseline="middle">USER CODE BEGIN 2：app_init();</text>
<text class="ts" x="240" y="184" text-anchor="middle" dominant-baseline="middle">while (1) {（生成）</text>
<text class="ts" x="240" y="218" text-anchor="middle" dominant-baseline="middle">USER CODE BEGIN 3：app_loop();</text>
<text class="ts" x="240" y="252" text-anchor="middle" dominant-baseline="middle">MX_xxx_Init / SystemClock_Config 函数体（生成）</text>
<text class="ts" x="240" y="286" text-anchor="middle" dominant-baseline="middle">USER CODE BEGIN 4：你的回调函数</text>
<rect class="b4" x="490" y="44" width="250" height="100" rx="8"/>
<text class="tb" x="615" y="64" text-anchor="middle" dominant-baseline="middle">错误做法</text>
<text class="ts" x="615" y="88" text-anchor="middle" dominant-baseline="middle">把代码写在 BEGIN/END 之外，</text>
<text class="ts" x="615" y="106" text-anchor="middle" dominant-baseline="middle">改完 .ioc 重新生成后</text>
<text class="ts" x="615" y="124" text-anchor="middle" dominant-baseline="middle">这些改动悄悄消失</text>
<rect class="b2" x="490" y="170" width="250" height="100" rx="8"/>
<text class="tb" x="615" y="190" text-anchor="middle" dominant-baseline="middle">正确做法</text>
<text class="ts" x="615" y="214" text-anchor="middle" dominant-baseline="middle">只在标记之间写；业务代码</text>
<text class="ts" x="615" y="232" text-anchor="middle" dominant-baseline="middle">放进独立的 app.c，main.c</text>
<text class="ts" x="615" y="250" text-anchor="middle" dominant-baseline="middle">里只留一两行调用</text>
</svg>
<figcaption>图 2：main.c 中蓝色为 CubeMX 重新生成时会被覆盖的区域，绿色 USER CODE 区间会被保留</figcaption>
</figure>

标记形如 `/* USER CODE BEGIN 2 */ ... /* USER CODE END 2 */`，`main.c` 里常见的有 `Includes`、`PV`（变量）、`PFP`（函数原型）、`2`（初始化之后）、`3`（循环体内）、`4`（函数定义区）。**业务逻辑建议放自己新建的 `app.c` / `bsp_xxx.c`**，在 `main.c` 的标记里只调用 `app_init()`、`app_loop()`，这样 CubeMX 怎么重新生成都不会碰到业务代码。

## 例子：翻转频率的估算（仅为示意）

假设 F103 跑在 72 MHz，主循环里连续「置高 → 置低」，用示波器测 PC13（注意 PC13 驱动能力弱、速度上限低，实测请换 PA/PB 引脚）。**以下周期数是示意性的估算**，实际取决于时钟、Flash 等待周期、优化等级与 HAL 版本，请以实测为准。

| 写法（-O2 假设） | 每次循环周期数（估） | 翻转频率（估） |
| --- | --- | --- |
| 直接 `BSRR` 两次写 | 2 次写外设约 3 周期 × 2 + 循环跳转约 3 ≈ 9 | 72 / 9 ≈ 8 MHz |
| LL（内联） | 与上相近，≈ 9~10 | ≈ 7~8 MHz |
| HAL_GPIO_WritePin 调用两次 | 每次调用含压栈、比较、写、返回约 22 × 2 + 4 ≈ 48 | 72 / 48 ≈ 1.5 MHz |
| HAL_GPIO_TogglePin 一次一翻 | 每次约 20，一个周期需两次 ≈ 40 | 72 / 40 ≈ 1.8 MHz |

结论：寄存器 / LL 比 HAL 快**约 5 倍**；若用 `-O0`，所有版本都会再慢 2~4 倍，且 HAL 会被函数调用拖得更明显。实际 GPIO 输出的边沿斜率还受引脚速度配置限制，PC13 配 2 MHz 时波形边沿会变得很缓，不要期待看到方波。

## 深化：寄存器写法的三类典型错误

1. **读改写丢位**：`GPIOA->ODR |= 1;` 看着简单，但 CPU 先读 ODR 再写回；中断里也改了同一端口的别的位，就会出现「偶尔灯亮灭错乱」。用 `BSRR` 或把共享端口放进临界区。
2. **位清不干净**：F1 的 CRH 每脚 4 位，只写 `|= 0x2<<20` 而不先清 `0xF<<20`，旧状态残留，模式配成别的组合。
3. **忘记使能时钟**：写入读回都是 0，代码「没错」但没反应。HAL 用 `__HAL_RCC_xxx_CLK_ENABLE()` 帮你避免，直接写寄存器时要自己记。

> [!TIP] 想学原理就手写一次寄存器点灯
> 学习阶段手写一遍寄存器版点灯和串口，再回头读 HAL 源码，会对 `Init` 结构体里每个字段意味着哪几位有直观的认识；之后日常用 HAL，遇到问题能一路追到寄存器。

## 给学习者的选择建议

1. 入门先用 CubeMX + HAL 把外设跑通，建立「现象 → 配置」的感觉；
2. 同时养成读参考手册寄存器章节的习惯，每次用一个新外设先看一遍框图与寄存器表；
3. 遇到 HAL 很慢、很占 Flash 或不满足需求的地方，再局部换 LL 或寄存器；
4. 看到老教程用 `GPIO_Init(GPIOC, &g)` 这类标准库代码，知道它对应 HAL 的 `HAL_GPIO_Init`，结构体字段基本一一映射，不要去混用两套库的头文件。

## 常见坑

1. CubeMX 重新生成后自己的代码消失：代码写在 `USER CODE` 标记之外。
2. 在 HAL 工程里同时包含标准库头文件，符号重复定义，编译一堆错误。
3. 寄存器写法漏开 RCC 时钟，或 `CRH` 位没清干净。
4. 用 `ODR |=` 在中断与主循环里同时改同一端口，位被互相覆盖。
5. 在比 SysTick 优先级高的中断里调用带超时的 HAL 函数，`HAL_GetTick()` 不更新而卡死。
6. 以为 HAL 的 `HAL_Delay` 精确：它依赖 SysTick 1 ms 计数，精度只有 1 ms 且受中断延误影响。

## 自测题

> [!QUESTION] 用寄存器方式配置 PC13 为推挽输出，在 F103 上要改哪个寄存器的哪几位？
> PC13 属于引脚 8~15，对应 `GPIOC->CRH`，占 bit23:20；MODE=10（2 MHz）、CNF=00（通用推挽）即写入 0x2，并要先使能 `RCC->APB2ENR` 的 IOPCEN 位。

> [!QUESTION] 72 MHz 下 USART1 波特率 115200，BRR 应为多少？
> 72 000 000 / (16 × 115200) = 39.0625，整数部分 39，小数部分 0.0625 × 16 = 1，BRR = (39 << 4) | 1 = 0x271，实际波特率与目标一致，误差约 0。

> [!QUESTION] HAL_GPIO_WritePin 最终改的是哪个寄存器？为什么比 ODR 更安全？
> 改的是 `GPIOx->BSRR`：低 16 位置位、高 16 位复位，一次写入原子完成；`ODR |=` 是读-改-写，被中断打断时会丢掉别处的修改。

> [!QUESTION] 为什么推荐把业务代码放进独立的 app.c？
> CubeMX 重新生成会改写 main.c 等文件，只保留 USER CODE BEGIN/END 之间的内容；业务放在自己的 `.c` 里，main.c 只放一两行调用，既不会被覆盖，也让 main.c 一目了然。

> [!QUESTION] 要在 ISR 里尽快拉高拉低引脚，选 HAL 还是 LL？
> 选 LL 或直接写 `BSRR`：它们是内联的寄存器操作，省掉了函数调用与参数检查；HAL 版本每次调用约 20 个周期，在 72 MHz 下差不多是 0.3 µs 一次，对高频翻转太慢。
