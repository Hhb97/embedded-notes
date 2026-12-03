---
level: 基础
tags: [51, UART, 波特率, RI, TI]
summary: 51 串口通信：波特率发生器、发送与接收标志、为什么 RI/TI 必须软件清零，以及如何写一个不丢字节的接收缓冲。
---

# 串口通信

> [!ABSTRACT] 一句话版本
> - UART 是异步通信：双方事先约好波特率、数据位、校验位和停止位。
> - 51 的 RI/TI 标志必须由软件清零；中断入口不会自动帮你清。
> - 接收要用缓冲区与头尾指针，避免在中断里处理整帧数据。

## 一、初始化四件事

1. 定时器 1 设为模式 2，装入波特率初值并启动；
2. `SCON` 设为模式 1（8 位 UART），允许接收 `REN = 1`；
3. 需要中断时使能 `ES` 与 `EA`；
4. 双方参数一致：波特率、8N1（8 数据位、无校验、1 停止位）。

> [!CAUTION] 电平匹配
> 51 多是 5V TTL 串口，PC 的 RS232 电平是 ±12V，必须经过 MAX232 之类的转换；与 3.3V MCU 通信也要确认引脚是否容忍 5V。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：串口数据链路，中断只负责把一个字节放进缓冲区">
<text class="ts" x="380" y="24" text-anchor="middle">异步通信的前提是双方参数完全一致</text>
<rect class="b1" x="30" y="68" width="150" height="48" rx="9"/>
<rect class="b2" x="215" y="68" width="150" height="48" rx="9"/>
<rect class="b3" x="400" y="68" width="150" height="48" rx="9"/>
<rect class="b5" x="585" y="68" width="145" height="48" rx="9"/>
<line class="l" x1="180" y1="92" x2="215" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="92" x2="400" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="92" x2="585" y2="92" marker-end="url(#arr)"/>
<text class="ts" x="105" y="83" text-anchor="middle" dominant-baseline="middle">PC / 传感器</text>
<text class="ts" x="105" y="102" text-anchor="middle" dominant-baseline="middle">TX → RX</text>
<text class="ts" x="290" y="83" text-anchor="middle" dominant-baseline="middle">电平转换</text>
<text class="ts" x="290" y="102" text-anchor="middle" dominant-baseline="middle">TTL ↔ RS232</text>
<text class="ts" x="475" y="83" text-anchor="middle" dominant-baseline="middle">SBUF</text>
<text class="ts" x="475" y="102" text-anchor="middle" dominant-baseline="middle">RI / TI 标志</text>
<text class="ts" x="657" y="83" text-anchor="middle" dominant-baseline="middle">环形缓冲</text>
<text class="ts" x="657" y="102" text-anchor="middle" dominant-baseline="middle">中断写 / 主循环读</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">RI / TI 必须软件清零 · 电平必须匹配 · 接收必须有缓冲</text>
</svg>
<figcaption>图 1：串口数据链路，中断只负责把一个字节放进缓冲区</figcaption>
</figure>

## 二、发送与接收

```c
void uart_putc(unsigned char c) {
    SBUF = c;
    while (!TI);   // 等发送完成
    TI = 0;        // 软件清零
}

void uart_isr(void) interrupt 4 {
    if (RI) {
        RI = 0;
        rx_buf[rx_head++] = SBUF;   // 只搬一个字节
    }
    if (TI) TI = 0;
}
```

接收中断里只做「取一个字节放进缓冲」，帧解析放到主循环。

## 三、环形缓冲区

串口字节可能 burst 到达。用固定大小的环形缓冲：`head` 由中断写，`tail` 由主循环读。

- 满时丢弃新字节并计数，便于发现溢出；
- `head` 与 `tail` 用 `volatile`；
- 帧解析按换行符或固定长度，不依赖「刚好读到一帧」。

## 四、常见异常定位

| 现象 | 常见原因 |
| --- | --- |
| 全是乱码 | 波特率不一致、晶振不匹配 |
| 收到一半丢字节 | 中断里处理太久、缓冲区满 |
| 发送卡死 | 没清 TI 或硬件流控未接 |
| 完全没数据 | TX/RX 接反、没共地、REN 未置位 |

## 例子：11.0592 MHz 下的 9600 波特率

经典 51 用定时器 1 模式 2 作波特率发生器，晶振 11.0592 MHz、SMOD=0 时：

```text
机器周期 = 12 / 11.0592 MHz ≈ 1.085 μs
9600 波特率对应初值 ≈ 253（0xFD）
```

```c
TMOD |= 0x20;                 // T1 模式 2：8 位自动重装
TH1 = TL1 = 0xFD;
SCON = 0x50;                  // 模式 1，允许接收
TR1 = 1;

void main(void) {
    while (1) {
        if (RI) { RI = 0; SBUF = SBUF + 1; }   // 收到字符 +1 回发
        if (TI) TI = 0;
    }
}
```

在串口助手发 `A`，应收到 `B`；若收到乱码，先查双方波特率与晶振。

## 深化：波特率误差会积累

- 11.0592 MHz 晶振常用于 51 串口，因为它能整除常见波特率，误差更小。
- 12 MHz 也能通信，但某些波特率误差偏大，长帧时更容易出错。
- 通信距离长时降低波特率、加屏蔽和共地，比调软件更管用。

> [!TIP] 选晶振先看波特率
> 做串口项目优先选 11.0592 MHz，能省掉大量“偶发乱码”问题。

## 进阶：多字节帧与 RS485

单片机的 UART 只保证字节正确，不保证帧完整。变长帧要靠空闲中断或协议头尾，且必须处理三种异常：

- 帧中途断开：用超时丢弃半帧；
- 噪声插入字节：用 CRC 校验；
- 缓冲区溢出：记录溢出计数，不能静默覆盖。

RS485 还要额外控制收发方向（DE 引脚）：

```c
RS485_DE_HIGH();
HAL_UART_Transmit(...);
while (!tx_done);
RS485_DE_LOW();      // 过早切换会截断最后一字节
```

方向切换要在最后一字节的停止位之后，通常等 `TC` 标志而不是 `TXE`。

## 常见坑

1. RI/TI 没清零导致反复进中断
2. TX/RX 直连 RS232 烧坏芯片
3. 中断里解析整帧导致丢字节
4. 缓冲区满了还继续写
5. 双方串口参数不一致

## 自测题

> [!QUESTION] 51 串口的 RI 和 TI 为什么要软件清零？
> 硬件只置位，不会自动清除；不清零会导致中断反复触发或发送永远“忙”。

> [!QUESTION] 为什么接收中断里只搬一个字节？
> 中断要短；把整帧解析放进中断会阻塞其他事件并造成丢字节，帧解析应在主循环完成。

> [!QUESTION] 为什么 51 常用 11.0592 MHz 晶振？
> 它能更精确地产生常见波特率，降低串口采样误差；12 MHz 在某些波特率下误差较大。

> [!QUESTION] 串口全是乱码最先查什么？
> 双方波特率与帧格式是否一致、晶振频率是否匹配、TX/RX 是否接反、是否共地。
