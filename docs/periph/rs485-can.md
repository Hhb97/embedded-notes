---
level: 进阶
tags: [RS485, CAN, 差分, 仲裁, bxCAN]
summary: 为什么差分能传得远：RS485 的方向控制、终端与偏置电阻，CAN 的显隐性电平、帧格式、逐位仲裁与位时序，附 STM32 bxCAN 500 kbit/s 的完整算术。
---

# RS485 与 CAN 总线

> [!ABSTRACT] 一句话版本
> - 差分信号看“两根线的电压差”而不是对地电压，共模干扰被抵消，所以能传到几百米甚至上千米。
> - RS485 只是物理层：半双工要自己控制 DE 方向，两端各一个 120 Ω 终端，帧格式要上层协议（如 Modbus）定。
> - CAN 把仲裁、CRC、应答、重发、错误隔离都做进了硬件，多主、按 ID 优先级抢总线，位时序决定能不能通信。

## 一、为什么用差分

TTL 串口以对地电压表示 0/1，线一长，两端地电位差和耦合进来的噪声就能直接吃掉 3.3 V 的噪声容限；RS232 用 ±3～±15 V 拉大摆幅，但仍是单端，一般只到十几米。差分把信息放在 A、B 两根双绞线的**电压差**上，噪声同时作用在两根线上（共模），差分接收器把它减掉了。

| | TTL 串口 | RS232 | RS485 | CAN（ISO 11898-2） |
| --- | --- | --- | --- | --- |
| 信号 | 单端 0/3.3 V | 单端 ±3～±15 V | 差分 A/B | 差分 CANH/CANL |
| 典型距离 | < 1 m | ~15 m | 1200 m（低速） | 40 m～1 km，随速率 |
| 拓扑 | 点对点 | 点对点 | 总线，多点（每段通常 32 个单位负载内） | 总线，多主 |
| 数据链路层 | 无 | 无 | 无，需上层协议 | 有：帧、仲裁、CRC、应答 |

RS485 接收器的判决门限约 ±200 mV，共模电压容忍范围约 −7～+12 V；这两个数字是后面“偏置电阻”和“隔离”的依据。

## 二、RS485 半双工收发器与方向控制

<figure class="fig">
<svg viewBox="0 0 760 306" class="dg" role="img" aria-label="图 1：RS485 收发器接线、两端 120 Ω 终端电阻与偏置电阻">
<rect class="b1" x="20" y="70" width="100" height="150" rx="8"/>
<text class="ts" x="70.0" y="128.0" text-anchor="middle" dominant-baseline="middle">STM32</text>
<text class="ts" x="70.0" y="145.0" text-anchor="middle" dominant-baseline="middle">USART</text>
<text class="ts" x="70.0" y="162.0" text-anchor="middle" dominant-baseline="middle">+ GPIO</text>
<rect class="b2" x="200" y="60" width="140" height="160" rx="8"/>
<text class="tb" x="270" y="74" text-anchor="middle" dominant-baseline="middle">MAX485</text>
<text class="ts" x="212" y="100" text-anchor="start" dominant-baseline="middle">DI</text>
<text class="ts" x="212" y="130" text-anchor="start" dominant-baseline="middle">RO</text>
<text class="ts" x="212" y="160" text-anchor="start" dominant-baseline="middle">/RE</text>
<text class="ts" x="212" y="190" text-anchor="start" dominant-baseline="middle">DE</text>
<line class="l" x1="120" y1="100" x2="200" y2="100" marker-end="url(#arr)"/>
<text class="ts" x="160" y="92" text-anchor="middle" dominant-baseline="middle">TX</text>
<line class="l" x1="200" y1="130" x2="120" y2="130" marker-end="url(#arr)"/>
<text class="ts" x="160" y="122" text-anchor="middle" dominant-baseline="middle">RX</text>
<line class="l" x1="120" y1="175" x2="170" y2="175"/>
<line class="l" x1="170" y1="160" x2="170" y2="190"/>
<line class="l" x1="170" y1="160" x2="200" y2="160"/>
<line class="l" x1="170" y1="190" x2="200" y2="190"/>
<circle class="bf" cx="170" cy="175" r="3"/>
<text class="ts" x="146" y="190" text-anchor="middle" dominant-baseline="middle">DE</text>
<line class="l" x1="340" y1="90" x2="720" y2="90"/>
<line class="l" x1="340" y1="190" x2="720" y2="190"/>
<text class="tb" x="352" y="80" text-anchor="start" dominant-baseline="middle">A</text>
<text class="tb" x="352" y="202" text-anchor="start" dominant-baseline="middle">B</text>
<text class="ts" x="630" y="140" text-anchor="middle" dominant-baseline="middle">双绞线</text>
<line class="l" x1="380" y1="90" x2="380" y2="122"/>
<rect class="b3" x="358" y="122" width="44" height="36" rx="8"/>
<text class="ts" x="380.0" y="140.0" text-anchor="middle" dominant-baseline="middle">120Ω</text>
<line class="l" x1="380" y1="158" x2="380" y2="190"/>
<circle class="bf" cx="380" cy="90" r="3"/>
<circle class="bf" cx="380" cy="190" r="3"/>
<line class="l" x1="690" y1="90" x2="690" y2="122"/>
<rect class="b3" x="668" y="122" width="44" height="36" rx="8"/>
<text class="ts" x="690.0" y="140.0" text-anchor="middle" dominant-baseline="middle">120Ω</text>
<line class="l" x1="690" y1="158" x2="690" y2="190"/>
<circle class="bf" cx="690" cy="90" r="3"/>
<circle class="bf" cx="690" cy="190" r="3"/>
<rect class="b2" x="480" y="118" width="110" height="44" rx="8"/>
<text class="ts" x="535.0" y="131.5" text-anchor="middle" dominant-baseline="middle">从机 2</text>
<text class="ts" x="535.0" y="148.5" text-anchor="middle" dominant-baseline="middle">MAX485 + MCU</text>
<line class="l" x1="520" y1="90" x2="520" y2="118"/>
<circle class="bf" cx="520" cy="90" r="3"/>
<line class="l" x1="550" y1="162" x2="550" y2="190"/>
<circle class="bf" cx="550" cy="190" r="3"/>
<text class="ts" x="440" y="22" text-anchor="middle" dominant-baseline="middle">+5V</text>
<line class="l" x1="440" y1="30" x2="440" y2="40"/>
<rect class="b4" x="428" y="40" width="24" height="36" rx="8"/>
<text class="ts" x="468" y="58" text-anchor="start" dominant-baseline="middle">470Ω</text>
<line class="l" x1="440" y1="76" x2="440" y2="90"/>
<circle class="bf" cx="440" cy="90" r="3"/>
<circle class="bf" cx="440" cy="190" r="3"/>
<line class="l" x1="440" y1="190" x2="440" y2="204"/>
<rect class="b4" x="428" y="204" width="24" height="36" rx="8"/>
<text class="ts" x="468" y="222" text-anchor="start" dominant-baseline="middle">470Ω</text>
<line class="l" x1="440" y1="240" x2="440" y2="248"/>
<line class="l" x1="429" y1="248" x2="451" y2="248"/>
<line class="l" x1="433" y1="253" x2="447" y2="253"/>
<line class="l" x1="437" y1="258" x2="443" y2="258"/>
<text class="ts" x="576" y="40" text-anchor="start" dominant-baseline="middle">偏置：A 上拉、B 下拉</text>
<text class="ts" x="568" y="228" text-anchor="start" dominant-baseline="middle">仅在总线某一处放一组</text>
<text class="ts" x="700" y="72" text-anchor="end" dominant-baseline="middle">终端（总线另一端）</text>
<text class="ts" x="404" y="140" text-anchor="start" dominant-baseline="middle">终端</text>
<rect class="bg" x="20" y="268" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="280" text-anchor="middle" dominant-baseline="middle">DE 与 /RE 并联接同一个 GPIO：高电平 = 发送，低电平 = 接收；终端电阻只放总线两端</text>
</svg>
<figcaption>图 1：MAX485 类收发器：一个 GPIO 控制方向，120 Ω 终端放在总线两端，偏置只放一处</figcaption>
</figure>

MAX485 一类收发器有四个数字脚：DI（发送数据输入）、RO（接收数据输出）、/RE（接收使能，低有效）、DE（驱动使能，高有效），两个差分脚 A、B。把 /RE 与 DE 并在一起接一个 GPIO：**高 = 发送，低 = 接收**，发送时自己的接收器被关掉，也就不会回显自己发的字节。

> [!NOTE] 供电与 A/B 标注
> 经典 MAX485 是 5 V 器件，RO 输出 5 V，接 3.3 V MCU 的 RX 要确认引脚耐压或改用 3.3 V 收发器（如 SP3485 一类）。A/B 的标注各厂家不统一，通信不通时先对调 A、B。

**最容易踩的时序坑**：发送完最后一个字节后，要等**移位寄存器也发空（TC）**才能把 DE 拉低，而不是数据寄存器空（TXE）：

```c
void rs485_send(const uint8_t *p, uint16_t n) {
    DE_HIGH();                                   // 先使能驱动器，再发数据
    HAL_UART_Transmit_IT(&huart2, p, n);         // 非阻塞，立即返回
}
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *h) {   // 对应 TC：最后一位已移出
    if (h == &huart2) DE_LOW();                  // 此时才能切回接收
}
// 错误做法：Transmit_IT 返回后立刻 DE_LOW() → 最后 1～2 个字节被截断，
//           9600 bps 下最后一字节还要 1.04 ms 才能移出
```

另外，从机收到请求后不要在微秒级就回复：主机刚发完要花时间切回接收，从机应延时至少一个字符时间（Modbus 本来就有 3.5T 静默）。部分系列（如 G0、L4）的 USART 带硬件 DE 控制，可用 `HAL_RS485Ex_Init` 自动处理；F1、F4 没有，以所用系列参考手册为准。

## 三、终端、偏置、拓扑与距离

- **终端电阻**：双绞线特性阻抗约 120 Ω，信号到达线尾会反射，要在总线**物理上的两个端点**各接一个 120 Ω（跨在 A、B 之间）。中间节点不接；两端各一个并联后总线上量到约 60 Ω（断电测量）。
- **偏置电阻**：总线上没有任何节点发送时，A-B 电压差应落在确定电平，否则接收器会读到随机的 0/1。方法是在**某一处**把 A 上拉到 VCC、B 下拉到 GND（本页按 MAX485 的 A/B 定义）。算一下：两个终端并联 60 Ω，偏置各取 470 Ω、VCC = 5 V，则 V(AB) = 5 × 60 / (60 + 2 × 470) = 0.30 V，高于 0.2 V 门限，但余量不大；偏置阻值越小余量越大，但驱动器负载电流（这里约 5 mA）也越大。
- **拓扑**：手拉手总线，支线越短越好（通常小于 0.3 m 量级）；星形和长支线会产生反射。
- **接地与隔离**：RS485 共模范围有限，远距离两端地电位差可能超过 +12 V，会损坏芯片或误码。工业现场用带隔离的收发器（如 ADM2483 一类），A/B 加 TVS，屏蔽层只在一端接地。

距离随速率下降（典型值，实际取决于线缆与环境）：

| 速率 | 9600 bit/s | 115200 bit/s | 1 Mbit/s | 10 Mbit/s |
| --- | --- | --- | --- | --- |
| RS485 典型距离 | ~1200 m | 数百米 | ~100 m | ~10 m |

## 四、CAN：电平、帧格式

CAN 用 CANH、CANL 两根线。**隐性**（逻辑 1）时两线都约 2.5 V，差分约 0；**显性**（逻辑 0）时 CANH 约 3.5 V、CANL 约 1.5 V，差分约 2 V。显性会“覆盖”隐性，这是仲裁的物理基础（相当于线与）。总线两端同样各一个 120 Ω。MCU 的 CAN_TX / CAN_RX 是逻辑电平，还要接 CAN 收发器（5 V 的 TJA1050 或 3.3 V 的 SN65HVD230 一类）。

标准帧（11 位 ID）结构：

| 字段 | 位数 | 说明 |
| --- | --- | --- |
| SOF | 1 | 起始，显性 |
| ID + RTR | 11 + 1 | 标识符（兼作优先级）、远程帧位 |
| IDE、r0、DLC | 1 + 1 + 4 | 标准/扩展标志、保留、数据长度 0～8 |
| 数据 | 0～64 | 最多 8 字节 |
| CRC + 界定符 | 15 + 1 | 15 位 CRC |
| ACK 槽 + 界定符 | 1 + 1 | 任何收对的节点把 ACK 槽拉成显性 |
| EOF + IFS | 7 + 3 | 帧结束与帧间隔 |

另外，从 SOF 到 CRC 序列之间，发送器每连续 5 个相同位就插入 1 个相反位（位填充），保证有足够的边沿供同步。传 8 字节数据的标准帧：1 + 11 + 1 + 1 + 1 + 4 + 64 + 15 + 1 + 1 + 1 + 7 + 3 = **111 位**（含帧间隔，未填充），500 kbit/s 下 222 µs；最坏填充约再加 24 位，共 135 位 ≈ 270 µs。有效载荷 64 位 / 222 µs ≈ 288 kbit/s，约一半多一点的带宽。

## 五、逐位仲裁

没有主从、谁想发就发：多个节点同时开始发送时，每个节点边发边读总线。发 1（隐性）却读到 0（显性）的节点说明有更高优先级的在发，**立即退出并转为接收**；发的位和读到的一致就继续。ID 数值越小越早出现显性位，优先级越高，赢家的帧不被破坏、也无需重发。

<figure class="fig">
<svg viewBox="0 0 760 354" class="dg" role="img" aria-label="图 2：CAN 逐位仲裁：三个节点的发送位与总线电平">
<text class="ts" x="380" y="18" text-anchor="middle" dominant-baseline="middle">三个节点同时发送：逐位比较，发 1 读到 0 的节点立即退出，赢家的帧完好无损</text>
<text class="ts" x="135.0" y="40" text-anchor="middle" dominant-baseline="middle">SOF</text>
<text class="ts" x="185.0" y="40" text-anchor="middle" dominant-baseline="middle">10</text>
<text class="ts" x="235.0" y="40" text-anchor="middle" dominant-baseline="middle">9</text>
<text class="ts" x="285.0" y="40" text-anchor="middle" dominant-baseline="middle">8</text>
<text class="ts" x="335.0" y="40" text-anchor="middle" dominant-baseline="middle">7</text>
<text class="ts" x="385.0" y="40" text-anchor="middle" dominant-baseline="middle">6</text>
<text class="ts" x="435.0" y="40" text-anchor="middle" dominant-baseline="middle">5</text>
<text class="ts" x="485.0" y="40" text-anchor="middle" dominant-baseline="middle">4</text>
<text class="ts" x="535.0" y="40" text-anchor="middle" dominant-baseline="middle">3</text>
<text class="ts" x="585.0" y="40" text-anchor="middle" dominant-baseline="middle">2</text>
<text class="ts" x="635.0" y="40" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="685.0" y="40" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="104" y="40" text-anchor="end" dominant-baseline="middle">位</text>
<text class="ts" x="10" y="80" text-anchor="start" dominant-baseline="middle">节点 A 0x123</text>
<line class="l" x1="110" y1="94" x2="160" y2="94"/>
<line class="l" x1="160" y1="94" x2="210" y2="94"/>
<line class="l" x1="210" y1="94" x2="260" y2="94"/>
<line class="l" x1="260" y1="66" x2="310" y2="66"/>
<line class="l" x1="260" y1="94" x2="260" y2="66"/>
<line class="l" x1="310" y1="94" x2="360" y2="94"/>
<line class="l" x1="310" y1="66" x2="310" y2="94"/>
<line class="l" x1="360" y1="94" x2="410" y2="94"/>
<line class="l" x1="410" y1="66" x2="460" y2="66"/>
<line class="l" x1="410" y1="94" x2="410" y2="66"/>
<line class="l" x1="460" y1="94" x2="510" y2="94"/>
<line class="l" x1="460" y1="66" x2="460" y2="94"/>
<line class="l" x1="510" y1="94" x2="560" y2="94"/>
<line class="l" x1="560" y1="94" x2="610" y2="94"/>
<line class="l" x1="610" y1="66" x2="660" y2="66"/>
<line class="l" x1="610" y1="94" x2="610" y2="66"/>
<line class="l" x1="660" y1="66" x2="710" y2="66"/>
<text class="ts" x="10" y="150" text-anchor="start" dominant-baseline="middle">节点 B 0x120</text>
<line class="l" x1="110" y1="164" x2="160" y2="164"/>
<line class="l" x1="160" y1="164" x2="210" y2="164"/>
<line class="l" x1="210" y1="164" x2="260" y2="164"/>
<line class="l" x1="260" y1="136" x2="310" y2="136"/>
<line class="l" x1="260" y1="164" x2="260" y2="136"/>
<line class="l" x1="310" y1="164" x2="360" y2="164"/>
<line class="l" x1="310" y1="136" x2="310" y2="164"/>
<line class="l" x1="360" y1="164" x2="410" y2="164"/>
<line class="l" x1="410" y1="136" x2="460" y2="136"/>
<line class="l" x1="410" y1="164" x2="410" y2="136"/>
<line class="l" x1="460" y1="164" x2="510" y2="164"/>
<line class="l" x1="460" y1="136" x2="460" y2="164"/>
<line class="l" x1="510" y1="164" x2="560" y2="164"/>
<line class="l" x1="560" y1="164" x2="610" y2="164"/>
<line class="l" x1="610" y1="164" x2="660" y2="164"/>
<line class="l" x1="660" y1="164" x2="710" y2="164"/>
<text class="ts" x="10" y="220" text-anchor="start" dominant-baseline="middle">节点 C 0x1F0</text>
<line class="l" x1="110" y1="234" x2="160" y2="234"/>
<line class="l" x1="160" y1="234" x2="210" y2="234"/>
<line class="l" x1="210" y1="234" x2="260" y2="234"/>
<line class="l" x1="260" y1="206" x2="310" y2="206"/>
<line class="l" x1="260" y1="234" x2="260" y2="206"/>
<line class="l" x1="310" y1="206" x2="360" y2="206"/>
<line class="l" x1="360" y1="206" x2="410" y2="206"/>
<line class="l" x1="410" y1="206" x2="460" y2="206"/>
<line class="l" x1="460" y1="206" x2="510" y2="206"/>
<line class="l" x1="510" y1="206" x2="560" y2="206"/>
<line class="l" x1="560" y1="206" x2="610" y2="206"/>
<line class="l" x1="610" y1="206" x2="660" y2="206"/>
<line class="l" x1="660" y1="206" x2="710" y2="206"/>
<text class="tb" x="10" y="300" text-anchor="start" dominant-baseline="middle">总线（线与）</text>
<line class="la" x1="110" y1="314" x2="160" y2="314"/>
<line class="la" x1="160" y1="314" x2="210" y2="314"/>
<line class="la" x1="210" y1="314" x2="260" y2="314"/>
<line class="la" x1="260" y1="286" x2="310" y2="286"/>
<line class="la" x1="260" y1="314" x2="260" y2="286"/>
<line class="la" x1="310" y1="314" x2="360" y2="314"/>
<line class="la" x1="310" y1="286" x2="310" y2="314"/>
<line class="la" x1="360" y1="314" x2="410" y2="314"/>
<line class="la" x1="410" y1="286" x2="460" y2="286"/>
<line class="la" x1="410" y1="314" x2="410" y2="286"/>
<line class="la" x1="460" y1="314" x2="510" y2="314"/>
<line class="la" x1="460" y1="286" x2="460" y2="314"/>
<line class="la" x1="510" y1="314" x2="560" y2="314"/>
<line class="la" x1="560" y1="314" x2="610" y2="314"/>
<line class="la" x1="610" y1="314" x2="660" y2="314"/>
<line class="la" x1="660" y1="314" x2="710" y2="314"/>
<line class="ld" x1="310" y1="52" x2="310" y2="318"/>
<text class="ts" x="316" y="243" text-anchor="start" dominant-baseline="middle">C 在 ID7 发 1 却读到 0 → 退出</text>
<line class="ld" x1="610" y1="52" x2="610" y2="318"/>
<text class="ts" x="604" y="106" text-anchor="end" dominant-baseline="middle">A 在 ID1 发 1 却读到 0 → 退出</text>
<text class="ts" x="614" y="176" text-anchor="start" dominant-baseline="middle">B 继续</text>
<text class="ts" x="380" y="340" text-anchor="middle" dominant-baseline="middle">0 = 显性（总线被拉成 0），1 = 隐性；ID 数值最小的 B（0x120）赢得总线，无需重发、无时间损失</text>
</svg>
<figcaption>图 2：CAN 仲裁：ID 越小优先级越高；输掉的节点发的是 1、读到的是 0，自动转为接收</figcaption>
</figure>

图中三个节点 ID 为 0x123（001 0010 0011）、0x120（001 0010 0000）、0x1F0（001 1111 0000）。ID10 到 ID8 三者相同；到 ID7，C 发 1、总线被 A 与 B 拉成 0，C 退出；A 与 B 一直相同到 ID1，A 发 1、B 发 0，A 退出；B（0x120）获胜。因此**把实时性要求高的报文分配小 ID**，同一个 ID 不能由两个节点同时发。

## 六、位时序：能不能通信的关键

CAN 没有时钟线，各节点靠自己的时钟与边沿同步。一个位被划分成时间份额 tq：**同步段 1 tq + BS1 + BS2**，采样点在 BS1 结束处。

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：CAN 位时间的同步段、BS1、BS2 与采样点">
<text class="ts" x="380" y="20" text-anchor="middle" dominant-baseline="middle">一个位时间被划分成若干个时间份额 tq（以 F103 36 MHz、预分频 4 为例）</text>
<line class="la" x1="56" y1="62" x2="704" y2="62"/>
<line class="la" x1="56" y1="56" x2="56" y2="68"/>
<line class="la" x1="704" y1="56" x2="704" y2="68"/>
<text class="ts" x="380" y="48" text-anchor="middle" dominant-baseline="middle">1 位 = 18 tq = 18 × 111.1 ns = 2 µs  →  500 kbit/s</text>
<rect class="b3" x="56" y="90" width="36" height="40" rx="8"/>
<rect class="b1" x="92" y="90" width="504" height="40" rx="8"/>
<text class="ts" x="344.0" y="110.0" text-anchor="middle" dominant-baseline="middle">BS1 = 14 tq（传播段 + 相位缓冲段 1）</text>
<rect class="b2" x="596" y="90" width="108" height="40" rx="8"/>
<text class="ts" x="650.0" y="110.0" text-anchor="middle" dominant-baseline="middle">BS2 3 tq</text>
<line class="l" x1="56" y1="130" x2="56" y2="138"/>
<line class="l" x1="92" y1="130" x2="92" y2="138"/>
<line class="l" x1="128" y1="130" x2="128" y2="138"/>
<line class="l" x1="164" y1="130" x2="164" y2="138"/>
<line class="l" x1="200" y1="130" x2="200" y2="138"/>
<line class="l" x1="236" y1="130" x2="236" y2="138"/>
<line class="l" x1="272" y1="130" x2="272" y2="138"/>
<line class="l" x1="308" y1="130" x2="308" y2="138"/>
<line class="l" x1="344" y1="130" x2="344" y2="138"/>
<line class="l" x1="380" y1="130" x2="380" y2="138"/>
<line class="l" x1="416" y1="130" x2="416" y2="138"/>
<line class="l" x1="452" y1="130" x2="452" y2="138"/>
<line class="l" x1="488" y1="130" x2="488" y2="138"/>
<line class="l" x1="524" y1="130" x2="524" y2="138"/>
<line class="l" x1="560" y1="130" x2="560" y2="138"/>
<line class="l" x1="596" y1="130" x2="596" y2="138"/>
<line class="l" x1="632" y1="130" x2="632" y2="138"/>
<line class="l" x1="668" y1="130" x2="668" y2="138"/>
<line class="l" x1="704" y1="130" x2="704" y2="138"/>
<text class="ts" x="74.0" y="76" text-anchor="middle" dominant-baseline="middle">同步段</text>
<line class="la" x1="596" y1="176" x2="596" y2="134" marker-end="url(#arr-a)"/>
<text class="ta" x="596" y="190" text-anchor="middle" dominant-baseline="middle">采样点：(1 + 14) / 18 = 83.3 %</text>
<line class="ld" x1="74.0" y1="150" x2="74.0" y2="170"/>
<text class="ts" x="56" y="180" text-anchor="start" dominant-baseline="middle">边沿应落在这里</text>
<rect class="bg" x="20" y="212" width="720" height="56" rx="7"/>
<text class="ts" x="380" y="228" text-anchor="middle" dominant-baseline="middle">tq = 预分频 ÷ f(APB1) = 4 ÷ 36 MHz = 111.1 ns；总 tq 数 = 1 + BS1 + BS2 = 18</text>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">重同步：检测到边沿偏差时，把 BS1 拉长或把 BS2 缩短，每次最多 SJW 个 tq</text>
</svg>
<figcaption>图 3：CAN 位时间：采样点在 BS1 之后，位置通常取 75 %～87.5 %</figcaption>
</figure>

STM32F103 的 bxCAN 挂在 APB1（最高 36 MHz）。目标 500 kbit/s：

```text
每位总 tq = 36 MHz ÷ 预分频 ÷ 500 kbit/s
预分频 = 4 → 9 MHz → 每位 18 tq（tq = 4 / 36 MHz = 111.1 ns）
BS1 = 14，BS2 = 3：1 + 14 + 3 = 18 ✓，采样点 = (1 + 14) / 18 = 83.3 %
范围：BS1 1～16，BS2 1～8，SJW 1～4；采样点通常取 75 %～87.5 %
F4 若 APB1 = 42 MHz：预分频 6 → 7 MHz → 14 tq，BS1 = 11、BS2 = 2 → 采样点 85.7 %
```

同一网络所有节点的波特率必须相同，采样点也最好一致；采样点太靠前，总线上传播延迟还没稳定就采样；太靠后，留给重同步的余量不够。

## 例子：F103 以 500 kbit/s 收发，只收 0x120～0x12F

```c
hcan.Instance = CAN1;
hcan.Init.Prescaler = 4;  hcan.Init.Mode = CAN_MODE_NORMAL;   // 自测先用 CAN_MODE_LOOPBACK
hcan.Init.SyncJumpWidth = CAN_SJW_1TQ;
hcan.Init.TimeSeg1 = CAN_BS1_14TQ;  hcan.Init.TimeSeg2 = CAN_BS2_3TQ;
hcan.Init.AutoBusOff = ENABLE;  hcan.Init.AutoRetransmission = ENABLE;   // 其余成员置 DISABLE
HAL_CAN_Init(&hcan);

CAN_FilterTypeDef f = {0};
f.FilterBank = 0;  f.FilterMode = CAN_FILTERMODE_IDMASK;  f.FilterScale = CAN_FILTERSCALE_32BIT;
f.FilterIdHigh = 0x120 << 5;          // 标准 ID 在 32 位寄存器的 [31:21]，高半字要左移 5
f.FilterMaskIdHigh = 0x7F0 << 5;      // 只比较 ID 高 7 位 → 通过 0x120 ~ 0x12F
f.FilterFIFOAssignment = CAN_FILTER_FIFO0;  f.FilterActivation = ENABLE;
HAL_CAN_ConfigFilter(&hcan, &f);
HAL_CAN_Start(&hcan);
HAL_CAN_ActivateNotification(&hcan, CAN_IT_RX_FIFO0_MSG_PENDING);

CAN_TxHeaderTypeDef tx = { .StdId = 0x121, .IDE = CAN_ID_STD, .RTR = CAN_RTR_DATA, .DLC = 2 };
uint8_t d[2] = {0x01, 0xFA};  uint32_t mb;
HAL_CAN_AddTxMessage(&hcan, &tx, d, &mb);                      // 进 3 个发送邮箱之一

void HAL_CAN_RxFifo0MsgPendingCallback(CAN_HandleTypeDef *h) { // 接收中断回调
    CAN_RxHeaderTypeDef rx;  uint8_t buf[8];
    HAL_CAN_GetRxMessage(h, CAN_RX_FIFO0, &rx, buf);           // 取出 rx.StdId、rx.DLC、buf
}
```

验证：用 LOOPBACK 模式自发自收，回调里能收到 ID 0x121、DLC 2；改发 ID 0x130 应被过滤器挡掉。正常模式下**只有一个节点**时没人应答 ACK，它会不停重发，这是正常现象而不是代码错了。

## 深化：CAN 的可靠性来自哪里，和 RS485 差在哪

CAN 每个节点有发送错误计数器 TEC 与接收错误计数器 REC：发送出错 TEC 加 8，成功发送减 1。五种错误检测（位监测、位填充、CRC、帧格式、ACK）任一触发就发错误帧。TEC 或 REC 达 128 进入**被动错误**状态（只能发隐性错误标志，不再干扰总线）；TEC 超过 255 进入 **Bus-Off**，节点自己断开总线，必须等 128 次 11 位隐性序列后恢复（`AutoBusOff` 可让硬件自动恢复）。故障节点会被自动“隔离”，而不是拖垮整条总线。RS485 没有这一层：任何一个节点卡在发送状态（DE 一直为高），整条总线就瘫痪，需要上层协议（超时、地址、重试）和 DE 的软件保护。所以多主、实时性强、干扰大的场合用 CAN；成本低、一主多从的仪表采集用 RS485 + Modbus。

## 常见坑

1. DE 在 TXE 时就拉低，最后一个字节被截断
2. 终端电阻放在每个节点上，或只放一端，波形出现振铃
3. 没有偏置电阻，总线空闲时接收器读到随机字节
4. 3.3 V MCU 直接接 5 V MAX485 的 RO 输出
5. CAN 两端的位时序（预分频、BS1、BS2）不一致，总线一直报错
6. 单节点调试 CAN 以为“发不出去”，其实是没人应答 ACK

## 自测题

> [!QUESTION] RS485 为什么发完最后一个字节要等 TC 而不是 TXE 才切回接收？
> TXE 只表示数据寄存器已搬进移位寄存器，最后一个字节还在一位位发出；此时拉低 DE 会截断它。TC 表示移位寄存器也发空，9600 bps 下两者可差约 1 ms。

> [!QUESTION] 两个 120 Ω 终端并联后是多少？为什么不能每个节点都接？
> 并联为 60 Ω（断电量 A、B 之间）。中间节点也接会把总线负载拉得过低，驱动器带不动，信号幅度下降；终端只需放在传输线的两个物理端点吸收反射。

> [!QUESTION] ID 为 0x123、0x120、0x1F0 三个节点同时发送，谁赢？
> 0x120 赢。0x1F0 在 ID7 位发 1 而总线为 0，先退出；0x123 与 0x120 到 ID1 才不同，0x123 发 1 而总线为 0，退出。

> [!QUESTION] APB1 为 36 MHz，要 500 kbit/s，预分频 4 时 BS1、BS2 怎么选，采样点多少？
> 每位 36 / 4 / 0.5 = 18 tq，取 BS1 = 14、BS2 = 3，1 + 14 + 3 = 18，采样点 15 / 18 = 83.3 %。

> [!QUESTION] 什么情况下 CAN 节点会进入 Bus-Off？
> 发送错误计数器 TEC 超过 255（每次发送出错加 8，成功减 1，例如总线速率不一致造成连续发送失败）；进入后节点不再参与总线，直到收到 128 次 11 位连续隐性后才恢复。
