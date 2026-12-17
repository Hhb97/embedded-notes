# Embedded Notes · 嵌入式开发笔记（51 与 STM32）

面向初学者的嵌入式学习站：从 51 单片机的时序与寄存器出发，走到 STM32 的时钟树、HAL、DMA、RTOS、调试仪器与工程化。纯静态，无构建步骤，手机可用。

在线地址：https://hhb97.github.io/embedded-notes/

按**学习阶段**组织，侧边栏和「上一篇 / 下一篇」的顺序就是推荐阅读顺序：**4 个顶部标签 / 8 个阶段 / 63 篇笔记**。电路类笔记（文件仍在 `docs/circuit/`）按它服务的阶段放进对应章节，每个阶段都是「先看懂电路，再写程序」。

## 目录结构

| 顶部标签 | 阶段（篇数） | 解决什么 |
| --- | --- | --- |
| **入门与 51** | ① 入门准备（6）、② 51 单片机（9） | 学习路线、C 与硬件、嵌入式 C 必会、元件读图、电源与稳压；51 最小系统、GPIO、定时器、串口、数码管、DS18B20 单总线、软件 I2C 与 AT24C02、红外遥控与 NEC 解码 |
| **STM32 与外设** | ③ STM32 基础（9）、④ 外设与接口（15） | 最小系统、启动流程与链接脚本、HAL 与寄存器、时钟树、Cortex-M 内核与异常入栈、NVIC、定时器、DMA；ADC 与传感器、滤波与标定、I2C/SPI、存储与 SPI NOR Flash、Modbus、RS485 与 CAN、USB 设备、无线选型、传感器速查、显示器件、步进电机、驱动与低功耗 |
| **工具与系统** | ⑤ 工具与调试（8）、⑥ 裸机与 RTOS（5） | IDE、调试仪器、HardFault 排查、日志、构建、Bootloader、OTA 升级、单元测试与硬件在环；状态机、中断服务程序设计、FreeRTOS 及其通信机制、环形缓冲区 |
| **实战与深入** | ⑦ 项目实战（5）、⑧ 深入与可靠性（6） | 温湿度节点、OLED 菜单、电机 PID、数据采集器、ESP32 + MQTT 联网节点；内存、嵌入式 C 的陷阱、实时性与 EMC、低功耗设计、PCB 入门、面试高频题 |

每篇包含：front matter（难度 / 标签 / 一句话摘要）、核心要点、原理图或时序图、对比表格、**可照着做的「例子」**、**页专属的「深化」与「进阶」**、常见坑、页尾自测题。自测题支持掌握度跟踪：答完点「还要练 / 有印象 / 已掌握」，浏览器按 1 / 3 / 7 / 14 / 30 天安排复习，进度只存本地。

「深化」不是套话：每页都写本页最该继续往下讲的那一段——例如 51 的 12T 与 1T 差异、APB 定时器倍频、I2C 上拉电阻与总线电容、PID 的积分饱和、Bootloader 的向量表重定位。

## 图表与工具链

关键页面的 SVG 原理图随明暗主题自动变色，点击可放大。图形由 `tools/pagegen.py` 统一生成骨架，按 CSS 类着色，不写死颜色。

```bash
python tools/gen_circuit.py       # 电路类笔记（原理图）
python tools/enrich.py            # 每篇插入「例子」
python tools/advanced.py          # 每篇插入「进阶」
python tools/gen_start_c51.py     # 从这里开始 + 51
python tools/gen_stm32.py         # STM32 基础
python tools/gen_periph_rtos.py   # 外设与 RTOS
python tools/gen_tools_project.py # 工具、项目与深入
python tools/build_index.py       # 生成搜索索引
python tools/check.py             # 内容校验
python tools/svgcheck.py          # SVG 排版检查
```

## 本地预览

页面通过 `fetch` 加载 Markdown，需要本地静态服务器：

```bash
python -m http.server 8000
```

然后打开 http://localhost:8000 。

## 新增笔记

1. 在 `docs/<分类>/` 下新建 `.md`，front matter 含 `level` / `tags` / `summary`；
2. 在 `assets/nav.js` 对应阶段下添加（`path` 与文件位置一致即可，不必与分类同名；阶段顺序就是翻页顺序） `{ title: '标题', path: '分类/文件名' }`；新分类还要在 `assets/app.js` 的 `TAB_GROUPS` 里挂载；
3. 页尾必须有 `## 深化：……`、`## 常见坑`、`## 自测题`（至少 3 个 `[!QUESTION]`），每页至少 1 张 `<figure class="fig">` 图解；
4. 运行 `python tools/build_index.py && python tools/check.py && python tools/svgcheck.py`。

写作原则：**准确性优先**。寄存器位名、库函数名与引脚编号以所用芯片的官方手册为准；文中代码只作概念示意。
