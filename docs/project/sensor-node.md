---
level: 进阶
tags: [项目, 温湿度, I2C, 低功耗, 数据上报]
summary: 温湿度监测节点：从传感器读取、数据校准到定时上报与低功耗，串起前面积累的 I2C、串口与休眠知识。
---

# 温湿度监测节点

> [!ABSTRACT] 一句话版本
> - 项目按「采样 → 校准 → 缓存 → 上报 → 休眠」五步拆，比写一个大循环更容易调试。
> - 传感器数据要带时间戳与状态位，失败时用上一次有效值并明确标记。
> - 低功耗节点的关键不是进休眠，而是把采样与上报的时序对齐。

## 一、需求与边界

每 10 秒采一次温湿度，每分钟上报一次；串口输出到 PC，按键短按立即上报，长按进入校准模式。

明确边界：传感器断线时不上报假数据；电源低于阈值时降低采样频率。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：一帧上报数据的字节布局">
<text class="th" x="380" y="30" text-anchor="middle">先把一帧的字节排好，两端才不会扯皮</text>
<rect class="b1" x="40" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="85" y="78" text-anchor="middle" dominant-baseline="middle">帧头</text>
<text class="tm" x="85" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b2" x="134" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="179" y="78" text-anchor="middle" dominant-baseline="middle">设备 ID</text>
<text class="tm" x="179" y="96" text-anchor="middle" dominant-baseline="middle">4 B</text>
<rect class="b2" x="228" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="273" y="78" text-anchor="middle" dominant-baseline="middle">序号</text>
<text class="tm" x="273" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b3" x="322" y="62" width="100" height="44" rx="7"/>
<text class="ts" x="372" y="78" text-anchor="middle" dominant-baseline="middle">时间戳</text>
<text class="tm" x="372" y="96" text-anchor="middle" dominant-baseline="middle">4 B</text>
<rect class="b5" x="426" y="62" width="110" height="44" rx="7"/>
<text class="ts" x="481" y="78" text-anchor="middle" dominant-baseline="middle">温度 ×100</text>
<text class="tm" x="481" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b5" x="540" y="62" width="110" height="44" rx="7"/>
<text class="ts" x="595" y="78" text-anchor="middle" dominant-baseline="middle">电压 mV</text>
<text class="tm" x="595" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b4" x="654" y="62" width="76" height="44" rx="7"/>
<text class="ts" x="692" y="78" text-anchor="middle" dominant-baseline="middle">CRC</text>
<text class="tm" x="692" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<text class="ta" x="380" y="130" text-anchor="middle">一帧共 18 字节</text>
<rect class="bg" x="40" y="148" width="680" height="110" rx="9"/>
<text class="tb" x="380" y="170" text-anchor="middle" dominant-baseline="middle">四条约定要先写进文档</text>
<text class="ts" x="380" y="194" text-anchor="middle" dominant-baseline="middle">字节序：统一用大端或小端，别一个字段一个样</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">定点而非浮点：温度 ×100 存整数，省带宽也避开浮点差异</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">序号用来发现丢帧，时间戳用来排序和补数</text>
<rect class="bg" x="40" y="266" width="680" height="28" rx="9"/>
<text class="ts" x="380" y="281" text-anchor="middle" dominant-baseline="middle">留两个字节的保留位，下次加字段时就不用改协议版本</text>
</svg>
<figcaption>图 2：一帧 18 字节的布局。协议是两端的合同，先定下来再写代码</figcaption>
</figure>

协议是两端的合同，**先把一帧的字节排好，再动手写代码**。等两边都写了一半再来对齐字段，返工量会大得多。有四条约定最好一开始就写进文档：

1. **字节序统一。** 大端小端都行，但全协议必须一致。混用是跨平台联调时最常见的坑，现象是数值大小完全不对（0x0102 读成 0x0201）。
2. **用定点不用浮点。** 温度存 `int16_t` 的「×100 整数」，既省带宽，又避开不同平台浮点表示的差异。
3. **带序号。** 收端靠它发现丢帧，比事后对数据总量可靠得多。
4. **留保留字节。** 预留两个字节，下次加字段时不用动协议版本，老设备也能继续跑。

> [!TIP] 断线要上报「无效」，不要上报 0
> 传感器断线时 ADC 往往读到 0 或满量程，直接上报会让服务端以为「温度确实是 0 度」。> 应该用一个约定的无效值（比如 0x8000）或单独一个状态字节标记，> 让收端能区分「测到 0」和「没测到」。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：一次完整的采样—上报—休眠周期">
<text class="ts" x="380" y="24" text-anchor="middle">项目先拆模块，再谈优化</text>
<rect class="b1" x="25" y="68" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="120" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="155" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="315" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="475" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="625" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">RTC 唤醒</text>
<text class="ts" x="90" y="101" text-anchor="middle" dominant-baseline="middle">10 秒周期</text>
<text class="ts" x="250" y="82" text-anchor="middle" dominant-baseline="middle">I2C 采样</text>
<text class="ts" x="250" y="101" text-anchor="middle" dominant-baseline="middle">读原始值 + CRC</text>
<text class="ts" x="410" y="82" text-anchor="middle" dominant-baseline="middle">校准缓存</text>
<text class="ts" x="410" y="101" text-anchor="middle" dominant-baseline="middle">环形缓冲</text>
<text class="ts" x="565" y="82" text-anchor="middle" dominant-baseline="middle">串口上报</text>
<text class="ts" x="565" y="101" text-anchor="middle" dominant-baseline="middle">DMA 发送</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">再休眠</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">Stop 模式</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">失败要标记 stale · 参数要持久化 · 功能稳定后再做低功耗</text>
</svg>
<figcaption>图 1：一次完整的采样—上报—休眠周期</figcaption>
</figure>

## 二、模块划分

| 模块 | 职责 | 依赖 |
| --- | --- | --- |
| sensor | I2C 读取原始值、校验 CRC | I2C 驱动 |
| calib | 偏移与比例修正 | 配置存储 |
| buffer | 环形缓存采样点 | 无 |
| report | 组帧、串口 DMA 发送 | USART + DMA |
| power | 决定何时进入 Stop | RTC |

模块之间通过事件与队列通信，避免互相直接改全局变量。

## 三、采样与校准

传感器原始数据通常含 CRC。读失败时保留上一次有效值，并把状态位置为“stale”。

校准用 `actual = raw * scale + offset`，参数存在 EEPROM 或 Flash 双槽位中，见 [Flash、EEPROM 与数据存储](#/periph/storage)。

## 四、时序与功耗

采样与上报共用同一个 RTC 唤醒节奏：每 10 秒唤醒采样，每 6 次唤醒上报一次。

外设用完立即关闭时钟；I2C 上拉电阻在休眠时仍会耗电，超低功耗场景要考虑由 MCU 控制上拉电源。

> [!TIP] 先做“常供电版”
> 先把功能跑通，再逐步加低功耗。两者一起做，很难判断问题是逻辑还是休眠唤醒。

## 例子：定义一帧上报数据

```text
帧头  AA 55
序号  00 01
温度  2 字节（放大 100 倍，小端）
湿度  2 字节（放大 100 倍，小端）
状态  1 位：bit0=stale，bit1=低电量
CRC   2 字节
帧尾  0D 0A
```

25.6 ℃ 编码为 2560 = `0x0A00`，小端发送 `00 0A`。接收端先校验帧头与 CRC，再用序号判断是否是重复帧。

## 深化：传感器失败不要造数据

- 把「读失败」明确上报为状态位，比填一个看起来合理的值更安全。
- I2C 总线锁死时按第 6 篇的恢复流程处理，并计入错误计数。
- 环形缓存满时丢弃最旧数据，但要记录丢弃数量。

> [!TIP] 低功耗是最后一步
> 功能正确之前做功耗优化，只会让定位问题更难。

## 进阶：时间戳与数据完整性

传感器节点最容易被质疑的是“这条数据到底什么时候采的”。进阶做法：

- 每条记录带 RTC 时间戳与单调递增序号；
- 采样失败不填旧值，而是写状态位；
- 上报失败时本地缓存最近 N 条，恢复后补传。

功耗进一步优化时，把传感器本身也纳入电源控制：休眠前切断传感器电源，唤醒后等待其稳定时间再采样。否则传感器一直耗电，MCU 省下来的电流会被它吃掉。

## 常见坑

1. 传感器断线仍上报旧值但不标记
2. 采样与上报各自用独立延时循环
3. 休眠前没关外设时钟
4. 校准参数只放 RAM
5. 一开始就同时调功能和功耗

## 自测题

> [!QUESTION] 温湿度节点可以按哪五步拆？
> 采样、校准、缓存、上报、休眠；每步独立模块，通过事件与队列通信。

> [!QUESTION] 传感器读取失败时应该怎么做？
> 保留上一次有效值并把状态标记为 stale，明确上报异常，不能伪造正常数据。

> [!QUESTION] 为什么建议先做常供电版本？
> 先验证功能逻辑正确，再加低功耗；两者同时做时难以区分问题是逻辑还是休眠唤醒。

> [!QUESTION] 采样与上报时序怎样对齐？
> 用同一个 RTC 唤醒节奏，例如每 10 秒采样、每 6 次采样上报一次，避免各自用阻塞延时。
