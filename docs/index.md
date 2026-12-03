<div class="hero">
<div class="eyebrow">Embedded Notes · 51 到 STM32</div>
<h1>嵌入式开发，从时序开始</h1>
<p>先用 51 把寄存器、时序、中断看透，再用 STM32 学时钟树、HAL、DMA、RTOS 与工程化。每篇都配原理图或时序图、常见坑与自测题，按「先大纲，再详细」的顺序走。</p>
<div class="hero-actions">
<a class="btn btn-primary" href="#/start/roadmap">从学习路线开始</a>
<a class="btn btn-ghost" href="#/c51/min-system">直接看 51 最小系统</a>
</div>
</div>

<div id="reviewBox"></div>
<div id="home-stats"></div>

## 学习地图

九条分类线，对应从入门到落地的完整路径。图中方块可点击跳转。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="嵌入式学习地图：从这里开始到 51、STM32、外设、裸机与 RTOS、工具、项目和深入可靠性">
<a href="#/start/roadmap"><rect class="b1" x="20" y="50" width="130" height="48" rx="9"/><text class="ts" x="85" y="74" text-anchor="middle" dominant-baseline="middle">① 从这里开始</text></a>
<a href="#/c51/min-system"><rect class="b2" x="178" y="50" width="130" height="48" rx="9"/><text class="ts" x="243" y="74" text-anchor="middle" dominant-baseline="middle">② 51 单片机</text></a>
<a href="#/stm32/clock"><rect class="b3" x="336" y="50" width="130" height="48" rx="9"/><text class="ts" x="401" y="74" text-anchor="middle" dominant-baseline="middle">③ STM32 基础</text></a>
<a href="#/periph/adc-dma"><rect class="b5" x="494" y="50" width="130" height="48" rx="9"/><text class="ts" x="559" y="74" text-anchor="middle" dominant-baseline="middle">④ 外设与协议</text></a>
<a href="#/rtos/baremetal"><rect class="b1" x="630" y="50" width="110" height="48" rx="9"/><text class="ts" x="685" y="74" text-anchor="middle" dominant-baseline="middle">⑤ 系统与 RTOS</text></a>
<line class="l" x1="150" y1="74" x2="178" y2="74" marker-end="url(#arr)"/>
<line class="l" x1="308" y1="74" x2="336" y2="74" marker-end="url(#arr)"/>
<line class="l" x1="466" y1="74" x2="494" y2="74" marker-end="url(#arr)"/>
<line class="l" x1="624" y1="74" x2="630" y2="74" marker-end="url(#arr)"/>
<text class="ts" x="380" y="26" text-anchor="middle">概念在 51 上建立，在 STM32 上放大，在项目中验证</text>
<rect class="bg" x="20" y="130" width="720" height="62" rx="10"/>
<text class="th" x="380" y="152" text-anchor="middle" dominant-baseline="middle">横切能力：工具链 · 调试仪器 · 构建系统 · Bootloader · 可靠性</text>
<text class="ts" x="380" y="176" text-anchor="middle" dominant-baseline="middle">它们不属于某一层，而是每一层都要回答的问题</text>
<rect class="b1" x="35" y="208" width="130" height="34" rx="8"/><text class="ts" x="100" y="225" text-anchor="middle" dominant-baseline="middle">电路与实例</text>
<rect class="b2" x="220" y="208" width="130" height="34" rx="8"/><text class="ts" x="285" y="225" text-anchor="middle" dominant-baseline="middle">⑥ 工具与调试</text>
<rect class="b3" x="390" y="208" width="130" height="34" rx="8"/><text class="ts" x="455" y="225" text-anchor="middle" dominant-baseline="middle">⑦ 项目实战</text>
<rect class="b5" x="560" y="208" width="130" height="34" rx="8"/><text class="ts" x="625" y="225" text-anchor="middle" dominant-baseline="middle">⑧ 深入与可靠性</text>
</svg>
<figcaption>图 1：九条分类线，电路与实例提供可照着画的原理图，其余是能力主线与工程支撑</figcaption>
</figure>

## 学习路线

| 你想做什么 | 怎么读 |
| --- | --- |
| **第一次接触单片机** | [学习路线](#/start/roadmap) → [C 与硬件基础](#/start/c-hardware) → [51 最小系统](#/c51/min-system) → [GPIO](#/c51/gpio) |
| **把 51 学扎实** | [定时器与中断](#/c51/timer-irq) → [串口](#/c51/uart) → [数码管与总线](#/c51/display-bus) |
| **转向 STM32** | [选型与时钟树](#/stm32/clock) → [GPIO 与 HAL](#/stm32/gpio-hal) → [NVIC](#/stm32/nvic) → [定时器](#/stm32/timer) → [USART 与 DMA](#/stm32/usart-dma) |
| **做完整项目** | [外设与协议](#/periph/i2c-spi) → [工具与调试](#/tools/debug) → [温湿度节点](#/project/sensor-node) → [电机 PID](#/project/motor-pid) |
| **解决现场问题** | [裸机架构](#/rtos/baremetal) → [FreeRTOS](#/rtos/freertos) → [内存与栈](#/advanced/memory) → [实时性与 EMC](#/advanced/reliability) |

> [!TIP] 先做减法
> 不要同时学两块板子、两种 IDE、两套 RTOS。先把 51 的最小系统跑通，再换 STM32；工具够用就好。

<div id="home-cats"></div>

## 每篇怎么学

| 你想做的事 | 怎么操作 |
| --- | --- |
| 先看懂概念 | 读「核心要点」与原理图，把硬件行为用自己的话说一遍 |
| 看代码怎么写 | 看书中的最小片段与寄存器配置，注意芯片型号差异 |
| 自己动手做 | 跟着章节接电路、烧录、用仪器量波形，再对照常见坑 |
| 安排复习 | 自测题标记掌握程度，按 1/3/7/14/30 天回到首页「今日复习」 |
| 搜一个概念 | 顶栏搜索支持中文关键词，例如「波特率」「DMA」「上拉」 |

## 阅读约定

- **页首「核心要点」**：先看结论，再看推导。
- **原理图与时序图**：点击可放大，明暗主题下都清晰。
- **代码片段**：只说明概念，寄存器名称与 API 以所用芯片的官方手册为准。
- **自测题**：默认折叠，先自己答，再展开核对；可标记掌握程度。
- 快捷键：<kbd>Ctrl</kbd> + <kbd>K</kbd> 或 <kbd>/</kbd> 打开全文搜索。
