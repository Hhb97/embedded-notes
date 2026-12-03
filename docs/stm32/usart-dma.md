---
level: 基础
tags: [STM32, USART, DMA, 空闲中断, 串口]
summary: USART 加 DMA：让串口接收不丢字节，用空闲中断判断一帧结束，以及 DMA 传输中必须注意的缓冲区生命周期。
---

# USART 与 DMA

> [!ABSTRACT] 一句话版本
> - 中断逐字节接收在高波特率下会压垮 CPU；DMA 负责搬字节，CPU 只处理“一帧到了”。
> - 串口空闲中断（IDLE）是判断帧结束的常用手段，适合变长帧。
> - DMA 正在使用的缓冲区不能释放或复用，否则会写到一半被改掉。

## 一、为什么需要 DMA

115200 波特率下每秒约 11.5 KB，平均 87 us 一个字节。若每个字节都进中断，CPU 负担很重。

DMA 的配置思路：

- 源地址：串口数据寄存器；目标地址：接收缓冲区；
- 方向：外设到内存；长度：缓冲区大小；
- 模式：循环模式（持续接收）或普通模式（一次接收）。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：DMA 负责搬字节，IDLE 负责报“一帧结束”，CPU 只做解析">
<text class="ts" x="380" y="24" text-anchor="middle">高波特率下逐字节中断会压垮 CPU</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="105" height="46" rx="9"/>
<rect class="b1" x="665" y="68" width="70" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="640" y1="91" x2="665" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">串口引脚</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">RX / TX</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">USART</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">IDLE 标志</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">DMA</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">搬字节到缓冲</text>
<text class="ts" x="587" y="82" text-anchor="middle" dominant-baseline="middle">帧解析</text>
<text class="ts" x="587" y="101" text-anchor="middle" dominant-baseline="middle">主循环</text>
<text class="ts" x="700" y="82" text-anchor="middle" dominant-baseline="middle">业务</text>
<text class="ts" x="700" y="101" text-anchor="middle" dominant-baseline="middle">处理</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">缓冲区生命周期 · 重新使能 DMA · 清错误标志，是三个高频坑</text>
</svg>
<figcaption>图 1：DMA 负责搬字节，IDLE 负责报“一帧结束”，CPU 只做解析</figcaption>
</figure>

## 二、IDLE 中断判断帧结束

变长帧不知道什么时候结束。开启串口空闲中断后，总线空闲一个字符时间就触发，此时读取 DMA 已写入的字节数：

```c
uint32_t len = RX_SIZE - __HAL_DMA_GET_COUNTER(&hdma_usart1_rx);
process_frame(rx_buf, len);
```

处理完要重新启动 DMA（普通模式）或重置计数器（循环模式），否则下一帧数据位置会错。

## 三、发送也要用 DMA

长包发送用 DMA 可以避免 CPU 死等 `TXE`。注意：

- 发送缓冲区必须是全局或静态的，不能是马上返回的局部变量；
- 用 `HAL_UART_Transmit_DMA()` 后，要等传输完成回调再复用缓冲区；
- 连续多次发送要排队，不能在前一次未完成时覆盖缓冲区。

## 四、错误处理

| 标志 | 含义 | 处理 |
| --- | --- | --- |
| ORE | 溢出错误 | DMA 没及时取走，需清标志并考虑增大缓冲 |
| FE | 帧错误 | 波特率或线材问题 |
| PE | 校验错误 | 双方校验位不一致 |

> [!WARNING] 错误标志会阻塞后续接收
> STM32 的 USART 在错误标志未清除时可能停止接收，务必在错误回调里读取并清除。

## 例子：接收一帧 Modbus RTU

115200、8N1、变长帧，用 IDLE 判断帧尾：

```c
void USART1_IRQHandler(void) {
    if (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_IDLE)) {
        __HAL_UART_CLEAR_IDLEFLAG(&huart1);
        HAL_UART_DMAStop(&huart1);
        uint32_t len = RX_SIZE - __HAL_DMA_GET_COUNTER(&hdma_usart1_rx);
        process_frame(rx_buf, len);
        HAL_UART_Receive_DMA(&huart1, rx_buf, RX_SIZE);
    }
}
```

验证：PC 连续发 8 字节，断点看 `len` 是否等于 8；若等于 0 或远大于 8，多半是 IDLE 标志没清或 DMA 没重启。

## 深化：循环 DMA 要自己算长度

- 循环模式下 DMA 计数器会绕回，帧长要用「写入位置与上次位置之差」计算。
- 缓冲区大小取 2 的幂，取模运算可以用位与替代，效率更高。
- 帧解析要处理“跨越缓冲区末尾”的情况，别假设一帧一定连续存放。

> [!TIP] IDLE 不是帧协议
> IDLE 只说明总线空闲，若协议本身允许帧内间隔，就不能只用 IDLE 断帧。

## 进阶：DMA 突发与 FIFO

DMA 不是“配置的那一瞬间”才搬数据。FIFO 与 burst 设置不当，会出现看起来毫无规律的丢字节：

- 外设到内存且目标总线忙时，FIFO 积压，溢出后丢数据；
- 开启 FIFO 与 4 beat burst，可提高吞吐，但对缓冲区对齐有要求；
- 循环模式下，CPU 读取与 DMA 写入同一区域时要用 `__DMB()` 保证可见性。

更稳的做法是**双缓冲**：DMA 半传输中断处理前半区，传输完成中断处理后半区，CPU 永远不碰 DMA 正在写的那一半。

## 常见坑

1. DMA 缓冲区用局部变量
2. IDLE 后没重新启动 DMA
3. ORE 标志没清导致后续收不到
4. 把 IDLE 当成所有协议的帧边界
5. 发送时覆盖尚未完成的缓冲区

## 自测题

> [!QUESTION] 为什么高波特率下要用 DMA？
> 逐字节中断频率太高会占用大量 CPU；DMA 负责搬字节，CPU 只在整帧到达时处理。

> [!QUESTION] IDLE 中断的作用是什么？
> 检测总线空闲，常用于变长帧的帧结束判断；此时读取 DMA 计数器可得本帧长度。

> [!QUESTION] DMA 发送缓冲区为什么不能是局部变量？
> 函数返回后局部变量失效，DMA 仍可能正在读取该地址，导致数据错乱。

> [!QUESTION] 收不到后续数据时应检查哪些错误标志？
> ORE（溢出）、FE（帧错误）、PE（校验错误）；未清除时 USART 可能停止接收。
