---
level: 基础
tags: [51, 最小系统, 晶振, 复位, 去耦, EA]
summary: 51 最小系统的完整电路图：晶振负载电容、上电复位、EA 配置与去耦电容的取值依据。
---

# 51 最小系统电路图

> [!ABSTRACT] 一句话版本
> - 最小系统 = 电源 + 晶振 + 复位 + 芯片配置，少一项就可能“烧进去但不跑”。
> - 11.0592 MHz 晶振能整除常见串口波特率，是 51 项目的常用选择。
> - 复位 RC 与去耦电容的位置比数值更关键：越靠近芯片越好。

## 一、完整电路

下面是一张可以直接照着画的最小系统。四个部分各自独立，排查时也能逐块验证：

<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 1：51 最小系统：晶振、复位、EA 与去耦">
<text class="ts" x="380" y="22" text-anchor="middle">电从左上角进来，经芯片右上角回地</text>
<rect class="c-ic" x="300" y="60" width="160" height="140" rx="8"/>
<text class="c-title" x="380" y="82" text-anchor="middle">STC89C52</text>
<line class="c-w" x1="280" y1="104" x2="300" y2="104"/>
<text class="c-val" x="308" y="108" text-anchor="start">XTAL1</text>
<line class="c-w" x1="280" y1="124" x2="300" y2="124"/>
<text class="c-val" x="308" y="128" text-anchor="start">XTAL2</text>
<line class="c-w" x1="280" y1="144" x2="300" y2="144"/>
<text class="c-val" x="308" y="148" text-anchor="start">RST</text>
<line class="c-w" x1="280" y1="164" x2="300" y2="164"/>
<text class="c-val" x="308" y="168" text-anchor="start">EA</text>
<line class="c-w" x1="460" y1="184" x2="480" y2="184"/>
<text class="c-val" x="452" y="188" text-anchor="end">VCC</text>
<line class="c-w" x1="460" y1="204" x2="480" y2="204"/>
<text class="c-val" x="452" y="208" text-anchor="end">GND</text>
<line class="c-w" x1="560" y1="104" x2="560" y2="88"/>
<text class="c-val" x="560" y="84" text-anchor="middle">VCC 5V</text>
<line class="c-w" x1="540" y1="104" x2="560" y2="104"/>
<line class="c-w" x1="560" y1="164" x2="560" y2="176"/>
<line class="c-w" x1="549" y1="176" x2="571" y2="176"/>
<line class="c-w" x1="553" y1="181" x2="567" y2="181"/>
<line class="c-w" x1="557" y1="186" x2="563" y2="186"/>
<line class="c-w" x1="540" y1="164" x2="560" y2="164"/>
<line class="c-w" x1="560" y1="104" x2="560" y2="128"/>
<line class="c-w" x1="560" y1="140" x2="560" y2="164"/>
<line class="c-w" x1="548" y1="128" x2="572" y2="128"/>
<line class="c-w" x1="548" y1="140" x2="572" y2="140"/>
<text class="c-val" x="586" y="134" text-anchor="start">C3 100 nF</text>
<line class="c-w" x1="90" y1="104" x2="169" y2="104"/>
<line class="c-w" x1="201" y1="104" x2="280" y2="104"/>
<line class="c-w" x1="169" y1="94" x2="169" y2="114"/>
<line class="c-w" x1="201" y1="94" x2="201" y2="114"/>
<rect class="c-sym" x="169" y="95" width="32" height="18" rx="3"/>
<text class="c-val" x="185" y="82" text-anchor="middle">Y1 11.0592 MHz</text>
<line class="c-w" x1="280" y1="104" x2="300" y2="104"/>
<line class="c-w" x1="90" y1="104" x2="90" y2="128"/>
<line class="c-w" x1="90" y1="140" x2="90" y2="164"/>
<line class="c-w" x1="78" y1="128" x2="102" y2="128"/>
<line class="c-w" x1="78" y1="140" x2="102" y2="140"/>
<text class="c-val" x="116" y="134" text-anchor="start">C1 20 pF</text>
<line class="c-w" x1="280" y1="104" x2="280" y2="128"/>
<line class="c-w" x1="280" y1="140" x2="280" y2="164"/>
<line class="c-w" x1="268" y1="128" x2="292" y2="128"/>
<line class="c-w" x1="268" y1="140" x2="292" y2="140"/>
<line class="c-w" x1="90" y1="164" x2="90" y2="176"/>
<line class="c-w" x1="79" y1="176" x2="101" y2="176"/>
<line class="c-w" x1="83" y1="181" x2="97" y2="181"/>
<line class="c-w" x1="87" y1="186" x2="93" y2="186"/>
<line class="c-w" x1="280" y1="164" x2="280" y2="176"/>
<line class="c-w" x1="269" y1="176" x2="291" y2="176"/>
<line class="c-w" x1="273" y1="181" x2="287" y2="181"/>
<line class="c-w" x1="277" y1="186" x2="283" y2="186"/>
<line class="c-w" x1="280" y1="104" x2="280" y2="124"/>
<line class="c-w" x1="200" y1="140" x2="200" y2="152"/>
<line class="c-w" x1="200" y1="176" x2="200" y2="188"/>
<path class="c-sym" d="M 194 152 L 206 155 L 194 158 L 206 161 L 194 164 L 206 167 L 194 170 L 206 173 L 194 176"/>
<line class="c-w" x1="200" y1="188" x2="200" y2="202"/>
<line class="c-w" x1="200" y1="214" x2="200" y2="228"/>
<line class="c-w" x1="188" y1="202" x2="212" y2="202"/>
<line class="c-w" x1="188" y1="214" x2="212" y2="214"/>
<text class="c-val" x="226" y="208" text-anchor="start">C4 10 uF</text>
<line class="c-w" x1="200" y1="228" x2="200" y2="240"/>
<line class="c-w" x1="189" y1="240" x2="211" y2="240"/>
<line class="c-w" x1="193" y1="245" x2="207" y2="245"/>
<line class="c-w" x1="197" y1="250" x2="203" y2="250"/>
<line class="c-w" x1="200" y1="140" x2="300" y2="140"/>
<line class="c-w" x1="560" y1="188" x2="560" y2="172"/>
<text class="c-val" x="560" y="168" text-anchor="middle">VCC</text>
<line class="c-w" x1="540" y1="188" x2="560" y2="188"/>
<text class="c-val" x="200" y="170" text-anchor="middle">R1 10 kΩ</text>
<text class="ts" x="380" y="248" text-anchor="middle">EA 接高 · C1/C2 各 20 pF · 复位 RC = 100 ms</text>
</svg>
<figcaption>图 1：51 最小系统：晶振、复位、EA 与去耦</figcaption>
</figure>

- **晶振**：11.0592 MHz，两颗 20 pF 负载电容接地；
- **复位**：10 kΩ + 10 μF，上电瞬间 RST 保持高电平；
- **EA**：接 VCC，使用内部程序存储器；
- **去耦**：100 nF 紧贴 VCC/GND 引脚。

## 二、晶振负载电容怎么取

晶振标称的负载电容 CL（常见 12～20 pF）由两颗外接电容串联决定：

```text
CL = (C1 × C2) / (C1 + C2) + Cstray
两颗 20 pF 串联约 10 pF，加上杂散电容约 12～15 pF
```

负载电容偏大，振荡频率略低且起振慢；偏小则频率略高。串口波特率严格时才需要细调。

## 三、复位时间够不够

复位时间近似 `t ≈ R × C = 10 kΩ × 10 μF = 100 ms`，远大于晶振起振时间。

如果复位电容太小，晶振还没稳定就结束复位，程序会从不确定状态开始，表现为“有时能跑有时不能”。

## 四、上电检查顺序

1. 量 VCC 是否为 5 V（或所用芯片的要求值）；
2. 量 RST：上电瞬间为高，几十毫秒后回到低；
3. 用示波器看 XTAL 引脚是否有正弦/方波；
4. 确认 EA 电平；
5. 最后才怀疑程序。

## 例子：用示波器验证复位时序

通道 1 接 RST，通道 2 接 XTAL1，触发条件设为 RST 上升沿：

```text
预期现象：
- RST 上电后保持高约 100 ms，然后缓慢降到低
- XTAL1 在复位结束前已经开始振荡
```

若 RST 还没回到低电平程序就开始跑，或晶振比复位晚稳定，就是复位参数不合适。把 C4 从 10 μF 换成 22 μF 再测一次，通常能解决「冷启动偶尔失败」。

## 深化：去耦电容不是可选项

- 数字电路翻转瞬间需要大电流，去耦电容提供本地电荷池，避免电源跌落。
- 100 nF 要贴近芯片电源脚，走线越短越好；大电容（10 μF）负责低频。
- 多块板子调试时，先用示波器看电源纹波，再怀疑软件逻辑。

> [!TIP] 先确认电源再打断点
> 超过一半的“程序不跑”源于电源、复位或晶振，而不是代码。

## 进阶：电源完整性与复位芯片

数字电路翻转会在电源上产生毛刺。去耦电容的布局比容值更重要：电容到 VCC/GND 引脚的回路面积要最小，过孔要就近打在地平面。

对可靠性要求高的场合，用专用复位芯片替代 RC：

- 电压低于阈值时可靠复位，避免“欠压运行”；
- 复位脉冲宽度确定，不受电容漏电流影响；
- 部分型号带手动复位与看门狗输入。

RC 复位的电容会随温度与时间老化，十年后时间常数可能明显变化；复位芯片不会。

## 常见坑

1. EA 引脚悬空
2. 晶振负载电容缺失
3. 去耦电容离芯片太远
4. 复位电容取值过小
5. TX/RX 没共地却怀疑芯片损坏

## 自测题


> [!QUESTION] 51 最小系统四个必要部分是什么？
> 电源与去耦、晶振与负载电容、复位电路、EA 配置与芯片。

> [!QUESTION] 11.0592 MHz 晶振为什么常用？
> 它能较精确地分频出常见串口波特率，减少通信误码。

> [!QUESTION] 10 kΩ 与 10 μF 的复位时间约是多少？
> 约 100 ms，远大于晶振起振时间，能保证可靠复位。

> [!QUESTION] 去耦电容为什么要贴近电源引脚？
> 走线电感会降低高频去耦效果；贴近引脚才能有效抑制芯片翻转时的电源跌落。
