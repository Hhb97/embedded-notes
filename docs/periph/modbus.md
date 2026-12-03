---
level: 进阶
tags: [UART, 帧协议, CRC, Modbus, 状态机]
summary: 给裸串口加上帧：帧头、长度、校验与超时，用状态机解析环形缓冲；再落到 Modbus RTU，含 CRC-16 推导和完整的 0x03/0x06/0x10 字节例子。
---

# 串口帧协议设计与 Modbus RTU

> [!ABSTRACT] 一句话版本
> - UART 只保证“一个字节收对”，不告诉你一帧从哪开始、到哪结束；帧协议 = 定位 + 长度 + 校验 + 超时。
> - 解析用状态机，每次只吃一个字节，任何异常都回到“找帧头”，半帧、噪声、丢字节都卡不死它。
> - Modbus RTU 是现成的帧协议：地址 + 功能码 + 数据 + CRC-16，用 ≥ 3.5 字符的静默划分帧。

## 一、为什么裸串口需要“帧”

在 [串口通信](#/c51/uart) 和 [USART 与 DMA](#/stm32/usart-dma) 里我们已经能收发字节，但现场会遇到三类问题：边界不明（上电时正好落在别人半条消息中间）；数据可能是坏的（电机、继电器旁的串口线会耦合出毛刺，多出或改掉一个字节）；长度不固定（读 1 个和读 100 个寄存器的应答长度完全不同）。帧协议要回答四个问题：从哪开始（帧头）、多长（长度）、对不对（校验）、断了怎么办（超时）。

## 二、帧结构怎么设计

<figure class="fig">
<svg viewBox="0 0 760 296" class="dg" role="img" aria-label="图 1：自定义帧与 Modbus RTU 帧的字段与 CRC 覆盖范围">
<text class="ts" x="380" y="20" text-anchor="middle" dominant-baseline="middle">两种帧：骨架相同，Modbus RTU 把“帧头 / 帧尾”换成了“静默时间”</text>
<text class="tb" x="30" y="46" text-anchor="start" dominant-baseline="middle">自定义帧（示例）</text>
<rect class="b1" x="30" y="58" width="110" height="40" rx="8"/>
<text class="ts" x="85.0" y="78.0" text-anchor="middle" dominant-baseline="middle">帧头 2B</text>
<text class="tm" x="85.0" y="116" text-anchor="middle" dominant-baseline="middle">AA 55</text>
<rect class="b2" x="140" y="58" width="80" height="40" rx="8"/>
<text class="ts" x="180.0" y="78.0" text-anchor="middle" dominant-baseline="middle">LEN 1B</text>
<text class="tm" x="180.0" y="116" text-anchor="middle" dominant-baseline="middle">03</text>
<rect class="b2" x="220" y="58" width="80" height="40" rx="8"/>
<text class="ts" x="260.0" y="78.0" text-anchor="middle" dominant-baseline="middle">CMD 1B</text>
<text class="tm" x="260.0" y="116" text-anchor="middle" dominant-baseline="middle">01</text>
<rect class="b2" x="300" y="58" width="220" height="40" rx="8"/>
<text class="ts" x="410.0" y="78.0" text-anchor="middle" dominant-baseline="middle">PAYLOAD N B</text>
<text class="tm" x="410.0" y="116" text-anchor="middle" dominant-baseline="middle">00 FA</text>
<rect class="b3" x="520" y="58" width="90" height="40" rx="8"/>
<text class="ts" x="565.0" y="78.0" text-anchor="middle" dominant-baseline="middle">CRC8 1B</text>
<text class="tm" x="565.0" y="116" text-anchor="middle" dominant-baseline="middle">B9</text>
<rect class="b" x="610" y="58" width="100" height="40" rx="8"/>
<text class="ts" x="660.0" y="78.0" text-anchor="middle" dominant-baseline="middle">帧尾（可选）</text>
<text class="tm" x="660.0" y="116" text-anchor="middle" dominant-baseline="middle">—</text>
<line class="la" x1="140" y1="134" x2="520" y2="134"/>
<line class="la" x1="140" y1="128" x2="140" y2="140"/>
<line class="la" x1="520" y1="128" x2="520" y2="140"/>
<text class="ts" x="330" y="150" text-anchor="middle" dominant-baseline="middle">CRC 覆盖 LEN ~ PAYLOAD（帧头固定，不必算）</text>
<text class="tb" x="30" y="182" text-anchor="start" dominant-baseline="middle">Modbus RTU 帧</text>
<rect class="b1" x="30" y="194" width="110" height="40" rx="8"/>
<text class="ts" x="85.0" y="214.0" text-anchor="middle" dominant-baseline="middle">地址 1B</text>
<text class="tm" x="85.0" y="252" text-anchor="middle" dominant-baseline="middle">01</text>
<rect class="b2" x="140" y="194" width="110" height="40" rx="8"/>
<text class="ts" x="195.0" y="214.0" text-anchor="middle" dominant-baseline="middle">功能码 1B</text>
<text class="tm" x="195.0" y="252" text-anchor="middle" dominant-baseline="middle">03</text>
<rect class="b2" x="250" y="194" width="270" height="40" rx="8"/>
<text class="ts" x="385.0" y="214.0" text-anchor="middle" dominant-baseline="middle">数据 N B</text>
<text class="tm" x="385.0" y="252" text-anchor="middle" dominant-baseline="middle">00 00 00 02</text>
<rect class="b3" x="520" y="194" width="95" height="40" rx="8"/>
<text class="ts" x="567.5" y="214.0" text-anchor="middle" dominant-baseline="middle">CRC 低字节</text>
<text class="tm" x="567.5" y="252" text-anchor="middle" dominant-baseline="middle">C4</text>
<rect class="b3" x="615" y="194" width="95" height="40" rx="8"/>
<text class="ts" x="662.5" y="214.0" text-anchor="middle" dominant-baseline="middle">CRC 高字节</text>
<text class="tm" x="662.5" y="252" text-anchor="middle" dominant-baseline="middle">0B</text>
<line class="la" x1="30" y1="270" x2="520" y2="270"/>
<line class="la" x1="30" y1="264" x2="30" y2="276"/>
<line class="la" x1="520" y1="264" x2="520" y2="276"/>
<text class="ts" x="275" y="286" text-anchor="middle" dominant-baseline="middle">CRC-16 覆盖 地址 ~ 数据；传输时低字节在前</text>
</svg>
<figcaption>图 1：自定义帧与 Modbus RTU 帧的字段与 CRC 覆盖范围，两者都是“定位 + 长度 + 校验”</figcaption>
</figure>

| 字段 | 作用 | 设计要点 |
| --- | --- | --- |
| 帧头 | 定位 | 1～2 字节，选不常出现的值；载荷里也可能出现，所以不能只靠它 |
| LEN | 长度 | 后面还有多少字节；接收方先检查上限，防止被干扰成 255 撑爆缓冲 |
| CMD | 命令字 | 1 字节；预留版本或保留位，将来改协议不用推倒 |
| PAYLOAD | 数据 | 多字节整数统一大端或小端并写进文档；别直接 `memcpy` 结构体（对齐、字节序都会坑你） |
| CRC | 校验 | 覆盖 LEN 到载荷末尾；干扰大用 CRC-16，板内短距离 CRC-8 即可 |

**要不要转义？** 一种是 SLIP 风格：用 `C0` 作帧界，载荷里的 `C0` 换成 `DB DC`、`DB` 换成 `DB DD`，例如载荷 `11 C0 22` 发成 `C0 11 DB DC 22 C0`，失步后遇到下一个 `C0` 立刻对齐，代价是长度不定。另一种是长度 + CRC（图中的自定义帧、Modbus）：载荷可以是任意值，不转义，靠 CRC 判断这段是不是真帧，失步后一字节一字节往后滑。初学者首选后者。

## 三、环形缓冲 + 状态机：接收端怎么写

中断里只把字节放进环形缓冲（见 [环形缓冲区](#/rtos/ringbuffer)），主循环用状态机逐字节解析：

<figure class="fig">
<svg viewBox="0 0 760 238" class="dg" role="img" aria-label="图 2：帧解析状态机：五个状态、一条统一的失败回路">
<rect class="b1" x="20" y="100" width="120" height="54" rx="8"/>
<text class="ts" x="80.0" y="118.5" text-anchor="middle" dominant-baseline="middle">S0 空闲</text>
<text class="ts" x="80.0" y="135.5" text-anchor="middle" dominant-baseline="middle">等 0xAA</text>
<rect class="b1" x="170" y="100" width="120" height="54" rx="8"/>
<text class="ts" x="230.0" y="118.5" text-anchor="middle" dominant-baseline="middle">S1 帧头</text>
<text class="ts" x="230.0" y="135.5" text-anchor="middle" dominant-baseline="middle">等 0x55</text>
<rect class="b1" x="320" y="100" width="120" height="54" rx="8"/>
<text class="ts" x="380.0" y="118.5" text-anchor="middle" dominant-baseline="middle">S2 长度</text>
<text class="ts" x="380.0" y="135.5" text-anchor="middle" dominant-baseline="middle">读 LEN</text>
<rect class="b1" x="470" y="100" width="120" height="54" rx="8"/>
<text class="ts" x="530.0" y="118.5" text-anchor="middle" dominant-baseline="middle">S3 数据</text>
<text class="ts" x="530.0" y="135.5" text-anchor="middle" dominant-baseline="middle">收 LEN 字节</text>
<rect class="b1" x="620" y="100" width="120" height="54" rx="8"/>
<text class="ts" x="680.0" y="118.5" text-anchor="middle" dominant-baseline="middle">S4 校验</text>
<text class="ts" x="680.0" y="135.5" text-anchor="middle" dominant-baseline="middle">比对 CRC8</text>
<line class="l" x1="140" y1="127" x2="170" y2="127" marker-end="url(#arr)"/>
<text class="ts" x="155" y="86" text-anchor="middle" dominant-baseline="middle">= 0xAA</text>
<line class="l" x1="290" y1="127" x2="320" y2="127" marker-end="url(#arr)"/>
<text class="ts" x="305" y="86" text-anchor="middle" dominant-baseline="middle">= 0x55</text>
<line class="l" x1="440" y1="127" x2="470" y2="127" marker-end="url(#arr)"/>
<text class="ts" x="455" y="86" text-anchor="middle" dominant-baseline="middle">LEN 合法</text>
<line class="l" x1="590" y1="127" x2="620" y2="127" marker-end="url(#arr)"/>
<text class="ts" x="605" y="86" text-anchor="middle" dominant-baseline="middle">收满</text>
<rect class="b2" x="600" y="34" width="140" height="34" rx="8"/>
<text class="ts" x="670.0" y="51.0" text-anchor="middle" dominant-baseline="middle">CRC 对：投递业务</text>
<line class="l" x1="680" y1="100" x2="680" y2="68" marker-end="url(#arr)"/>
<text class="ts" x="560" y="52" text-anchor="middle" dominant-baseline="middle">全部通过</text>
<line class="ld" x1="230" y1="154" x2="230" y2="200"/>
<line class="ld" x1="380" y1="154" x2="380" y2="200"/>
<line class="ld" x1="530" y1="154" x2="530" y2="200"/>
<line class="ld" x1="680" y1="154" x2="680" y2="200"/>
<line class="ld" x1="80" y1="200" x2="680" y2="200"/>
<line class="ld" x1="80" y1="200" x2="80" y2="154" marker-end="url(#arr)"/>
<text class="ts" x="380" y="222" text-anchor="middle" dominant-baseline="middle">任何一步出错：别的字节、LEN 超限、CRC 错、字节间超时 → 丢弃已收内容，回到 S0</text>
</svg>
<figcaption>图 2：帧解析状态机：正常路径一路向右，任何异常都回到 S0 重新找帧头</figcaption>
</figure>

```c
typedef enum { S_IDLE, S_H2, S_LEN, S_BODY, S_CRC } rx_state_t;
#define BODY_MAX 32
static rx_state_t st = S_IDLE;
static uint8_t body[1 + BODY_MAX];       // [0]=LEN，[1..]=CMD+PAYLOAD
static uint8_t need, got;
static uint32_t t_last;                  // 最近收到字节的时刻 (ms)

void proto_poll(void) {                  // 主循环里反复调用
    uint8_t b;
    if (st != S_IDLE && HAL_GetTick() - t_last > 20) st = S_IDLE;   // 帧内超时
    while (rb_pop(&uart_rb, &b)) {       // rb_pop：取 1 字节，取到返回 1
        t_last = HAL_GetTick();
        switch (st) {
        case S_IDLE: if (b == 0xAA) st = S_H2; break;
        case S_H2:   st = (b == 0x55) ? S_LEN : (b == 0xAA ? S_H2 : S_IDLE); break;
        case S_LEN:  if (b >= 1 && b <= BODY_MAX) { body[0] = b; need = b; got = 0; st = S_BODY; }
                     else st = S_IDLE;   break;
        case S_BODY: body[1 + got++] = b; if (got == need) st = S_CRC; break;
        case S_CRC:  if (crc8(body, 1 + need) == b) on_frame(&body[1], need);
                     st = S_IDLE;        break;
        }
    }
}
```

三个细节：S_H2 收到 `AA` 要留在 S_H2，否则 `AA AA 55` 会漏帧；LEN 超限立刻丢弃；CRC 错就整帧作废，不要去猜哪个字节错了。超时取值要看波特率：115200 bps 一字节约 87 µs，一帧最长 36 字节约 3.1 ms，20 ms 既远大于帧内间隔又恢复得快；9600 bps 一字节 1.04 ms，要相应放宽。

## 四、CRC：从 CRC-8 到 Modbus CRC-16

校验从弱到强：奇偶（只发现奇数个位错）→ 累加和（字节顺序交换发现不了）→ CRC（把数据看成二进制多项式，除以生成多项式，余数就是校验码）。n 位 CRC 能发现所有长度不超过 n 位的突发错误，随机乱码骗过它的概率约 2⁻ⁿ（CRC-8 为 1/256，CRC-16 为 1/65536）。

```c
uint8_t crc8(const uint8_t *p, uint16_t len) {          // 多项式 0x07，初值 0
    uint8_t crc = 0;
    while (len--) {
        crc ^= *p++;
        for (uint8_t i = 0; i < 8; i++)
            crc = (crc & 0x80) ? (uint8_t)((crc << 1) ^ 0x07) : (uint8_t)(crc << 1);
    }
    return crc;
}
uint16_t crc16_modbus(const uint8_t *p, uint16_t len) { // 反射多项式 0xA001，初值 0xFFFF
    uint16_t crc = 0xFFFF;
    while (len--) {
        crc ^= *p++;
        for (uint8_t i = 0; i < 8; i++)
            crc = (crc & 1) ? (uint16_t)((crc >> 1) ^ 0xA001) : (uint16_t)(crc >> 1);
    }
    return crc;                                         // 发送：低字节在前
}
```

Modbus CRC-16 的多项式是 x¹⁶+x¹⁵+x²+1 = 0x8005；因为串口低位先发，实现上把它按位倒序用，得到 **0xA001**（“反射”），所以向右移位。手算第一个字节 `01`：`FFFF ^ 01 = FFFE`，右移 8 次，移出的位依次是 0、1、0、1、0、1、0、1，遇 1 就异或 A001，得 `7FFF → 9FFE → 4FFF → 87FE → 43FF → 81FE → 40FF → 807E`。

两个实用技巧：接收时把**含 CRC 两字节在内的整帧**一起算，结果为 0 说明正确；要速度用**查表法**，预算 256 项表（CRC-16 占 512 字节 Flash），每字节只需 `crc = (crc >> 8) ^ table[(crc ^ b) & 0xFF]`，比逐位法快数倍。F103 72 MHz 下逐位法算 256 字节约百 µs 量级，一般应用不必上表。

## 五、Modbus RTU 帧与 3.5 字符静默

RTU 没有帧头帧尾，也没有长度字段（长度由功能码推出），而是用**线路静默**划界：

<figure class="fig">
<svg viewBox="0 0 760 232" class="dg" role="img" aria-label="图 3：Modbus RTU 请求、3.5 字符静默与应答的时间关系">
<text class="ts" x="380" y="20" text-anchor="middle" dominant-baseline="middle">一次 Modbus RTU 读寄存器：请求、静默、应答（9600 bps、8N1 → 每字符 11 位）</text>
<rect class="bg" x="20" y="70" width="92" height="34" rx="7"/>
<text class="ts" x="66" y="87" text-anchor="middle" dominant-baseline="middle">静默 ≥ 3.5T</text>
<rect class="b1" x="118" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="136.0" y="87.0" text-anchor="middle" dominant-baseline="middle">01</text>
<rect class="b1" x="158" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="176.0" y="87.0" text-anchor="middle" dominant-baseline="middle">03</text>
<rect class="b1" x="198" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="216.0" y="87.0" text-anchor="middle" dominant-baseline="middle">00</text>
<rect class="b1" x="238" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="256.0" y="87.0" text-anchor="middle" dominant-baseline="middle">00</text>
<rect class="b1" x="278" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="296.0" y="87.0" text-anchor="middle" dominant-baseline="middle">00</text>
<rect class="b1" x="318" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="336.0" y="87.0" text-anchor="middle" dominant-baseline="middle">02</text>
<rect class="b1" x="358" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="376.0" y="87.0" text-anchor="middle" dominant-baseline="middle">C4</text>
<rect class="b1" x="398" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="416.0" y="87.0" text-anchor="middle" dominant-baseline="middle">0B</text>
<rect class="bg" x="442" y="70" width="100" height="34" rx="7"/>
<text class="ts" x="492" y="87" text-anchor="middle" dominant-baseline="middle">静默 ≥ 3.5T</text>
<rect class="b2" x="548" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="566.0" y="87.0" text-anchor="middle" dominant-baseline="middle">01</text>
<rect class="b2" x="588" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="606.0" y="87.0" text-anchor="middle" dominant-baseline="middle">03</text>
<rect class="b2" x="628" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="646.0" y="87.0" text-anchor="middle" dominant-baseline="middle">04</text>
<rect class="b2" x="668" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="686.0" y="87.0" text-anchor="middle" dominant-baseline="middle">00</text>
<rect class="b2" x="708" y="70" width="36" height="34" rx="8"/>
<text class="tm" x="726.0" y="87.0" text-anchor="middle" dominant-baseline="middle">…</text>
<line class="l" x1="20" y1="124" x2="740" y2="124" marker-end="url(#arr)"/>
<text class="ts" x="738" y="138" text-anchor="end" dominant-baseline="middle">时间</text>
<line class="la" x1="118" y1="52" x2="438" y2="52"/>
<line class="la" x1="118" y1="46" x2="118" y2="58"/>
<line class="la" x1="438" y1="46" x2="438" y2="58"/>
<text class="ts" x="278" y="38" text-anchor="middle" dominant-baseline="middle">主机请求 8 字节 = 8 × 11 位 ÷ 9600 = 9.17 ms</text>
<text class="ts" x="640" y="52" text-anchor="middle" dominant-baseline="middle">从机应答（9 字节，10.3 ms）</text>
<line class="ld" x1="156" y1="106" x2="156" y2="156"/>
<text class="ts" x="160" y="168" text-anchor="start" dominant-baseline="middle">字符间隔必须 &lt; 1.5T，超过则整帧作废</text>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">9600 bps：T = 11 / 9600 = 1.146 ms，3.5T = 4.01 ms，1.5T = 1.72 ms</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">波特率 &gt; 19200 时取固定值：3.5T = 1.75 ms，1.5T = 0.75 ms</text>
</svg>
<figcaption>图 3：RTU 用线路静默划分帧：帧内字符间隔 < 1.5T，帧与帧之间静默 ≥ 3.5T</figcaption>
</figure>

- 字符是 11 位：起始 + 8 数据 + 校验位（无校验时用第二个停止位）+ 停止；
- 帧内字符间隔不得超过 **1.5T**，否则接收方丢弃这帧；帧与帧之间静默 **≥ 3.5T**，接收方静默超过 3.5T 才认为帧结束、去校验；
- 波特率 > 19200 时取固定值 3.5T = 1.75 ms、1.5T = 0.75 ms；
- 一帧最长 256 字节（地址 1 + 功能码与数据 ≤ 253 + CRC 2）；地址 0 为广播（从机不应答），从机地址 1～247。

| 波特率 | 字符时间 | 3.5T | 请求 8 B | 应答 9 B | 一次事务（从机处理按 2 ms 假设） |
| --- | --- | --- | --- | --- | --- |
| 9600 | 1.146 ms | 4.01 ms | 9.17 ms | 10.31 ms | ≈ 25.5 ms |
| 19200 | 0.573 ms | 2.01 ms | 4.58 ms | 5.16 ms | ≈ 13.8 ms |
| 38400 | 0.286 ms | 1.75 ms | 2.29 ms | 2.58 ms | ≈ 8.6 ms |
| 115200 | 0.095 ms | 1.75 ms | 0.76 ms | 0.86 ms | ≈ 5.4 ms |

9600 bps 下轮询 10 个从机一圈约 255 ms，每个从机每秒不到 4 次；嫌慢，先提高波特率，再减少读取次数。

## 六、功能码 0x03 / 0x06 / 0x10 与异常应答

| 功能码 | 含义 | 请求数据 | 正常应答数据 |
| --- | --- | --- | --- |
| 0x03 | 读保持寄存器 | 起始地址 2B + 数量 2B（≤ 125） | 字节数 1B + 数据 |
| 0x06 | 写单个寄存器 | 地址 2B + 值 2B | 原样回显请求 |
| 0x10 | 写多个寄存器 | 起始地址 2B + 数量 2B + 字节数 1B + 数据（≤ 123 个） | 起始地址 2B + 数量 2B |

16 位数据一律**高字节在前**，CRC 偏偏是**低字节在前**，这是最常见的错位原因。从机无法执行时返回**异常应答**：功能码最高位置 1（0x03 → 0x83），后跟 1 字节异常码：01 非法功能，02 非法数据地址，03 非法数据值，04 从机设备故障。

## 例子：读 2 个寄存器、写寄存器、读错地址

假设 1 号从机的寄存器 0 = 10、寄存器 1 = 20（如温度、湿度的 ×10 原始值），以下 CRC 均已用程序验证：

```text
① 读 0x03：从地址 0 起读 2 个寄存器
请求：01 03 00 00 00 02 C4 0B          地址 功能码 起始0 数量2 CRC(低,高)
应答：01 03 04 00 0A 00 14 DA 3E       字节数=04，数据 10、20

② 写单个 0x06：寄存器 1 写入 3
请求：01 06 00 01 00 03 98 0B
应答：01 06 00 01 00 03 98 0B          原样回显

③ 写多个 0x10：从寄存器 1 起写 2 个，值 0x000A、0x0102
请求：01 10 00 01 00 02 04 00 0A 01 02 92 30
应答：01 10 00 01 00 02 10 08

④ 读不存在的地址：异常 02（非法数据地址）
应答：01 83 02 C0 F1
```

核对：对 ① 请求前 6 字节调用 `crc16_modbus()` 得 0x0BC4，先发低字节 `C4` 再发 `0B`；整帧 8 字节再算一遍应为 0。若你发出 `... 0B C4`（顺序反了），从机会静默丢弃，表现为“发了没反应”。

## 深化：3.5T 在 STM32 上怎么实现

串口 IDLE 中断（见 [USART 与 DMA](#/stm32/usart-dma)）只等 1 个字符时间，比 3.5T 短：9600 bps 下是 1.15 ms 而不是 4 ms。一问一答时通常够用，但主机帧中间被高优先级中断打断出 1～3 个字符的停顿，会被误判成两帧，而严格的 RTU 视为同一帧。严谨做法是用基本定时器当“静默计时器”：每收到一个字节就把计数清零重启，自动重装值设 3.5T（9600 bps 取 4010 µs，高波特率取 1750 µs）；更新中断一到即“帧完成”，主循环对整帧算 CRC，过不了就丢弃，**不回应答**。主机还要有应答超时（要大于从机最慢处理时间）和 2～3 次重试；从机必须先校验后执行，别在 CRC 通过前动寄存器。

## 常见坑

1. CRC 高低字节发反：数据域是高字节在前，CRC 是低字节在前
2. 只靠帧头同步，载荷里恰好出现帧头，失步后永远对不上
3. 没有帧内超时，丢一个字节后解析器卡在 S_BODY，之后整条总线都“收不到”
4. LEN 不检查上限，干扰把长度变成 255，写爆缓冲区
5. 寄存器地址差 1：文档写 40001，协议里的实际地址是 0x0000
6. 从机在 CRC 通过之前就执行写操作，被噪声误触发

## 自测题

> [!QUESTION] 为什么帧协议要同时有帧头和 CRC？
> 帧头只负责定位，载荷里也可能出现同样的值；CRC 才能确认这段字节整体正确。只有帧头会把载荷里的假帧头当真，只有 CRC 又无法快速找到起点，所以配合长度字段一起用。

> [!QUESTION] 对 `01 03 00 00 00 02` 计算 Modbus CRC-16，结果多少？CRC 字节怎么发？
> 0x0BC4；低字节在前，发 `C4 0B`，整帧是 `01 03 00 00 00 02 C4 0B`。

> [!QUESTION] 9600 bps、8N1 下 3.5T 是多少毫秒？115200 bps 呢？
> 字符 11 位，T = 11 / 9600 = 1.146 ms，3.5T = 4.01 ms。波特率高于 19200 时规定固定 1.75 ms，所以 115200 bps 也用 1.75 ms，而不是按公式算出的 0.33 ms。

> [!QUESTION] 读不存在的寄存器时，1 号从机的应答长什么样？
> 异常应答：功能码 0x03 | 0x80 = 0x83，异常码 02，整帧 `01 83 02 C0 F1`，`C0 F1` 是对 `01 83 02` 算出的 CRC（低字节在前）。

> [!QUESTION] 状态机里为什么要加字节间超时？
> 帧中途丢一个字节后，解析器会一直等不会来的字节，后面完整的新帧被当成旧帧的载荷吞掉；超时强制回到 S0，下一帧才能重新同步。
