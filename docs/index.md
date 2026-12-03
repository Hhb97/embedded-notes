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

八个阶段，从入门到落地的完整路径，**侧边栏和「下一篇」的顺序就是推荐阅读顺序**。

<figure class="fig">
<svg viewBox="0 0 760 246" class="dg" role="img" aria-label="嵌入式学习路线：八个阶段依次是入门准备、51 单片机、STM32 基础、外设与接口、工具与调试、裸机与 RTOS、项目实战、深入与可靠性">
<text class="ts" x="380" y="22" text-anchor="middle">按阶段顺序读：概念在 51 上建立，在 STM32 上放大，在项目中验证</text>
<a href="#/start/roadmap"><rect class="b1" x="20" y="40" width="162" height="60" rx="10"/><text class="tb" x="101" y="62" text-anchor="middle" dominant-baseline="middle">① 入门准备</text><text class="ts" x="101" y="84" text-anchor="middle" dominant-baseline="middle">路线、C、电路读图</text></a>
<a href="#/circuit/min-system-51"><rect class="b2" x="206" y="40" width="162" height="60" rx="10"/><text class="tb" x="287" y="62" text-anchor="middle" dominant-baseline="middle">② 51 单片机</text><text class="ts" x="287" y="84" text-anchor="middle" dominant-baseline="middle">时序、中断、串口</text></a>
<a href="#/circuit/stm32-min"><rect class="b3" x="392" y="40" width="162" height="60" rx="10"/><text class="tb" x="473" y="62" text-anchor="middle" dominant-baseline="middle">③ STM32 基础</text><text class="ts" x="473" y="84" text-anchor="middle" dominant-baseline="middle">时钟、HAL、DMA</text></a>
<a href="#/periph/adc-dma"><rect class="b5" x="578" y="40" width="162" height="60" rx="10"/><text class="tb" x="659" y="62" text-anchor="middle" dominant-baseline="middle">④ 外设与接口</text><text class="ts" x="659" y="84" text-anchor="middle" dominant-baseline="middle">ADC、总线、驱动</text></a>
<a href="#/tools/ide"><rect class="b1" x="20" y="148" width="162" height="60" rx="10"/><text class="tb" x="101" y="170" text-anchor="middle" dominant-baseline="middle">⑤ 工具与调试</text><text class="ts" x="101" y="192" text-anchor="middle" dominant-baseline="middle">仪器、构建、烧录</text></a>
<a href="#/rtos/baremetal"><rect class="b2" x="206" y="148" width="162" height="60" rx="10"/><text class="tb" x="287" y="170" text-anchor="middle" dominant-baseline="middle">⑥ 裸机与 RTOS</text><text class="ts" x="287" y="192" text-anchor="middle" dominant-baseline="middle">状态机、任务、同步</text></a>
<a href="#/project/sensor-node"><rect class="b3" x="392" y="148" width="162" height="60" rx="10"/><text class="tb" x="473" y="170" text-anchor="middle" dominant-baseline="middle">⑦ 项目实战</text><text class="ts" x="473" y="192" text-anchor="middle" dominant-baseline="middle">三个完整小项目</text></a>
<a href="#/advanced/memory"><rect class="b5" x="578" y="148" width="162" height="60" rx="10"/><text class="tb" x="659" y="170" text-anchor="middle" dominant-baseline="middle">⑧ 深入与可靠性</text><text class="ts" x="659" y="192" text-anchor="middle" dominant-baseline="middle">内存、实时性、EMC</text></a>
<line class="l" x1="182" y1="70" x2="206" y2="70" marker-end="url(#arr)"/>
<line class="l" x1="368" y1="70" x2="392" y2="70" marker-end="url(#arr)"/>
<line class="l" x1="554" y1="70" x2="578" y2="70" marker-end="url(#arr)"/>
<line class="l" x1="182" y1="178" x2="206" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="368" y1="178" x2="392" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="554" y1="178" x2="578" y2="178" marker-end="url(#arr)"/>
<line class="l" x1="659" y1="100" x2="659" y2="124"/>
<line class="l" x1="659" y1="124" x2="101" y2="124"/>
<line class="l" x1="101" y1="124" x2="101" y2="148" marker-end="url(#arr)"/>
<text class="ts" x="380" y="234" text-anchor="middle">每个阶段内部也是同一个节奏：先看懂电路，再写程序，最后做自测</text>
</svg>
<figcaption>图 1：八个阶段的推荐顺序，方块可点击；电路类笔记已按服务的阶段放进对应章节</figcaption>
</figure>

## 学习路线

| 你想做什么 | 怎么读 |
| --- | --- |
| **第一次接触单片机** | [学习路线](#/start/roadmap) → [C 与硬件基础](#/start/c-hardware) → [元件与电路读图](#/circuit/basics) → [LED 与按键电路](#/circuit/led-button) |
| **把 51 学扎实** | [51 最小系统电路图](#/circuit/min-system-51) → [51 最小系统与时序](#/c51/min-system) → [GPIO](#/c51/gpio) → [定时器与中断](#/c51/timer-irq) → [串口](#/c51/uart) → [数码管与总线](#/c51/display-bus) |
| **转向 STM32** | [最小系统与下载电路](#/circuit/stm32-min) → [选型与时钟树](#/stm32/clock) → [GPIO 与 HAL](#/stm32/gpio-hal) → [NVIC](#/stm32/nvic) → [定时器](#/stm32/timer) → [USART 与 DMA](#/stm32/usart-dma) |
| **接传感器、做完整项目** | [ADC](#/periph/adc-dma) → [传感器接口](#/circuit/sensor-interface) → [I2C 与 SPI](#/periph/i2c-spi) → [工具与调试](#/tools/debug) → [温湿度节点](#/project/sensor-node) → [电机 PID](#/project/motor-pid) |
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
