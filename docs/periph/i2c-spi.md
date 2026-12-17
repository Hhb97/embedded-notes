---
level: 进阶
tags: [STM32, I2C, SPI, 总线, 上拉电阻]
summary: STM32 硬件 I2C 与 SPI：地址与应答、时钟极性与相位、上拉电阻计算，以及总线锁死时的恢复方法。
---

# I2C 与 SPI 总线

> [!ABSTRACT] 一句话版本
> - I2C 两线、多从机按地址寻址、有应答；SPI 四线、靠 CS 选中、无应答但速度更高。
> - I2C 是开漏总线，上拉电阻由总线电容和速率共同决定，不能随便焊一个。
> - SPI 的 CPOL/CPHA 必须与从机一致，否则数据看似有波形但解不出来。

## 一、I2C 的地址与应答

7 位地址常以 8 位形式写入（最低位为读写方向）。同一总线上地址不能冲突；地址冲突时用地址引脚或 I2C 多路复用器。

每次传输 8 位后，接收方在第 9 个时钟拉低 SDA 作为 ACK。没有 ACK 时：

- 从机未上电或地址写错；
- 总线被占用；
- SDA/SCL 接反或没共地。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：I2C 的四个关键约束，上拉电阻与总线电容直接决定速率上限">
<text class="ts" x="380" y="24" text-anchor="middle">I2C 省线，SPI 省事</text>
<rect class="b1" x="25" y="66" width="150" height="48" rx="9"/>
<rect class="b2" x="210" y="66" width="150" height="48" rx="9"/>
<rect class="b3" x="395" y="66" width="150" height="48" rx="9"/>
<rect class="b5" x="580" y="66" width="155" height="48" rx="9"/>
<line class="l" x1="175" y1="90" x2="210" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="360" y1="90" x2="395" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="545" y1="90" x2="580" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="100" y="81" text-anchor="middle" dominant-baseline="middle">I2C</text>
<text class="ts" x="100" y="100" text-anchor="middle" dominant-baseline="middle">SDA + SCL</text>
<text class="ts" x="285" y="81" text-anchor="middle" dominant-baseline="middle">地址寻址</text>
<text class="ts" x="285" y="100" text-anchor="middle" dominant-baseline="middle">7 位地址 + ACK</text>
<text class="ts" x="470" y="81" text-anchor="middle" dominant-baseline="middle">上拉电阻</text>
<text class="ts" x="470" y="100" text-anchor="middle" dominant-baseline="middle">2.2k / 4.7k</text>
<text class="ts" x="657" y="81" text-anchor="middle" dominant-baseline="middle">速率</text>
<text class="ts" x="657" y="100" text-anchor="middle" dominant-baseline="middle">100k / 400k</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">I2C 看 ACK 与上拉 · SPI 看 CPOL/CPHA 与 CS</text>
</svg>
<figcaption>图 1：I2C 的四个关键约束，上拉电阻与总线电容直接决定速率上限</figcaption>
</figure>

## 二、上拉电阻怎么估

上拉电阻太小：电流大、功耗高；太大：上升沿太慢，高速时读取错误。

经验范围：100 kHz 常用 4.7 kΩ，400 kHz 常用 2.2 kΩ；总线电容大时要减小电阻或降低速率。

> [!NOTE] 线长是敌人
> I2C 适合板内短距离。跨板、长线优先改用 UART、CAN 或加总线缓冲器。

## 三、SPI 的四种模式

| 模式 | CPOL | CPHA | 采样边沿 |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 上升沿 |
| 1 | 0 | 1 | 下降沿 |
| 2 | 1 | 0 | 下降沿 |
| 3 | 1 | 1 | 上升沿 |

从机 datasheet 会标明模式。用逻辑分析仪看 SCK 空闲电平和采样边沿，能快速确认。

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：CPOL 与 CPHA 组合出的四种 SPI 模式">
<text class="th" x="380" y="30" text-anchor="middle">CPOL 定空闲电平，CPHA 定采第几个沿</text>
<text class="ts" x="40" y="84" dominant-baseline="middle">模式 0</text>
<text class="ts" x="130" y="84" dominant-baseline="middle">CPOL=0</text>
<line class="l" x1="210" y1="96" x2="240" y2="96"/>
<line class="l" x1="240" y1="96" x2="240" y2="66"/>
<line class="l" x1="240" y1="66" x2="280" y2="66"/>
<line class="l" x1="280" y1="66" x2="280" y2="96"/>
<line class="l" x1="280" y1="96" x2="320" y2="96"/>
<line class="l" x1="320" y1="96" x2="320" y2="66"/>
<line class="l" x1="320" y1="66" x2="360" y2="66"/>
<line class="l" x1="360" y1="66" x2="360" y2="96"/>
<line class="l" x1="360" y1="96" x2="400" y2="96"/>
<circle class="bf" cx="240" cy="81" r="4"/>
<circle class="bf" cx="320" cy="81" r="4"/>
<text class="ta" x="420" y="84" dominant-baseline="middle">空闲低，第一个（上升）沿采样</text>
<text class="ts" x="40" y="154" dominant-baseline="middle">模式 1</text>
<text class="ts" x="130" y="154" dominant-baseline="middle">CPOL=0</text>
<line class="l" x1="210" y1="166" x2="240" y2="166"/>
<line class="l" x1="240" y1="166" x2="240" y2="136"/>
<line class="l" x1="240" y1="136" x2="280" y2="136"/>
<line class="l" x1="280" y1="136" x2="280" y2="166"/>
<line class="l" x1="280" y1="166" x2="320" y2="166"/>
<line class="l" x1="320" y1="166" x2="320" y2="136"/>
<line class="l" x1="320" y1="136" x2="360" y2="136"/>
<line class="l" x1="360" y1="136" x2="360" y2="166"/>
<line class="l" x1="360" y1="166" x2="400" y2="166"/>
<circle class="bf" cx="280" cy="151" r="4"/>
<circle class="bf" cx="360" cy="151" r="4"/>
<text class="ta" x="420" y="154" dominant-baseline="middle">空闲低，第二个（下降）沿采样</text>
<text class="ts" x="40" y="224" dominant-baseline="middle">模式 2</text>
<text class="ts" x="130" y="224" dominant-baseline="middle">CPOL=1</text>
<line class="l" x1="210" y1="206" x2="240" y2="206"/>
<line class="l" x1="240" y1="206" x2="240" y2="236"/>
<line class="l" x1="240" y1="236" x2="280" y2="236"/>
<line class="l" x1="280" y1="236" x2="280" y2="206"/>
<line class="l" x1="280" y1="206" x2="320" y2="206"/>
<line class="l" x1="320" y1="206" x2="320" y2="236"/>
<line class="l" x1="320" y1="236" x2="360" y2="236"/>
<line class="l" x1="360" y1="236" x2="360" y2="206"/>
<line class="l" x1="360" y1="206" x2="400" y2="206"/>
<circle class="bf" cx="240" cy="221" r="4"/>
<circle class="bf" cx="320" cy="221" r="4"/>
<text class="ta" x="420" y="224" dominant-baseline="middle">空闲高，第一个（下降）沿采样</text>
<text class="ts" x="40" y="294" dominant-baseline="middle">模式 3</text>
<text class="ts" x="130" y="294" dominant-baseline="middle">CPOL=1</text>
<line class="l" x1="210" y1="276" x2="240" y2="276"/>
<line class="l" x1="240" y1="276" x2="240" y2="306"/>
<line class="l" x1="240" y1="306" x2="280" y2="306"/>
<line class="l" x1="280" y1="306" x2="280" y2="276"/>
<line class="l" x1="280" y1="276" x2="320" y2="276"/>
<line class="l" x1="320" y1="276" x2="320" y2="306"/>
<line class="l" x1="320" y1="306" x2="360" y2="306"/>
<line class="l" x1="360" y1="306" x2="360" y2="276"/>
<line class="l" x1="360" y1="276" x2="400" y2="276"/>
<circle class="bf" cx="280" cy="291" r="4"/>
<circle class="bf" cx="360" cy="291" r="4"/>
<text class="ta" x="420" y="294" dominant-baseline="middle">空闲高，第二个（上升）沿采样</text>
</svg>
<figcaption>图 2：实心点是采样时刻。接错模式的典型现象是数据整体错一位，或读回来全是 0x00 / 0xFF</figcaption>
</figure>

两个参数各管一件事，分开记就不会混：

- **CPOL** 决定 SCK **空闲时**停在高还是低。逻辑分析仪上一看便知——片选拉低之后、第一个脉冲之前，SCK 是什么电平。
- **CPHA** 决定在**第几个边沿**采样。CPHA=0 采第一个沿，CPHA=1 采第二个沿。

「第一个沿」在 CPOL=0 时是上升沿、CPOL=1 时是下降沿，这就是为什么模式 0 和模式 3 都在上升沿采样，而两者空闲电平相反。**别背那张边沿表，记住上面两句就够了。**

模式接错的现象很好认：

| 现象 | 多半是 |
| --- | --- |
| 数据整体错一位（0x55 读成 0xAA） | CPHA 错了，采样差半个时钟 |
| 读回来全是 0x00 或 0xFF | CPOL 错，或 CS 没拉低、MISO 没接 |
| 低速能读、提速就错 | 模式是对的，问题在走线太长或边沿太软 |

> [!TIP] 不确定就四种都试一遍
> SPI 一共只有四种模式。写个循环把 0~3 轮一遍、每次读一下器件 ID，比反复核对手册时序图快得多，读到正确 ID 的那个就是对的。

## 四、总线锁死与恢复

I2C 从机在传输中途复位，可能把 SDA 一直拉低，总线锁死。恢复步骤：

1. 先释放 SDA/SCL（改为输入或开漏高）；
2. 手动产生 9 个 SCL 脉冲，让从机完成剩余时钟；
3. 发停止条件；
4. 重新初始化外设。

软件复位 I2C 外设本身不够，因为总线电平由从机控制。

## 例子：读一块 EEPROM 的 ID 寄存器

软件模拟 I2C 或 HAL 均可，流程一致：

```text
1. 起始条件
2. 发地址 0xA0（写）→ 等 ACK
3. 发寄存器地址 0x00 → 等 ACK
4. 重复起始条件
5. 发地址 0xA1（读）→ 等 ACK
6. 读 1 字节 → 发 NACK → 停止
```

如果没有 ACK：先用逻辑分析仪看 SDA/SCL 是否有波形，再查地址是否是 7 位左移后的 8 位形式；总线一直为低则要按锁死恢复流程处理。

## 深化：SPI 没有应答机制

- SPI 从机不会告诉主机“收到没有”，要通过回读寄存器或状态引脚确认。
- 多从机时 CS 必须互斥，两个从机同时驱动 MISO 会损坏输出级。
- DMA + SPI 时片选要手动控制，硬件 NSS 在复杂场景下不够灵活。

> [!TIP] ACK 是 I2C 的健康检查
> 没有任何从机 ACK 时，先查地址和电源，再查上拉和接线。

## 进阶：时钟拉伸、SMBus 与信号完整性

I2C 的时钟拉伸会让主机“等待”，软件超时时间要包含从机最坏情况（如 EEPROM 页写入 5 ms）。写 EEPROM 后立刻读，常因为从机仍在内部写周期而不 ACK，正确做法是轮询 ACK 或固定延时。

SPI 高速时（>10 MHz）要按传输线处理：

- 串 22～100 Ω 源端电阻抑制反射；
- SCK 与 MOSI/MISO 走线长度接近；
- 片选建立/保持时间留足余量。

DMA + SPI 时，不要只靠 DMA 完成中断判断从机是否真的处理完；某些器件还需要查询状态寄存器。

## 延伸阅读

- [SPI NOR Flash 驱动：命令、擦写与磨损均衡](#/periph/spi-flash)：W25Q 的命令序列、先擦后写与日志式存储

## 常见坑

1. I2C 没有上拉电阻
2. 地址写成 8 位却当成 7 位
3. SPI 模式与从机不匹配
4. I2C 跨长距离仍用 400 kHz
5. 多个 SPI 从机同时拉低 CS

## 自测题

> [!QUESTION] I2C 为什么需要上拉电阻？
> SDA/SCL 是开漏结构，只能主动拉低；高电平靠上拉电阻产生，阻值由总线电容和速率决定。

> [!QUESTION] I2C 地址冲突怎么办？
> 用从机地址引脚改地址、使用 I2C 多路复用器，或把冲突设备分到不同总线。

> [!QUESTION] SPI 的 CPOL 和 CPHA 分别决定什么？
> CPOL 决定时钟空闲电平，CPHA 决定在哪个边沿采样；必须与从机 datasheet 一致。

> [!QUESTION] I2C 总线锁死如何恢复？
> 释放总线后手动产生 9 个 SCL 脉冲让从机完成传输，再发停止条件并重新初始化外设。
