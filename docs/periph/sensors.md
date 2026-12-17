---
level: 基础
tags: [传感器, NTC, DS18B20, HC-SR04, MPU6050, 接口]
summary: 按“测什么”整理常用传感器：接口、供电、精度量级与常见坑，含 NTC 查表算温度、超声波测距时间换算、MPU6050 量程与互补滤波。
---

# 常用传感器速查与接口

> [!ABSTRACT] 一句话版本
> - 选传感器先看接口：模拟占 ADC、单总线占一个 GPIO、I2C/SPI 占总线、脉冲类占定时器，MCU 资源决定能接多少个。
> - 每种传感器都有一个“教科书上不写但一定会踩”的坑：DS18B20 的 85 ℃、超声波的 5 V 回波、MPU6050 的睡眠态、MQ 的预热。
> - 表里的精度只是数量级，具体数值与电压范围以器件手册为准。

## 一、先按接口分类

<figure class="fig">
<svg viewBox="0 0 760 358" class="dg" role="img" aria-label="图 1：常用传感器按接口类型分类的选型地图">
<text class="ts" x="380" y="18" text-anchor="middle" dominant-baseline="middle">先看接口，再选 MCU 资源：同一类接口的器件可以共用一组引脚</text>
<rect class="b1" x="20" y="36" width="136" height="44" rx="8"/>
<text class="tb" x="88.0" y="49.5" text-anchor="middle" dominant-baseline="middle">模拟电压</text>
<text class="ts" x="88.0" y="66.5" text-anchor="middle" dominant-baseline="middle">占 ADC 通道</text>
<rect class="b" x="20" y="92" width="136" height="28" rx="8"/>
<text class="ts" x="88.0" y="106.0" text-anchor="middle" dominant-baseline="middle">NTC 热敏电阻</text>
<rect class="b" x="20" y="126" width="136" height="28" rx="8"/>
<text class="ts" x="88.0" y="140.0" text-anchor="middle" dominant-baseline="middle">光敏电阻</text>
<rect class="b" x="20" y="160" width="136" height="28" rx="8"/>
<text class="ts" x="88.0" y="174.0" text-anchor="middle" dominant-baseline="middle">MQ 气体（模拟）</text>
<rect class="b" x="20" y="194" width="136" height="28" rx="8"/>
<text class="ts" x="88.0" y="208.0" text-anchor="middle" dominant-baseline="middle">线性霍尔</text>
<rect class="b2" x="168" y="36" width="136" height="44" rx="8"/>
<text class="tb" x="236.0" y="49.5" text-anchor="middle" dominant-baseline="middle">单总线</text>
<text class="ts" x="236.0" y="66.5" text-anchor="middle" dominant-baseline="middle">1 个 GPIO + 上拉</text>
<rect class="b" x="168" y="92" width="136" height="28" rx="8"/>
<text class="ts" x="236.0" y="106.0" text-anchor="middle" dominant-baseline="middle">DS18B20</text>
<rect class="b" x="168" y="126" width="136" height="28" rx="8"/>
<text class="ts" x="236.0" y="140.0" text-anchor="middle" dominant-baseline="middle">DHT11 / DHT22</text>
<rect class="b" x="168" y="160" width="136" height="28" rx="8"/>
<text class="ts" x="236.0" y="174.0" text-anchor="middle" dominant-baseline="middle">时序靠定时器</text>
<rect class="b3" x="316" y="36" width="136" height="44" rx="8"/>
<text class="tb" x="384.0" y="49.5" text-anchor="middle" dominant-baseline="middle">I2C</text>
<text class="ts" x="384.0" y="66.5" text-anchor="middle" dominant-baseline="middle">2 线，按地址挂多个</text>
<rect class="b" x="316" y="92" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="106.0" text-anchor="middle" dominant-baseline="middle">SHT3x</text>
<rect class="b" x="316" y="126" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="140.0" text-anchor="middle" dominant-baseline="middle">BH1750</text>
<rect class="b" x="316" y="160" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="174.0" text-anchor="middle" dominant-baseline="middle">VL53L0X</text>
<rect class="b" x="316" y="194" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="208.0" text-anchor="middle" dominant-baseline="middle">MPU6050</text>
<rect class="b" x="316" y="228" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="242.0" text-anchor="middle" dominant-baseline="middle">BMP280</text>
<rect class="b" x="316" y="262" width="136" height="28" rx="8"/>
<text class="ts" x="384.0" y="276.0" text-anchor="middle" dominant-baseline="middle">INA219</text>
<rect class="b5" x="464" y="36" width="136" height="44" rx="8"/>
<text class="tb" x="532.0" y="49.5" text-anchor="middle" dominant-baseline="middle">SPI</text>
<text class="ts" x="532.0" y="66.5" text-anchor="middle" dominant-baseline="middle">4 线，速度高</text>
<rect class="b" x="464" y="92" width="136" height="28" rx="8"/>
<text class="ts" x="532.0" y="106.0" text-anchor="middle" dominant-baseline="middle">BMP280（SPI 模式）</text>
<rect class="b" x="464" y="126" width="136" height="28" rx="8"/>
<text class="ts" x="532.0" y="140.0" text-anchor="middle" dominant-baseline="middle">高速 IMU / ADC</text>
<rect class="b" x="464" y="160" width="136" height="28" rx="8"/>
<text class="ts" x="532.0" y="174.0" text-anchor="middle" dominant-baseline="middle">SD 卡 / Flash</text>
<rect class="b4" x="612" y="36" width="136" height="44" rx="8"/>
<text class="tb" x="680.0" y="49.5" text-anchor="middle" dominant-baseline="middle">脉冲 / 计时</text>
<text class="ts" x="680.0" y="66.5" text-anchor="middle" dominant-baseline="middle">定时器捕获 / 计数</text>
<rect class="b" x="612" y="92" width="136" height="28" rx="8"/>
<text class="ts" x="680.0" y="106.0" text-anchor="middle" dominant-baseline="middle">HC-SR04</text>
<rect class="b" x="612" y="126" width="136" height="28" rx="8"/>
<text class="ts" x="680.0" y="140.0" text-anchor="middle" dominant-baseline="middle">增量编码器</text>
<rect class="b" x="612" y="160" width="136" height="28" rx="8"/>
<text class="ts" x="680.0" y="174.0" text-anchor="middle" dominant-baseline="middle">霍尔开关 / 流量计</text>
<rect class="bg" x="20" y="304" width="720" height="40" rx="7"/>
<text class="ts" x="380" y="318" text-anchor="middle" dominant-baseline="middle">电平：3.3 V MCU 读 5 V 器件的输出（HC-SR04 Echo、部分 DHT）要分压或电平转换</text>
<text class="ts" x="380" y="336" text-anchor="middle" dominant-baseline="middle">资源：I2C 同类器件优先共用总线；脉冲类占用定时器通道；模拟类占 ADC 通道</text>
</svg>
<figcaption>图 1：接口选型地图：按接口把传感器分成五列，每列对应不同的 MCU 资源</figcaption>
</figure>

接口决定你要花什么代价：**模拟**要占 ADC 通道并处理噪声（见 [ADC 与 DMA 采样](#/periph/adc-dma)、[传感器接口与保护电路](#/circuit/sensor-interface)）；**I2C** 两根线挂多个器件，但要避免地址冲突（见 [I2C 与 SPI 总线](#/periph/i2c-spi)）；**脉冲 / 计时**类要用定时器输入捕获，不能靠 `delay` 死等。

## 二、温度与湿度

| 器件 | 接口 | 供电 | 精度量级 | 常见坑 |
| --- | --- | --- | --- | --- |
| NTC 热敏电阻（10 kΩ，B≈3950） | 模拟，分压 + ADC | 随分压（3.3 V） | ±0.5～±2 ℃，取决于电阻精度、ADC 与算法 | 两端非线性；自热；B 值要看手册 |
| DS18B20 | 单总线（1-Wire） | 3.0～5.5 V | ±0.5 ℃（约 −10～+85 ℃） | 上电未转换时读到 85 ℃；12 位转换最长约 750 ms；需 4.7 kΩ 上拉 |
| DHT11 / DHT22 | 单线（非标准 1-Wire，40 位 + 和校验） | 约 3～5.5 V | DHT11：±2 ℃、±5 %RH；DHT22：±0.5 ℃、±2 %RH | 采样间隔 DHT11 ≥ 1 s、DHT22 ≥ 2 s，读太快会失败或返回旧值 |
| SHT3x | I2C（地址 0x44 / 0x45） | 约 2.15～5.5 V | ±0.2～0.3 ℃、±2 %RH | 板上热源（MCU、LDO）会让温度偏高；数据字后带 CRC-8（多项式 0x31） |

**NTC 怎么变成温度**：与 Rref 串联分压，中点接 ADC（图 2）。阻值与温度的关系用 B 参数方程近似：

```text
1/T = 1/T0 + (1/B) · ln(R / R0)       T0 = 298.15 K（25 ℃），R0 = 10 kΩ，B = 3950
```

<figure class="fig">
<svg viewBox="0 0 760 342" class="dg" role="img" aria-label="图 2：NTC 热敏电阻分压后进入 ADC 的原理图">
<text class="ts" x="200" y="18" text-anchor="middle" dominant-baseline="middle">VCC = 3.3 V</text>
<line class="l" x1="200" y1="26" x2="200" y2="46"/>
<rect class="b" x="165" y="46" width="70" height="70" rx="8"/>
<text class="ts" x="200.0" y="72.5" text-anchor="middle" dominant-baseline="middle">Rref</text>
<text class="ts" x="200.0" y="89.5" text-anchor="middle" dominant-baseline="middle">10 kΩ</text>
<line class="l" x1="200" y1="116" x2="200" y2="150"/>
<circle class="bf" cx="200" cy="150" r="4"/>
<rect class="b3" x="165" y="160" width="70" height="70" rx="8"/>
<text class="ts" x="200.0" y="186.5" text-anchor="middle" dominant-baseline="middle">NTC</text>
<text class="ts" x="200.0" y="203.5" text-anchor="middle" dominant-baseline="middle">10 kΩ @25℃</text>
<line class="l" x1="200" y1="150" x2="200" y2="160"/>
<line class="l" x1="200" y1="230" x2="200" y2="248"/>
<line class="l" x1="200" y1="248" x2="200" y2="256"/>
<line class="l" x1="189" y1="256" x2="211" y2="256"/>
<line class="l" x1="193" y1="261" x2="207" y2="261"/>
<line class="l" x1="197" y1="266" x2="203" y2="266"/>
<line class="l" x1="200" y1="150" x2="310" y2="150"/>
<line class="l" x1="310" y1="150" x2="310" y2="178"/>
<line class="l" x1="296" y1="178" x2="324" y2="178"/>
<line class="l" x1="296" y1="188" x2="324" y2="188"/>
<line class="l" x1="310" y1="188" x2="310" y2="248"/>
<line class="l" x1="310" y1="248" x2="310" y2="256"/>
<line class="l" x1="299" y1="256" x2="321" y2="256"/>
<line class="l" x1="303" y1="261" x2="317" y2="261"/>
<line class="l" x1="307" y1="266" x2="313" y2="266"/>
<text class="ts" x="340" y="183" text-anchor="start" dominant-baseline="middle">100 nF</text>
<line class="l" x1="200" y1="150" x2="450" y2="150" marker-end="url(#arr)"/>
<text class="ta" x="380" y="138" text-anchor="middle" dominant-baseline="middle">Vout</text>
<rect class="b1" x="450" y="120" width="160" height="60" rx="8"/>
<text class="ts" x="530.0" y="141.5" text-anchor="middle" dominant-baseline="middle">MCU ADC 引脚</text>
<text class="ts" x="530.0" y="158.5" text-anchor="middle" dominant-baseline="middle">12 位，Vref = VCC</text>
<text class="tm" x="450" y="212" text-anchor="start" dominant-baseline="middle">Vout = VCC × Rntc / (Rref + Rntc)</text>
<text class="ts" x="450" y="234" text-anchor="start" dominant-baseline="middle">25℃：Rntc = 10 kΩ → Vout = 1.65 V，ADC ≈ 2048</text>
<text class="ts" x="450" y="254" text-anchor="start" dominant-baseline="middle">温度升高 → Rntc 下降 → Vout 下降</text>
<text class="ts" x="450" y="274" text-anchor="start" dominant-baseline="middle">ADC 参考与分压共用 VCC，电源波动被抵消</text>
<rect class="bg" x="20" y="304" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">Rref 取 NTC 在常用温度区间的阻值，灵敏度最高；C 滤高频噪声并给 ADC 采样电容供电</text>
</svg>
<figcaption>图 2：NTC 分压电路：Rref 与 NTC 串联，中点电压随温度变化并被 ADC 采样</figcaption>
</figure>

NTC 不是线性的，但在 25 ℃ 附近灵敏度很高：dR/dT = −B·R/T² ≈ −3950 × 10000 / 298.15² ≈ −444 Ω/K，按图中分压，3.3 V 供电时中点电压变化约 36.7 mV/K，12 位 ADC 每 ℃ 约 45 个 LSB。更宽的温度范围或更高精度要用三参数的 Steinhart–Hart 方程，或直接查表。

## 三、光与距离

| 器件 | 接口 | 供电 | 精度量级 | 常见坑 |
| --- | --- | --- | --- | --- |
| 光敏电阻 | 模拟，分压 + ADC | 3.3 V / 5 V | 只能看相对亮度 | 响应慢（几十 ms）、个体差异大，不能当照度计 |
| BH1750 | I2C（0x23 / 0x5C） | 2.4～3.6 V（模块常带稳压） | 约 1 lx 分辨率，照度 = 原始值 / 1.2 | 上电要先发上电命令再发测量命令；测量时间约 120～180 ms |
| HC-SR04 | 脉冲：Trig 触发，Echo 回波 | 5 V | 厘米级（约 ±1 cm，以实测为准） | Echo 是 5 V，3.3 V 引脚要分压；两次测量间隔 ≥ 60 ms；温度影响声速 |
| VL53L0X | I2C（默认 0x29） | 约 2.6～3.5 V（模块常带稳压） | 毫米～厘米级，量程约 3 cm～1.2 m | 多个器件默认地址相同，要靠 XSHUT 逐个改地址；强光与深色目标会影响结果 |

**超声波测距**：Trig 给 ≥ 10 µs 高电平，模块发出 8 个 40 kHz 脉冲，Echo 的高电平宽度就是声音往返的时间：

<figure class="fig">
<svg viewBox="0 0 760 354" class="dg" role="img" aria-label="图 3：HC-SR04 超声波测距的触发、发射脉冲与 Echo 回波时序">
<text class="ts" x="380" y="18" text-anchor="middle" dominant-baseline="middle">HC-SR04 一次测距的时序（时间轴不按比例）</text>
<text class="tb" x="10" y="62" text-anchor="start" dominant-baseline="middle">Trig</text>
<text class="tb" x="10" y="140" text-anchor="start" dominant-baseline="middle">超声波</text>
<text class="tb" x="10" y="218" text-anchor="start" dominant-baseline="middle">Echo</text>
<line class="l" x1="80" y1="76" x2="120" y2="76"/>
<line class="l" x1="120" y1="76" x2="120" y2="48"/>
<line class="l" x1="120" y1="48" x2="150" y2="48"/>
<line class="l" x1="150" y1="48" x2="150" y2="76"/>
<line class="l" x1="150" y1="76" x2="720" y2="76"/>
<text class="ts" x="135" y="36" text-anchor="middle" dominant-baseline="middle">≥ 10 µs 高电平</text>
<line class="l" x1="80" y1="154" x2="160" y2="154"/>
<line class="l" x1="160" y1="154" x2="160" y2="126"/>
<line class="l" x1="160" y1="126" x2="170" y2="126"/>
<line class="l" x1="170" y1="126" x2="170" y2="154"/>
<line class="l" x1="170" y1="154" x2="180" y2="154"/>
<line class="l" x1="180" y1="154" x2="180" y2="126"/>
<line class="l" x1="180" y1="126" x2="190" y2="126"/>
<line class="l" x1="190" y1="126" x2="190" y2="154"/>
<line class="l" x1="190" y1="154" x2="200" y2="154"/>
<line class="l" x1="200" y1="154" x2="200" y2="126"/>
<line class="l" x1="200" y1="126" x2="210" y2="126"/>
<line class="l" x1="210" y1="126" x2="210" y2="154"/>
<line class="l" x1="210" y1="154" x2="220" y2="154"/>
<line class="l" x1="220" y1="154" x2="220" y2="126"/>
<line class="l" x1="220" y1="126" x2="230" y2="126"/>
<line class="l" x1="230" y1="126" x2="230" y2="154"/>
<line class="l" x1="230" y1="154" x2="240" y2="154"/>
<line class="l" x1="240" y1="154" x2="240" y2="126"/>
<line class="l" x1="240" y1="126" x2="250" y2="126"/>
<line class="l" x1="250" y1="126" x2="250" y2="154"/>
<line class="l" x1="250" y1="154" x2="260" y2="154"/>
<line class="l" x1="260" y1="154" x2="260" y2="126"/>
<line class="l" x1="260" y1="126" x2="270" y2="126"/>
<line class="l" x1="270" y1="126" x2="270" y2="154"/>
<line class="l" x1="270" y1="154" x2="280" y2="154"/>
<line class="l" x1="280" y1="154" x2="280" y2="126"/>
<line class="l" x1="280" y1="126" x2="290" y2="126"/>
<line class="l" x1="290" y1="126" x2="290" y2="154"/>
<line class="l" x1="290" y1="154" x2="300" y2="154"/>
<line class="l" x1="300" y1="154" x2="300" y2="126"/>
<line class="l" x1="300" y1="126" x2="310" y2="126"/>
<line class="l" x1="310" y1="126" x2="310" y2="154"/>
<line class="l" x1="310" y1="154" x2="320" y2="154"/>
<line class="l" x1="320" y1="154" x2="720" y2="154"/>
<text class="ts" x="240" y="172" text-anchor="middle" dominant-baseline="middle">8 个 40 kHz 脉冲</text>
<line class="l" x1="80" y1="232" x2="320" y2="232"/>
<line class="la" x1="320" y1="232" x2="320" y2="204"/>
<line class="la" x1="320" y1="204" x2="620" y2="204"/>
<line class="la" x1="620" y1="204" x2="620" y2="232"/>
<line class="l" x1="620" y1="232" x2="720" y2="232"/>
<line class="ld" x1="320" y1="190" x2="620" y2="190"/>
<line class="la" x1="320" y1="244" x2="620" y2="244"/>
<line class="la" x1="320" y1="238" x2="320" y2="250"/>
<line class="la" x1="620" y1="238" x2="620" y2="250"/>
<text class="ta" x="470" y="262" text-anchor="middle" dominant-baseline="middle">t = 回波往返时间</text>
<line class="ld" x1="320" y1="100" x2="320" y2="200"/>
<text class="ts" x="326" y="100" text-anchor="start" dominant-baseline="middle">发射结束，Echo 拉高</text>
<line class="ld" x1="620" y1="100" x2="620" y2="200"/>
<text class="ts" x="626" y="100" text-anchor="start" dominant-baseline="middle">收到回波，Echo 拉低</text>
<rect class="bg" x="20" y="284" width="720" height="56" rx="7"/>
<text class="ts" x="380" y="300" text-anchor="middle" dominant-baseline="middle">距离 d = t × 340 m/s ÷ 2（除以 2：声音去了又回来）</text>
<text class="ts" x="380" y="320" text-anchor="middle" dominant-baseline="middle">d = 1 m → t = 2 × 1 / 340 = 5.88 ms；量程 2 cm ~ 4 m 对应 t ≈ 0.12 ~ 23.5 ms</text>
</svg>
<figcaption>图 3：超声波测距：Trig 触发后模块发出 8 个 40 kHz 脉冲，Echo 高电平宽度就是往返时间</figcaption>
</figure>

d = t × v / 2，v 取 340 m/s。d = 1 m 时 t = 2 × 1 / 340 ≈ 5.88 ms；量程 2 cm～4 m 对应 0.12～23.5 ms。声速随温度变化，v ≈ 331.4 + 0.6 × 温度（℃）m/s：30 ℃ 时约 349 m/s，仍按 340 算会偏小约 2.6 %，1 m 处差 2.6 cm。测 t 要用定时器输入捕获（上升沿记一次、下降沿记一次），不要在主循环里 `while` 数微秒。

## 四、运动与压力

**MPU6050**（加速度计 + 陀螺仪）：I2C 地址 0x68（AD0 接地）或 0x69，原始值 16 位有符号数，从寄存器 0x3B 起连续 14 字节依次是加速度 XYZ、温度、陀螺 XYZ。上电后处于**睡眠模式**，要往 PWR_MGMT_1（0x6B）写 0 唤醒；WHO_AM_I（0x75）读回 0x68 可确认通信正常。

| 量程 | 灵敏度（LSB） | 换算示例 |
| --- | --- | --- |
| 加速度 ±2 g / ±4 g / ±8 g / ±16 g | 16384 / 8192 / 4096 / 2048 每 g | 量程 ±2 g，原始值 16384 即 1 g |
| 陀螺 ±250 / ±500 / ±1000 / ±2000 °/s | 131 / 65.5 / 32.8 / 16.4 每 °/s | 量程 ±250 °/s，原始值 1310 即 10 °/s |

**BMP280**（气压 + 温度）：I2C（0x76 / 0x77）或 SPI，供电约 1.71～3.6 V，绝对精度约 ±1 hPa。读出的是原始值，要用芯片内保存的校准参数按手册公式补偿（ID 寄存器 0xD0 读回 0x58）。海拔近似 h = 44330 × (1 − (p / p0)^(1/5.255)) m，近地面 1 hPa 约对应 8 m。注意区分 BME280（ID 0x60，多了湿度）。

## 五、气体、电流电压、霍尔与编码器

| 器件 | 接口 | 供电 | 精度量级 | 常见坑 |
| --- | --- | --- | --- | --- |
| MQ 系列气体 | 模拟（AO）/ 比较器（DO） | 加热丝 5 V，电流约百 mA 量级 | 只能做相对判断，不能当标定过的 ppm 表 | 要预热（首次长时间老化，之后每次上电数十秒到数分钟）；选择性差；需在洁净空气中标定 R0 |
| INA219 | I2C（0x40 起，A0/A1 改地址） | 3～5.5 V，可测总线电压 0～26 V | 约 1 % 量级 | 分流电阻功耗 P = I²R（0.1 Ω、3.2 A 时约 1 W）；要设置校准寄存器才能直接读电流 |
| 霍尔电流传感器（如 ACS712 5 A 档） | 模拟 | 5 V | 约 1～3 % | 零电流输出约 VCC / 2，灵敏度 185 mV/A；输出可达 5 V，接 3.3 V ADC 要分压 |
| 线性 / 开关霍尔 | 模拟 / 数字（开漏） | 3.3～5 V | 看应用 | 开关型输出开漏要加上拉；磁铁方向（极性）装反不工作 |
| 增量编码器 | A/B 正交脉冲 | 3.3～5 V | 600 线 × 4 = 2400 计数 / 圈 | 机械式有抖动要滤波；高转速别用 GPIO 中断数脉冲 |
| 磁编码器（如 AS5600） | I2C（0x36）/ 模拟 | 3.3 V 或 5 V | 12 位 = 4096 步 / 圈，约 0.088° | 磁铁与芯片的距离、对中影响线性度 |

**电流检测**有两种思路：低边或高边串一个小阻值**分流电阻**，测其压降（INA219 内部带放大与 ADC）；或用霍尔传感器隔离测量。分流电阻要在“压降够大、读得准”和“功耗不要太大”之间折中，布线时用开尔文（四线）接法避免走线电阻混进去。

## 六、接口、电压与 MCU 资源怎么匹配

| 接口 | 占用 MCU 资源 | 速率 | 选型提示 |
| --- | --- | --- | --- |
| 模拟 | 1 个 ADC 通道 | 取决于采样 | 通道数有限；注意参考电压和输入范围（3.3 V） |
| 单总线 | 1 个 GPIO + 上拉 | 低速（~16 kbit/s 级） | 时序严格，读取时关中断或用定时器 |
| I2C | 2 个 GPIO（外设 I2C） | 100 k / 400 kHz | 一条总线挂多个器件；避免地址冲突 |
| SPI | 3 + N 个 GPIO | 数 MHz～数十 MHz | 高速、器件少时优先 |
| 脉冲 / 编码 | 定时器通道 | 取决于信号 | 输入捕获 / 编码器模式，别用软件计数 |

电平匹配三条：**5 V 器件输出接 3.3 V MCU** 时（HC-SR04 的 Echo、部分 DHT 模块）用分压（如 1 kΩ + 2 kΩ，5 V × 2/3 ≈ 3.3 V）或电平转换芯片；STM32 标注 FT 的引脚可耐 5 V，但引脚处于**模拟模式时不耐压**；I2C 总线上拉到 MCU 的 3.3 V，不要拉到 5 V。

## 例子：把 ADC 读数换算成温度

电路如图 2：Rref = 10 kΩ 在上，10 kΩ NTC 在下，3.3 V 供电，12 位 ADC 以 3.3 V 为参考。某次读到 `adc = 1800`：

```text
x = 1800 / 4095 = 0.4396
Rntc = Rref × x / (1 - x) = 10000 × 0.4396 / 0.5604 = 7843 Ω
1/T = 1/298.15 + ln(7843 / 10000) / 3950 = 0.0033540 - 0.0000615 = 0.0032925
T = 303.7 K → 30.6 ℃
```

```c
#include <math.h>
float ntc_temp_c(uint16_t adc) {                   // 12 位 ADC，NTC 在下臂
    if (adc < 20 || adc > 4075) return NAN;        // 接近 0 / 4095：开路或短路，判故障
    float r = 10000.0f * adc / (4095.0f - adc);    // Rntc = Rref·x/(1-x)
    float t = 1.0f / (1.0f / 298.15f + logf(r / 10000.0f) / 3950.0f);
    return t - 273.15f;
}
```

验证：把 NTC 换成一个 10 kΩ 固定电阻，`adc` 应约为 2048，输出约 25 ℃；用手捏住 NTC，读数应逐渐上升。自热方面，NTC 上电流约 3.3 V / 20 kΩ = 165 µA，功耗约 0.27 mW，对一般 NTC 只引起零点几 ℃ 的偏差；若采样很密，可以只在采样瞬间给分压上电。

## 深化：互补滤波——用加速度修正陀螺的漂移

陀螺积分得到角度，短时间很准，但零偏会让角度越积越偏；加速度计测重力方向，长期不漂，但振动时噪声很大。互补滤波把两者按频率分工：

```c
// angle：当前倾角(°)；gyro：陀螺角速度(°/s)；acc_angle：由加速度算出的倾角(°)
angle = 0.98f * (angle + gyro * dt) + 0.02f * acc_angle;     // dt = 采样周期(s)
// acc_angle 例：atan2f(ay, az) * 57.2958f（绕 X 轴的倾角）
```

时间常数 τ = α·dt / (1 − α)：dt = 10 ms、α = 0.98 时，τ = 0.98 × 0.01 / 0.02 = 0.49 s，意思是约 0.5 s 以内相信陀螺，更长的时间尺度逐渐被加速度“拉回”。α 越大越平滑但修正越慢。局限：绕重力轴的偏航角（yaw）加速度计看不见，需要磁力计；剧烈机动时加速度含运动加速度，会让 acc_angle 失真。

## 延伸阅读

- [传感器数据处理：滤波、标定与定点运算](#/periph/sensor-filter)：采样之后怎么滤波、标定

## 常见坑

1. DS18B20 读到恰好 85 ℃：那是上电默认值，说明还没转换完就读了
2. 3.3 V MCU 直接接 HC-SR04 的 5 V Echo 输出
3. MPU6050 读出全 0：忘了往 0x6B 写 0 唤醒
4. MQ 传感器没预热就读数，数值一直在漂
5. NTC 的 B 值乱填，或 Rref 与 NTC 阻值差太多，灵敏度掉一个数量级
6. 多个 VL53L0X 同时上电，地址冲突，一个都读不到

## 自测题

> [!QUESTION] HC-SR04 的 Echo 高电平宽度是 11.76 ms，距离是多少？
> d = t × v / 2 = 0.01176 s × 340 m/s / 2 ≈ 2.0 m。除以 2 是因为这个时间是声音去和回的总和。

> [!QUESTION] 为什么读到的 DS18B20 温度总是 85 ℃？
> 85 ℃ 是 DS18B20 暂存器的上电复位值。启动转换后要等转换完成（12 位最长约 750 ms）再读，或者电源 / 上拉不良导致转换根本没开始。

> [!QUESTION] MPU6050 量程设为 ±4 g，读到加速度原始值 4096，是多少 g？
> ±4 g 档灵敏度为 8192 LSB/g，4096 / 8192 = 0.5 g。

> [!QUESTION] 10 kΩ NTC 与 10 kΩ 固定电阻分压，ADC（12 位）读到 2048 表示几度？
> 中点电压是 VCC 的一半，说明 Rntc = Rref = 10 kΩ，即 25 ℃ 附近（B 值方程中 R = R0 时 T = T0 = 25 ℃）。

> [!QUESTION] 互补滤波 α = 0.98、dt = 20 ms，时间常数是多少？
> τ = α·dt / (1 − α) = 0.98 × 0.02 / 0.02 = 0.98 s，约 1 s。
