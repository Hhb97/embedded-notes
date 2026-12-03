---
level: 进阶
tags: [STM32, Flash, EEPROM, 存储, 磨损均衡]
summary: 片上 Flash、外部 EEPROM 与 FRAM 的取舍：写入粒度、擦除寿命、掉电一致性与参数存储的最小可靠方案。
---

# Flash、EEPROM 与数据存储

> [!ABSTRACT] 一句话版本
> - Flash 按页/扇区擦除，写前必须擦；EEPROM 可按字节改写，适合频繁小数据。
> - Flash 有擦写次数限制，参数存储要做磨损均衡与双备份。
> - 掉电一致性靠「标记 + 校验 + 两区交替」，不能只写一个结构体就以为安全。

## 一、三种存储怎么选

| 介质 | 写入粒度 | 特点 | 适合 |
| --- | --- | --- | --- |
| 片上 Flash | 页/扇区 | 容量大、需整页擦 | 固件、日志、冷数据 |
| 外部 EEPROM | 字节 | 改写方便、寿命较高 | 配置参数、校准值 |
| FRAM | 字节 | 写入快、几乎无限寿命 | 高频记录、掉电敏感数据 |

> [!WARNING] 写 Flash 时不能执行 Flash 中的代码
> 某些芯片在擦写期间不能从同一块 Flash 取指，需要把擦写函数放到 RAM 执行，或等待操作完成。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：双槽位交替写入，掉电时至少保留上一份完整数据">
<text class="ts" x="380" y="24" text-anchor="middle">Flash 参数存储不是“写结构体”那么简单</text>
<rect class="b1" x="30" y="66" width="150" height="48" rx="9"/>
<rect class="b2" x="215" y="66" width="150" height="48" rx="9"/>
<rect class="b3" x="400" y="66" width="150" height="48" rx="9"/>
<rect class="b5" x="585" y="66" width="145" height="48" rx="9"/>
<line class="l" x1="180" y1="90" x2="215" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="90" x2="400" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="90" x2="585" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="105" y="81" text-anchor="middle" dominant-baseline="middle">参数变化</text>
<text class="ts" x="105" y="100" text-anchor="middle" dominant-baseline="middle">RAM 中缓存</text>
<text class="ts" x="290" y="81" text-anchor="middle" dominant-baseline="middle">槽位 A</text>
<text class="ts" x="290" y="100" text-anchor="middle" dominant-baseline="middle">magic + CRC</text>
<text class="ts" x="475" y="81" text-anchor="middle" dominant-baseline="middle">槽位 B</text>
<text class="ts" x="475" y="100" text-anchor="middle" dominant-baseline="middle">交替写入</text>
<text class="ts" x="657" y="81" text-anchor="middle" dominant-baseline="middle">读取</text>
<text class="ts" x="657" y="100" text-anchor="middle" dominant-baseline="middle">选有效且更新</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">CRC 校验 · 序号比较 · 磨损均衡，三件事缺一不可</text>
</svg>
<figcaption>图 1：双槽位交替写入，掉电时至少保留上一份完整数据</figcaption>
</figure>

## 二、参数存储的最小可靠方案

用两个 Flash 页交替写入：

1. 每页头部写 magic + 序号 + 长度 + CRC；
2. 新数据写到序号更大的页；
3. 页满时擦除旧页并写入；
4. 读区时校验 CRC，失败则回退到另一页。

这样即使写到一半掉电，另一页仍有上一份有效数据。

## 三、磨损均衡

假设某参数每秒写一次，Flash 标称 1 万次擦写：单页只能撑约 3 小时。

对策：

- 把参数分散到多个槽位轮询写；
- 只在值真正变化时写；
- 高频变化的值先在 RAM 累积，低频落盘；
- 确实需要高频记录时改用 FRAM。

## 四、日志与掉电

日志写入要包含时间戳、序号与校验。掉电后从最后一条完整记录恢复。

不要用「写一半的结构体」作为有效数据；每条记录都应是自描述、可校验的最小单元。

## 例子：设计一个参数槽位

每个槽位 64 字节：

```text
偏移 0~3   : magic 0xA5A5A5A5
偏移 4~7   : 序号（递增）
偏移 8~11  : 数据长度
偏移 12~59 : 参数结构体
偏移 60~63 : 前面所有字节的 CRC32
```

读取时遍历所有槽位，选 magic 正确、CRC 通过且序号最大的一个。写入时选序号最小的槽位擦除后写。

验证：写到一半断电再上电，参数应仍为上一份完整值。

## 深化：写保护与读保护

- 读保护可防止固件被读出，但误配会导致芯片锁死，调试前要确认恢复方式。
- 写保护可避免程序跑飞时误擦固件区，参数区与固件区要分区。
- 擦除扇区前先确认地址范围，越界擦除会破坏固件。

> [!TIP] CRC 是最后一道保险
> 没有校验时，半写入的数据会被当成有效参数，设备表现通常是“重启后配置乱了”。

## 进阶：原子写与日志式存储

Flash 不能“原地改一个字节”，只能整页擦除再写。掉电发生在擦除之后、写入之前时，整页数据丢失。

更稳的方案是**日志式存储**：

- 每次参数更新追加一条新记录（带序号与 CRC），不擦旧记录；
- 页满时把最新记录搬到新页，再整页擦除旧页；
- 读取时扫描所有页取序号最大的有效记录。

这样任何时刻都至少有一份完整数据。代价是存储放大：更新 10 字节可能占用 64 字节记录空间。

## 常见坑

1. 参数变化就立刻写 Flash
2. 只写一份参数没有备份
3. 不校验 CRC
4. 擦除 Flash 时没关中断或等待完成
5. 把日志和固件放在同一扇区

## 自测题

> [!QUESTION] Flash 与 EEPROM 的主要区别是什么？
> Flash 按页/扇区擦除、容量大、适合冷数据；EEPROM 可按字节改写、适合频繁小参数。

> [!QUESTION] 为什么参数存储要用双备份？
> 写到一半掉电时另一份仍完整；配合序号与 CRC 可以选出最新有效数据。

> [!QUESTION] 怎样降低 Flash 磨损？
> 只在值变化时写、多个槽位轮询、RAM 累积后低频落盘，或改用 FRAM。

> [!QUESTION] 为什么写 Flash 要小心代码执行位置？
> 部分芯片擦写期间不能从同一 Flash 取指，需要等待完成或把擦写函数放到 RAM。
