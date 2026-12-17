---
level: 进阶
tags: [USB, CDC, HID, 枚举, 描述符, STM32]
summary: STM32 做 USB 全速设备：总线信号与 48 MHz 时钟、主机轮询与四种传输、枚举过程与描述符层级、CDC 虚拟串口与 HID 键盘，以及识别失败的排查表。
---

# USB 设备入门：枚举、描述符与 CDC / HID

> [!ABSTRACT] 一句话版本
> - USB 是主机轮询的总线：设备不能主动发数据，只能等主机来取；设备「长什么样」由描述符告诉主机，这个交换过程叫枚举。
> - 全速（12 Mbps）设备靠 D+ 上的 1.5 kΩ 上拉被主机发现，时钟必须精确到 48 MHz，STM32 上要用晶振而不是 RC。
> - 入门最快的路径是 CDC 虚拟串口（系统自带驱动）和 HID 键盘（免驱），识别失败时先查时钟、上拉、描述符长度和堆栈。

串口（见 [USART 与 DMA](#/stm32/usart-dma)）够用的地方不必上 USB。但 USB 有几个 UART 做不到的优势：**即插即用的热插拔**、供电与数据同一根线、主机侧不用装驱动就能当串口 / 键盘 / U 盘，速度也高一个量级。代价是协议栈复杂，出了问题不像 UART 那样一个示波器就能看明白。

## 一、速率与总线信号基础

| 速度等级 | 速率 | 典型用途 | 说明 |
| --- | --- | --- | --- |
| Low Speed | 1.5 Mbps | 鼠标、键盘 | 设备把 D− 上拉 |
| Full Speed | 12 Mbps | CDC、HID、小型 MCU 设备 | D+ 上拉 1.5 kΩ；STM32F1 / F4 片上 USB（F4 为 OTG_FS）都是这一档 |
| High Speed | 480 Mbps | U 盘、摄像头 | 需要外部 ULPI PHY 或带 HS PHY 的型号 |

型号细节以所用 MCU 的数据手册与参考手册为准：STM32F103 的 USB 外设只能做设备；F105/F107 与 F4 系列的 OTG_FS 可以做设备或主机。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：全速设备在 D+ 上接 1.5 kΩ 上拉，主机在 D+ 和 D− 上各有 15 kΩ 下拉，VBUS 需分压后检测">
<text class="th" x="380" y="22" text-anchor="middle">全速设备如何被主机发现</text>
<rect class="b1" x="30" y="60" width="170" height="130" rx="9"/>
<rect class="b2" x="540" y="60" width="190" height="130" rx="9"/>
<text class="tb" x="115" y="84" text-anchor="middle" dominant-baseline="middle">主机 / Hub</text>
<text class="ts" x="115" y="108" text-anchor="middle" dominant-baseline="middle">D+、D− 各 15 kΩ</text>
<text class="ts" x="115" y="126" text-anchor="middle" dominant-baseline="middle">下拉到地</text>
<text class="ts" x="115" y="150" text-anchor="middle" dominant-baseline="middle">看到 D+ 被拉高</text>
<text class="ts" x="115" y="168" text-anchor="middle" dominant-baseline="middle">判定有全速设备接入</text>
<text class="tb" x="635" y="84" text-anchor="middle" dominant-baseline="middle">STM32 USB 设备</text>
<text class="ts" x="635" y="108" text-anchor="middle" dominant-baseline="middle">全速收发器 12 Mbps</text>
<text class="ts" x="635" y="126" text-anchor="middle" dominant-baseline="middle">需要精确 48 MHz</text>
<text class="ts" x="635" y="150" text-anchor="middle" dominant-baseline="middle">精度要求约 ±0.25%</text>
<text class="ts" x="635" y="168" text-anchor="middle" dominant-baseline="middle">用晶振，不用 RC</text>
<line class="l" x1="200" y1="96" x2="540" y2="96"/>
<line class="l" x1="200" y1="126" x2="540" y2="126"/>
<line class="l" x1="200" y1="156" x2="540" y2="156"/>
<text class="ts" x="250" y="86" text-anchor="middle" dominant-baseline="middle">D+</text>
<text class="ts" x="250" y="116" text-anchor="middle" dominant-baseline="middle">D−</text>
<text class="ts" x="250" y="146" text-anchor="middle" dominant-baseline="middle">VBUS 5 V</text>
<rect class="b3" x="315" y="36" width="200" height="30" rx="7"/>
<text class="ts" x="415" y="51" text-anchor="middle" dominant-baseline="middle">D+ 经 1.5 kΩ 上拉到 3.3 V</text>
<line class="ld" x1="415" y1="66" x2="415" y2="96"/>
<rect class="b4" x="295" y="200" width="240" height="34" rx="7"/>
<text class="ts" x="415" y="217" text-anchor="middle" dominant-baseline="middle">VBUS 分压后接检测脚（看引脚耐压）</text>
<line class="ld" x1="415" y1="200" x2="415" y2="156"/>
</svg>
<figcaption>图 1：D+ 上拉是「我是全速设备」的唯一宣告；拔掉上拉等于从总线上消失，调试时可以用它让主机重新枚举</figcaption>
</figure>

差分信号 D+ / D− 的电平是 3.3 V 域；VBUS 是 5 V，如果要用一个引脚检测「插没插线」，需要电阻分压降到引脚允许的范围。该引脚是否 5 V 容忍、高电平阈值多少，**以所用 MCU 数据手册为准**。是否需要 VBUS 检测与具体的上拉实现（外接电阻，还是芯片内部可控）也因型号而异（F103 的 USB 外设常需外接 1.5 kΩ，最好串一个 GPIO 控制；F4 的 OTG_FS 内部有上拉，以参考手册为准）。

**48 MHz 时钟**是 STM32 全速 USB 最常见的翻车点。全速要求位速率误差在约 ±0.25% 以内（RC 振荡器做不到，ST 文档也建议用晶振或带 CRS 的时钟恢复方案）。典型配法：

```text
F103：HSE 8 MHz × 9 = 72 MHz（SYSCLK），USB 预分频 1.5 → 48 MHz
F407：HSE 8 MHz ÷ PLLM 8 = 1 MHz，× PLLN 336 = 336 MHz，
      ÷ PLLP 2 = 168 MHz（SYSCLK），÷ PLLQ 7 = 48 MHz（USB）
```

可见 PLL 必须能**精确**凑出 48 MHz；如果晶振是 12 MHz 或 25 MHz，分频系数要重新算，在 CubeMX 时钟树里看 USB 时钟框是不是绿色的 48，比读公式快。

## 二、主机轮询模型、传输类型与端点

USB 里只有**主机**能发起传输。设备把数据准备在端点缓冲里，主机下次来问（IN 令牌）时才带走。所以「设备主动上报」其实是主机在固定周期里轮询。端点方向永远以**主机为视角**：IN 是设备→主机，OUT 是主机→设备；端点地址的 bit7 = 1 表示 IN，如 0x81 是 1 号端点 IN，0x01 是 1 号端点 OUT。EP0 是双向的控制端点，枚举必经之路。

| 传输类型 | 特点 | 全速下典型包长 | 典型用途 |
| --- | --- | --- | --- |
| 控制 Control | 有 SETUP/数据/状态三阶段，有重试，保证送达 | 8/16/32/64 | 枚举、类请求（EP0） |
| 批量 Bulk | 大块数据，不保证延迟，带宽空闲才发，有重试 | ≤ 64 | CDC 数据、U 盘 |
| 中断 Interrupt | 主机按 bInterval 周期轮询，延迟有上限，有重试 | ≤ 64 | 键盘 / 鼠标 HID、CDC 通知 |
| 等时 Isochronous | 保证带宽、不重试，坏了也不重发 | ≤ 1023 | 音频、视频 |

「中断」传输在 USB 里指的是**轮询周期有保证**，不是 MCU 里的中断。HID 键盘常把 bInterval 设成 10（全速下单位为 1 ms，即每 10 ms 问一次）。

## 三、枚举：设备插上之后发生了什么

枚举就是主机一步步问「你是谁、要什么」的过程，设备只需要在 EP0 上老老实实回答。

<figure class="fig">
<svg viewBox="0 0 760 372" class="dg" role="img" aria-label="图 2：USB 枚举顺序，从设备接入到总线复位，再到读描述符、设地址、设配置和类请求">
<text class="th" x="380" y="20" text-anchor="middle">枚举顺序（简化）</text>
<rect class="b1" x="90" y="32" width="120" height="26" rx="7"/>
<rect class="b2" x="550" y="32" width="120" height="26" rx="7"/>
<text class="tb" x="150" y="45" text-anchor="middle" dominant-baseline="middle">主机 Host</text>
<text class="tb" x="610" y="45" text-anchor="middle" dominant-baseline="middle">设备 Device</text>
<line class="ld" x1="150" y1="58" x2="150" y2="306"/>
<line class="ld" x1="610" y1="58" x2="610" y2="306"/>
<text class="ts" x="380" y="77" text-anchor="middle" dominant-baseline="middle">D+ 上拉：设备接入，主机检测到</text>
<line class="l" x1="610" y1="86" x2="150" y2="86" marker-end="url(#arr)"/>
<text class="ts" x="380" y="107" text-anchor="middle" dominant-baseline="middle">总线复位（设备回到默认地址 0）</text>
<line class="l" x1="150" y1="116" x2="610" y2="116" marker-end="url(#arr)"/>
<text class="ts" x="380" y="137" text-anchor="middle" dominant-baseline="middle">GET_DESCRIPTOR(Device)：先读 8 字节，得 bMaxPacketSize0</text>
<line class="l" x1="150" y1="146" x2="610" y2="146" marker-end="url(#arr)"/>
<text class="ts" x="380" y="167" text-anchor="middle" dominant-baseline="middle">SET_ADDRESS(n)：之后改用新地址通信</text>
<line class="l" x1="150" y1="176" x2="610" y2="176" marker-end="url(#arr)"/>
<text class="ts" x="380" y="197" text-anchor="middle" dominant-baseline="middle">GET_DESCRIPTOR(Device)：读完整 18 字节</text>
<line class="l" x1="150" y1="206" x2="610" y2="206" marker-end="url(#arr)"/>
<text class="ts" x="380" y="227" text-anchor="middle" dominant-baseline="middle">GET_DESCRIPTOR(Configuration)：配置 + 接口 + 端点</text>
<line class="l" x1="150" y1="236" x2="610" y2="236" marker-end="url(#arr)"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">SET_CONFIGURATION(1)：设备进入已配置状态</text>
<line class="l" x1="150" y1="266" x2="610" y2="266" marker-end="url(#arr)"/>
<text class="ts" x="380" y="287" text-anchor="middle" dominant-baseline="middle">类请求：CDC 的 SET_LINE_CODING、HID 的报告描述符</text>
<line class="la" x1="150" y1="296" x2="610" y2="296" marker-end="url(#arr-a)"/>
<rect class="bg" x="20" y="318" width="720" height="44" rx="9"/>
<text class="ts" x="380" y="333" text-anchor="middle" dominant-baseline="middle">第一次只取 8 字节，是因为 bMaxPacketSize0 在偏移 7，先知道 EP0 包长才能继续</text>
<text class="ts" x="380" y="351" text-anchor="middle" dominant-baseline="middle">字符串描述符（厂商/产品名）在这之间由主机按索引随时来取</text>
</svg>
<figcaption>图 2：每一步都是主机发起、设备在 EP0 上应答。设备任何一步答错或超时，主机就会重试几次后放弃</figcaption>
</figure>

主机发给设备的每个控制请求，开头都是 8 字节的 SETUP 包：

<figure class="fig">
<svg viewBox="0 0 760 262" class="dg" role="img" aria-label="图 3：左为 8 字节 SETUP 包的字段划分，右为 8 字节 HID 引导键盘报告的字段划分">
<text class="th" x="380" y="22" text-anchor="middle">两个 8 字节结构：SETUP 包与键盘报告</text>
<text class="ts" x="60" y="48" dominant-baseline="middle">SETUP 包（控制传输的第一步）</text>
<rect class="b1" x="60" y="60" width="80" height="48" rx="0"/>
<rect class="b1" x="140" y="60" width="80" height="48" rx="0"/>
<rect class="b3" x="220" y="60" width="160" height="48" rx="0"/>
<rect class="b3" x="380" y="60" width="160" height="48" rx="0"/>
<rect class="b5" x="540" y="60" width="160" height="48" rx="0"/>
<text class="ts" x="100" y="78" text-anchor="middle" dominant-baseline="middle">bmRequest</text>
<text class="ts" x="100" y="94" text-anchor="middle" dominant-baseline="middle">Type 1 B</text>
<text class="ts" x="180" y="78" text-anchor="middle" dominant-baseline="middle">bRequest</text>
<text class="ts" x="180" y="94" text-anchor="middle" dominant-baseline="middle">1 B</text>
<text class="ts" x="300" y="84" text-anchor="middle" dominant-baseline="middle">wValue 2 B</text>
<text class="ts" x="460" y="84" text-anchor="middle" dominant-baseline="middle">wIndex 2 B</text>
<text class="ts" x="620" y="84" text-anchor="middle" dominant-baseline="middle">wLength 2 B</text>
<text class="ts" x="380" y="128" text-anchor="middle" dominant-baseline="middle">例：80 06 00 01 00 00 12 00 = 读设备描述符，最多 18 字节</text>
<text class="ts" x="60" y="164" dominant-baseline="middle">HID 引导键盘报告（IN 端点上报）</text>
<rect class="b3" x="60" y="176" width="80" height="44" rx="0"/>
<rect class="b" x="140" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="220" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="300" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="380" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="460" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="540" y="176" width="80" height="44" rx="0"/>
<rect class="b2" x="620" y="176" width="80" height="44" rx="0"/>
<text class="ts" x="100" y="198" text-anchor="middle" dominant-baseline="middle">modifier</text>
<text class="ts" x="180" y="198" text-anchor="middle" dominant-baseline="middle">reserved</text>
<text class="ts" x="260" y="198" text-anchor="middle" dominant-baseline="middle">key 1</text>
<text class="ts" x="340" y="198" text-anchor="middle" dominant-baseline="middle">key 2</text>
<text class="ts" x="420" y="198" text-anchor="middle" dominant-baseline="middle">key 3</text>
<text class="ts" x="500" y="198" text-anchor="middle" dominant-baseline="middle">key 4</text>
<text class="ts" x="580" y="198" text-anchor="middle" dominant-baseline="middle">key 5</text>
<text class="ts" x="660" y="198" text-anchor="middle" dominant-baseline="middle">key 6</text>
<text class="ts" x="380" y="244" text-anchor="middle" dominant-baseline="middle">例：Left Shift + a → 02 00 04 00 00 00 00 00；松开后再发一包全 0</text>
</svg>
<figcaption>图 3：SETUP 包的 wValue / wIndex / wLength 小端存放；键盘报告里 modifier 是位图，key 1~6 是同时按下的键码</figcaption>
</figure>

SETUP 各字段含义：bmRequestType 的 bit7 是数据方向（1 = 设备到主机），bit6~5 是请求类型（0 标准、1 类、2 厂商），bit4~0 是接收者（0 设备、1 接口、2 端点）；bRequest 是请求号，标准请求里 GET_DESCRIPTOR = 6、SET_ADDRESS = 5、SET_CONFIGURATION = 9；对 GET_DESCRIPTOR，wValue 高字节是描述符类型（1 设备、2 配置、3 字符串），低字节是索引；wLength 是主机最多想要几个字节，设备返回的数据不能超过它。

## 四、描述符层级

主机问到的一切都是描述符，它们是嵌套的：一个设备有若干配置，配置里有若干接口，接口里有若干端点。每个描述符第一个字节是自身长度 bLength，第二个字节是类型 bDescriptorType。

<figure class="fig">
<svg viewBox="0 0 760 346" class="dg" role="img" aria-label="图 4：描述符层级，设备描述符包含配置描述符，配置包含接口，接口包含端点，另有字符串描述符被索引引用">
<text class="th" x="380" y="20" text-anchor="middle">描述符层级：以 CDC 虚拟串口为例</text>
<rect class="b1" x="20" y="40" width="230" height="90" rx="9"/>
<text class="tb" x="135" y="58" text-anchor="middle" dominant-baseline="middle">设备描述符（18 B）</text>
<text class="ts" x="135" y="80" text-anchor="middle" dominant-baseline="middle">bcdUSB · bDeviceClass</text>
<text class="ts" x="135" y="98" text-anchor="middle" dominant-baseline="middle">VID / PID · bcdDevice</text>
<text class="ts" x="135" y="116" text-anchor="middle" dominant-baseline="middle">bMaxPacketSize0 = 8/16/32/64</text>
<rect class="b5" x="20" y="172" width="230" height="70" rx="9"/>
<text class="tb" x="135" y="190" text-anchor="middle" dominant-baseline="middle">字符串描述符</text>
<text class="ts" x="135" y="212" text-anchor="middle" dominant-baseline="middle">语言 ID、厂商、产品、序列号</text>
<text class="ts" x="135" y="228" text-anchor="middle" dominant-baseline="middle">由 iManufacturer 等索引引用</text>
<line class="ld" x1="135" y1="130" x2="135" y2="172" marker-end="url(#arr)"/>
<line class="l" x1="250" y1="72" x2="290" y2="72" marker-end="url(#arr)"/>
<rect class="bg" x="280" y="30" width="220" height="258" rx="9"/>
<rect class="b2" x="290" y="42" width="200" height="64" rx="8"/>
<text class="tb" x="390" y="58" text-anchor="middle" dominant-baseline="middle">配置描述符</text>
<text class="ts" x="390" y="78" text-anchor="middle" dominant-baseline="middle">wTotalLength = 整棵树总长</text>
<text class="ts" x="390" y="94" text-anchor="middle" dominant-baseline="middle">bMaxPower · 供电方式</text>
<rect class="b3" x="290" y="124" width="200" height="56" rx="8"/>
<text class="tb" x="390" y="142" text-anchor="middle" dominant-baseline="middle">接口 0</text>
<text class="ts" x="390" y="162" text-anchor="middle" dominant-baseline="middle">CDC 通信类（0x02）</text>
<rect class="b3" x="290" y="204" width="200" height="56" rx="8"/>
<text class="tb" x="390" y="222" text-anchor="middle" dominant-baseline="middle">接口 1</text>
<text class="ts" x="390" y="242" text-anchor="middle" dominant-baseline="middle">CDC 数据类（0x0A）</text>
<text class="ts" x="640" y="96" text-anchor="middle" dominant-baseline="middle">端点（方向以主机为准）</text>
<rect class="b4" x="540" y="114" width="200" height="34" rx="7"/>
<text class="ts" x="640" y="131" text-anchor="middle" dominant-baseline="middle">0x82 IN · 中断（通知）</text>
<rect class="b4" x="540" y="186" width="200" height="34" rx="7"/>
<text class="ts" x="640" y="203" text-anchor="middle" dominant-baseline="middle">0x01 OUT · 批量（主机发）</text>
<rect class="b4" x="540" y="228" width="200" height="34" rx="7"/>
<text class="ts" x="640" y="245" text-anchor="middle" dominant-baseline="middle">0x81 IN · 批量（设备发）</text>
<line class="l" x1="490" y1="152" x2="540" y2="131" marker-end="url(#arr)"/>
<line class="l" x1="490" y1="232" x2="540" y2="203" marker-end="url(#arr)"/>
<line class="l" x1="490" y1="232" x2="540" y2="245" marker-end="url(#arr)"/>
<rect class="bg" x="20" y="300" width="720" height="36" rx="9"/>
<text class="ts" x="380" y="318" text-anchor="middle" dominant-baseline="middle">主机一次 GET_DESCRIPTOR(Configuration) 就把配置、接口、端点连成一串取走，wTotalLength 必须等于实际总长</text>
</svg>
<figcaption>图 4：ST 中间件里 CDC 的端点分配常见为 0x81 / 0x01 / 0x82，具体以你工程里的 usbd_cdc.h 为准</figcaption>
</figure>

设备描述符里最需要留心的几个字段：`bcdUSB`（如 0x0200 表示 USB 2.0）；`bDeviceClass`（0x00 表示由接口决定，0x02 表示 CDC）；`bMaxPacketSize0`（EP0 包长，全速只能是 8/16/32/64）；`idVendor / idProduct`（VID / PID，主机按它们匹配驱动与记住设备）。

## 五、常用设备类：CDC、HID、MSC

- **CDC-ACM（虚拟串口）**：Windows 10 及之后、Linux、macOS 都带系统驱动（更早的 Windows 需 inf 文件）。设备枚举成 COM 口或 /dev/ttyACM*。两个接口：通信接口（中断 IN 端点上报通知）和数据接口（批量 IN / OUT 传数据）。主机调用的 SET_LINE_CODING（请求号 0x20）会带 7 个字节：波特率 4 B、停止位 1 B、校验 1 B、数据位 1 B——对纯 USB 虚拟串口，**115200 只是信息性的**，不会限制速度；只有做 USB 转 UART 时才需要照它去配置真实串口。
- **HID（人机接口）**：键盘、鼠标、手柄。设备用**报告描述符**描述自己发的数据格式，主机据此解析，所以不用写驱动。引导（boot）键盘报告固定 8 字节：modifier 位图（bit0 左 Ctrl、bit1 左 Shift、bit2 左 Alt、bit3 左 GUI，高 4 位是右侧）、保留 1 字节、最多 6 个同时按下的键码（字母 a 的键码是 0x04）。CubeMX 自带的 HID 示例是鼠标，改键盘要换报告描述符，并同步修改配置描述符里 HID 描述符的报告描述符长度字段。
- **MSC（大容量存储）**：把设备做成 U 盘，主机直接按块读写扇区。注意**文件系统归主机管**：MCU 一边让主机挂载、一边自己用 FatFS 往同一块介质写，会把文件系统写坏，必须互斥。

## 六、STM32 上用 CubeMX 的 USB 设备中间件

CubeMX 里打开 USB_DEVICE（以及 OTG_FS / USB 外设），Class 选「Communication Device Class (Virtual Port Com)」，时钟树确认 USB 48 MHz。生成代码后在 `usbd_cdc_if.c` 里有两个入口：`CDC_Transmit_FS()` 发送，`CDC_Receive_FS()` 是收到数据的回调。

```c
// 发送：上一包没发完会返回 USBD_BUSY，必须自己处理，不能当成发成功了
int usb_write(uint8_t *p, uint16_t n, uint32_t timeout_ms) {
    uint32_t t0 = HAL_GetTick();
    while (CDC_Transmit_FS(p, n) == USBD_BUSY) {
        if (HAL_GetTick() - t0 > timeout_ms) return -1;  // 主机没打开串口时会一直忙
    }
    return 0;           // p 指向的缓冲在发送完成前不能改动
}

// 接收回调：只做拷贝，不要在这里 printf 或长时间处理
static int8_t CDC_Receive_FS(uint8_t *Buf, uint32_t *Len) {
    ring_put(&rx_fifo, Buf, *Len);                  // 入环形缓冲，主循环再解析
    USBD_CDC_SetRxBuffer(&hUsbDeviceFS, &Buf[0]);
    USBD_CDC_ReceivePacket(&hUsbDeviceFS);          // 重新使能接收，否则只收得到一包
    return USBD_OK;
}
```

接收缓冲怎么设计见 [环形缓冲区与生产者-消费者](#/rtos/ringbuffer)。发送长度恰好是 64 的整数倍时，部分主机端读取会等一个短包才返回，需要补发零长度包，是否需要以所用中间件版本与主机驱动实测为准。

> [!WARNING] VID / PID 不能乱用
> ST 例程里的 VID 0x0483 是 ST 自己的厂商号，例程用的 PID（比如虚拟串口常见的 0x5740）只用于演示。**不要拿它出货**。做产品要么向 usb.org 申请自己的 VID，要么向有 VID 子授权业务的厂商申请 PID，具体政策与费用以其官方说明为准。

排错工具：Windows 用 USBView（Windows SDK 带的）看描述符树，Wireshark 配 USBPcap 抓枚举过程；Linux 用 `lsusb -v` 和 `dmesg`。**描述符对不对，看一眼工具里的解析结果比盯着十六进制快得多。**

识别失败时按这张表排查：

| 现象 | 常见原因 | 怎么查 |
| --- | --- | --- |
| 设备管理器出现「未知 USB 设备（设备描述符请求失败）」，代码 43 | 48 MHz 时钟不对；HSE 没起振；bMaxPacketSize0 与实际不符 | 示波器量时钟，或在 CubeMX 里核对 USB 时钟框；检查晶振与负载电容 |
| 主机毫无反应，像没插 | D+ 没有 1.5 kΩ 上拉（F103 常需外接）；D+ / D− 接反；PA11/PA12 被 GPIO 配置占用 | 万用表量 D+ 对地电压，插上后应被拉到约 3.3 V |
| 枚举到一半断开又重连 | 栈 / 堆太小导致 HardFault 复位；wTotalLength 与实际不符；供电掉压 | 看 [HardFault 排查](#/tools/hardfault)；增大 Min_Heap_Size；对比描述符总长 |
| 能识别，串口无数据 | 没重新使能接收；`CDC_Transmit_FS` 一直 BUSY；上位机没置 DTR | 回调里是否调用 ReceivePacket；打印返回值 |
| 偶尔换口或换电脑才失败 | 时钟精度不够；USB 线或 Hub 供电不稳 | 换晶振方案、换线、直连主板后置口 |

## 例子：解码一个 18 字节设备描述符，估 CDC 吞吐

抓到的设备描述符（十六进制，共 18 字节）：

```text
12 01 00 02 02 00 00 40 83 04 40 57 00 02 01 02 03 01
```

逐字段解码（多字节字段小端存放）：

| 偏移 | 字段 | 原始字节 | 值 / 含义 |
| --- | --- | --- | --- |
| 0 | bLength | 12 | 0x12 = 18 字节 |
| 1 | bDescriptorType | 01 | 设备描述符 |
| 2~3 | bcdUSB | 00 02 | 0x0200，USB 2.0 |
| 4 | bDeviceClass | 02 | CDC（通信设备类） |
| 5 | bDeviceSubClass | 00 | — |
| 6 | bDeviceProtocol | 00 | — |
| 7 | bMaxPacketSize0 | 40 | 0x40 = 64，EP0 包长 |
| 8~9 | idVendor | 83 04 | 0x0483（ST 的 VID） |
| 10~11 | idProduct | 40 57 | 0x5740（ST 例程的虚拟串口） |
| 12~13 | bcdDevice | 00 02 | 0x0200，版本 2.00 |
| 14 | iManufacturer | 01 | 字符串索引 1 |
| 15 | iProduct | 02 | 字符串索引 2 |
| 16 | iSerialNumber | 03 | 字符串索引 3 |
| 17 | bNumConfigurations | 01 | 1 个配置 |

数一遍：2 + 2 + 1 + 1 + 1 + 1 + 2 + 2 + 2 + 1 + 1 + 1 + 1 = 18，和 bLength 一致，说明这个设备描述符自洽。

**吞吐估算。** 全速每帧 1 ms，一个批量端点最大包长 64 字节。按协议，全速每帧最多能放 19 个 64 字节批量事务：

```text
19 包/帧 × 64 B = 1216 B/帧 = 1216 B/ms
        ≈ 1.216 MB/s（理论上限，且整条总线上没有别的设备）
```

这是**理论上限**。实际远低于它：主机控制器要与同一总线上的其他设备分带宽；批量传输排在后面；固件里 `CDC_Transmit_FS` 每次只能发一包再等完成回调；主机软件读写缓冲的大小也会拉低速度。具体数值以实测为准，常见做法是应用层攒够较大块（如 512 B 以上）再发，让中间件连续发包。

## 深化：为什么 USB 的「虚拟波特率」与速度无关

很多人刚用 CDC 会担心「上位机设 115200，我这边是不是只有 11.5 KB/s」。不是。CDC 的数据走批量端点，速度由 USB 总线与固件处理能力决定，上位机串口助手里设的波特率只通过 SET_LINE_CODING 告诉设备，设备可以忽略。同一个道理，设成 9600 与 921600 在虚拟串口上速度没有区别。反过来，**如果你的设备后面真的接了一个 UART**（USB 转串口），就必须按这 7 字节去配置那个 UART，否则 USB 一侧快、UART 一侧慢，数据在中间会被丢掉或积压。

## 常见坑

1. 把 USB 时钟接在 HSI / PLL 凑出来的「差不多 48 MHz」上，实验室里能识别，换台电脑就不稳。
2. 上拉电阻随便取（如 10 kΩ），或者用 GPIO 内部上拉代替 1.5 kΩ，边沿与电平都不合要求。
3. 改了端点或加了接口，却没同步修改 wTotalLength 与 bNumInterfaces，主机解析失败。
4. 在接收回调里做耗时处理，或不重新使能接收，导致只能收一包。
5. 发送时不判断 USBD_BUSY，连续发两包第二包被丢掉。
6. 出货用 ST 的 VID/PID，驱动匹配和合规都有风险。
7. 把 MSC 的存储介质同时被主机和 MCU 读写，文件系统损坏。
8. 调试时反复烧录导致主机里残留旧设备记录，PID 或描述符改了之后需卸载旧设备或换个 USB 口。

## 自测题

> [!QUESTION] 为什么说 USB 里设备不能主动发数据？
> USB 是主机轮询总线，所有传输都由主机发起。设备只能把数据放进 IN 端点缓冲，等主机下一次发 IN 令牌才会被取走。HID 里的「按键立刻上报」其实是主机按 bInterval（如 10 ms）轮询的结果。

> [!QUESTION] 全速设备靠什么被主机发现？时钟有什么要求？
> 靠 D+ 上 1.5 kΩ 上拉到 3.3 V，主机看到 D+ 变高就判定有全速设备。USB 时钟必须是 48 MHz 且误差约 ±0.25%，STM32 上要用晶振配 PLL，不能用 RC。

> [!QUESTION] 描述符 `12 01 00 02 02 00 00 40 83 04 40 57 ...` 中，EP0 最大包长和 VID 各是多少？
> 偏移 7 的 0x40 = 64 字节是 EP0 最大包长；偏移 8~9 的 83 04 按小端是 0x0483，即 VID（ST 的厂商号）。

> [!QUESTION] 全速一个批量端点的理论吞吐上限是多少？
> 每帧 1 ms 最多 19 个 64 字节批量包：19 × 64 = 1216 B/ms ≈ 1.2 MB/s，这是理论上限；实际受主机、总线共享、固件发送节奏影响，需实测。

> [!QUESTION] `CDC_Transmit_FS` 返回 USBD_BUSY 该怎么办？
> 说明上一包还没发完（或主机没在读）。要重试或等发送完成再发，并加超时，避免主机没打开串口时死等；发送缓冲在完成前不能改动。

> [!QUESTION] 设备管理器报「设备描述符请求失败」，优先查什么？
> 先查 48 MHz 时钟与 HSE 是否起振，再查 D+ 上拉、bMaxPacketSize0 与实际是否一致，最后查栈 / 堆是否太小导致枚举时复位。
