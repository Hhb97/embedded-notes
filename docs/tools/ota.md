---
level: 深入
tags: [OTA, 双分区, 回滚, 固件签名, 断点续传, 看门狗]
summary: OTA 升级的分区方案、镜像头与签名校验、断点续传、试运行加回滚状态机，以及断电与回滚的现场测试清单。
---

# OTA 升级：双分区、校验与回滚

> [!ABSTRACT] 一句话版本
> - OTA 的设计目标只有一条：任何时刻掉电、任何一块数据出错，设备都至少还能启动到一份完整的固件。
> - 办法是把「下载」「校验」「试运行」「确认」拆成独立状态，状态记在掉电安全的配置区里，新固件没被 App 自己确认就回滚。
> - CRC 只防误码，不防篡改；要拒绝来路不明的镜像，需要哈希加签名，验签放在 Bootloader 里做。

本篇接着[烧录与 Bootloader](#/tools/bootloader)往下讲：那一篇已经解释了向量表重定位、跳转四步和栈顶检查，这里不再重复，专讲「新固件怎么安全地进到设备里并替换旧的」。

## 一、OTA 要对付什么

先把威胁列清楚，后面的每个设计都能对号入座：

| 威胁 | 现场表现 | 对策 |
| --- | --- | --- |
| 升级中途掉电 | 槽里只有半个镜像，设备再也起不来 | 不改正在运行的槽；状态机 + 回滚 |
| 镜像残缺或误码 | 传输丢包、Flash 写失败，跳过去就 HardFault | 长度 + CRC + 哈希，写完回读校验 |
| 刷错镜像 | 把 A 型号固件刷到 B 型号板上 | 镜像头里带目标硬件 id |
| 新固件有 bug | 能启动但卡死、反复复位 | 试运行 + 看门狗 + 未确认即回滚 |
| 降级攻击 | 攻击者把旧的、带漏洞的合法固件刷回来 | 安全版本号只增不减 |
| 恶意镜像 | 伪造固件、植入后门 | 哈希 + 非对称签名，验签在 Bootloader |

## 二、四种分区方案

<figure class="fig">
<svg viewBox="0 0 760 360" class="dg" role="img" aria-label="图 1：四种 OTA 分区方案的布局与掉电后果对比">
<text class="ts" x="380" y="24" text-anchor="middle">判断标准：任意时刻掉电，是否至少还有一份完整可启动的镜像</text>
<text class="tb" x="24" y="78" text-anchor="start" dominant-baseline="middle">① 原地覆盖</text>
<rect class="b1" x="150" y="56" width="60" height="44" rx="8"/>
<text class="ts" x="180" y="78" text-anchor="middle" dominant-baseline="middle">Boot</text>
<rect class="b4" x="215" y="56" width="305" height="44" rx="8"/>
<text class="ts" x="367" y="78" text-anchor="middle" dominant-baseline="middle">App：被新镜像直接改写</text>
<text class="ts" x="535" y="78" text-anchor="start" dominant-baseline="middle">最省；写一半掉电即变砖</text>
<text class="tb" x="24" y="138" text-anchor="start" dominant-baseline="middle">② 下载区 + 拷贝</text>
<rect class="b1" x="150" y="116" width="60" height="44" rx="8"/>
<text class="ts" x="180" y="138" text-anchor="middle" dominant-baseline="middle">Boot</text>
<rect class="b3" x="215" y="116" width="150" height="44" rx="8"/>
<text class="ts" x="290" y="138" text-anchor="middle" dominant-baseline="middle">App</text>
<rect class="b1" x="370" y="116" width="150" height="44" rx="8"/>
<text class="ts" x="445" y="138" text-anchor="middle" dominant-baseline="middle">下载区</text>
<text class="ts" x="535" y="138" text-anchor="start" dominant-baseline="middle">拷贝可重做；退不回旧版</text>
<text class="tb" x="24" y="198" text-anchor="start" dominant-baseline="middle">③ A/B 双槽</text>
<rect class="b1" x="150" y="176" width="60" height="44" rx="8"/>
<text class="ts" x="180" y="198" text-anchor="middle" dominant-baseline="middle">Boot</text>
<rect class="b2" x="215" y="176" width="150" height="44" rx="8"/>
<text class="ts" x="290" y="198" text-anchor="middle" dominant-baseline="middle">A 槽（运行）</text>
<rect class="b1" x="370" y="176" width="150" height="44" rx="8"/>
<text class="ts" x="445" y="198" text-anchor="middle" dominant-baseline="middle">B 槽（下载）</text>
<text class="ts" x="535" y="198" text-anchor="start" dominant-baseline="middle">掉电不伤 A；Flash 近 ×2</text>
<text class="tb" x="24" y="258" text-anchor="start" dominant-baseline="middle">④ 暂存 + 交换</text>
<rect class="b1" x="150" y="236" width="60" height="44" rx="8"/>
<text class="ts" x="180" y="258" text-anchor="middle" dominant-baseline="middle">Boot</text>
<rect class="b2" x="215" y="236" width="120" height="44" rx="8"/>
<text class="ts" x="275" y="258" text-anchor="middle" dominant-baseline="middle">主槽（运行）</text>
<rect class="b1" x="340" y="236" width="120" height="44" rx="8"/>
<text class="ts" x="400" y="258" text-anchor="middle" dominant-baseline="middle">副槽（下载）</text>
<rect class="b5" x="465" y="236" width="55" height="44" rx="8"/>
<text class="ts" x="492" y="258" text-anchor="middle" dominant-baseline="middle">状态</text>
<text class="ts" x="535" y="258" text-anchor="start" dominant-baseline="middle">地址固定；交换可断电续做</text>
<rect class="bg" x="40" y="298" width="680" height="48" rx="9"/>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">④ 即 MCUboot 的交换（swap）思路：由 Bootloader 把副槽换进主槽并记录进度</text>
<text class="ts" x="380" y="334" text-anchor="middle" dominant-baseline="middle">其具体模式与状态区格式，请以 MCUboot 官方文档为准，本篇只取其思想</text>
</svg>
<figcaption>图 1：只有 ③ 和 ④ 能做到任何时刻掉电都有完整镜像；① 最省空间，也最危险</figcaption>
</figure>

| 方案 | Flash 开销 | 断电安全 | 回滚 | 要点 |
| --- | --- | --- | --- | --- |
| ① 原地覆盖 | 1 份 | 差，必须保证供电 | 无 | 仅限小设备、可返厂维修的场景 |
| ② 下载区 + 拷贝 | 约 2 份 | 下载阶段安全；拷贝阶段中断后可重做 | 无旧镜像可退（除非另备份） | 拷贝时被破坏的是 App，只靠下载区重试 |
| ③ A/B 双槽 | 约 2 份 | 好 | 有，直接切回上一槽 | 镜像须按各自槽地址链接（见下） |
| ④ 暂存 + 交换 | 约 2 份加状态区 | 好 | 有，换回去即可 | Bootloader 复杂，交换要写 Flash 很多次 |

**③ 的隐含代价**：两个槽都从自己的地址直接运行（XIP），那么写进 B 槽的镜像必须是按 B 槽地址链接出来的，A 槽的那份不能直接搬过去。服务器要为每个槽各出一个构建，或者镜像做成位置无关，现实里前者更常见。**④ 把这件事收进 Bootloader**：App 永远在主槽地址运行，下载到副槽，由 Bootloader 在重启时做交换，镜像只需按主槽地址链接。代价是每次升级所有扇区要多擦写一遍，Flash 寿命和耗时都要算进去。

## 三、Flash 布局、镜像头与校验

以 512 KB 片内 Flash 为例，做 A/B 布局：

<figure class="fig">
<svg viewBox="0 0 760 360" class="dg" role="img" aria-label="图 2：512 KB Flash 的 A/B 分区布局与尺寸算账">
<text class="th" x="380" y="26" text-anchor="middle">512 KB 片内 Flash 的 A/B 布局（偏移相对 Flash 起始）</text>
<rect class="b1" x="60" y="50" width="300" height="44" rx="9"/>
<text class="tb" x="210" y="66" text-anchor="middle" dominant-baseline="middle">Bootloader 32 KB</text>
<text class="ts" x="210" y="84" text-anchor="middle" dominant-baseline="middle">0x00000 – 0x07FFF</text>
<rect class="b2" x="60" y="102" width="300" height="84" rx="9"/>
<text class="tb" x="210" y="130" text-anchor="middle" dominant-baseline="middle">Slot A 224 KB</text>
<text class="ts" x="210" y="152" text-anchor="middle" dominant-baseline="middle">0x08000 – 0x3FFFF</text>
<text class="ts" x="210" y="172" text-anchor="middle" dominant-baseline="middle">槽首：镜像头 + 向量表</text>
<rect class="b3" x="60" y="194" width="300" height="84" rx="9"/>
<text class="tb" x="210" y="222" text-anchor="middle" dominant-baseline="middle">Slot B 224 KB</text>
<text class="ts" x="210" y="244" text-anchor="middle" dominant-baseline="middle">0x40000 – 0x77FFF</text>
<text class="ts" x="210" y="264" text-anchor="middle" dominant-baseline="middle">与 A 同大小，同样结构</text>
<rect class="b5" x="60" y="286" width="300" height="44" rx="9"/>
<text class="tb" x="210" y="302" text-anchor="middle" dominant-baseline="middle">配置区 32 KB</text>
<text class="ts" x="210" y="320" text-anchor="middle" dominant-baseline="middle">0x78000 – 0x7FFFF，两份状态拷贝</text>
<rect class="bg" x="400" y="50" width="320" height="280" rx="9"/>
<text class="tb" x="560" y="76" text-anchor="middle" dominant-baseline="middle">尺寸算账</text>
<text class="ts" x="560" y="104" text-anchor="middle" dominant-baseline="middle">32 + 224 + 224 + 32 = 512 KB</text>
<text class="ts" x="560" y="130" text-anchor="middle" dominant-baseline="middle">224 KB = 0x38000，槽首偏移 0x08000</text>
<text class="ts" x="560" y="156" text-anchor="middle" dominant-baseline="middle">槽首与槽长都必须落在擦除边界</text>
<text class="ts" x="560" y="182" text-anchor="middle" dominant-baseline="middle">2 KB 页：224 / 2 = 112 页，整除</text>
<text class="ts" x="560" y="208" text-anchor="middle" dominant-baseline="middle">扇区不等大的芯片须按扇区重划</text>
<text class="ts" x="560" y="234" text-anchor="middle" dominant-baseline="middle">VTOR 对齐要求以内核手册为准</text>
<text class="ta" x="560" y="270" text-anchor="middle" dominant-baseline="middle">槽 = 镜像头 + 载荷 + 余量</text>
<text class="ts" x="560" y="296" text-anchor="middle" dominant-baseline="middle">固件超过 224 KB 就放不下，先算好余量</text>
</svg>
<figcaption>图 2：分区尺寸要先算账再画图。槽大小决定固件上限，配置区要独立成页</figcaption>
</figure>

算账很简单，但两个细节容易栽：**擦除对齐**（Flash 按页或扇区擦除，槽起点和长度必须是擦除单位的整数倍；某些芯片的扇区大小不等，例如 STM32F4 系列，上面的 32 / 224 KB 就要按扇区边界重新排，以所用芯片手册为准）；**配置区独立**（和镜像共用一页，写配置就会擦掉镜像）。向量表的对齐要求也要查，参见[启动流程](#/stm32/startup)。

### 镜像头：让 Bootloader 不信任 Flash 里的任何东西

每个槽开头放一个头，描述后面的载荷。Bootloader 看头决定能不能用：

```c
#define IMG_MAGIC 0x494D4730u            // "IMG0"，快速排除空白或非镜像区
typedef struct {                         // 放在槽首，预留 256 B 到 1 页
    uint32_t magic;
    uint16_t hdr_ver;                    // 头格式版本，将来可扩展
    uint16_t hw_id;                      // 目标硬件型号，防止刷错板
    uint32_t fw_ver;                     // major<<16 | minor<<8 | patch
    uint32_t sec_ver;                    // 安全版本号，只增不减，防回滚
    uint32_t length;                     // 载荷字节数（不含头）
    uint32_t crc32;                      // 载荷 CRC32：只防误码
    uint8_t  sha256[32];                 // 载荷哈希
    uint8_t  sig[64];                    // 对 sig 之前所有字段的签名（如 Ed25519）
} img_hdr_t;                              // 字段均自然对齐，无填充，共 120 字节

typedef enum { IMG_OK, E_MAGIC, E_HW, E_LEN, E_ROLLBACK, E_CRC, E_HASH, E_SIG } img_err_t;

img_err_t image_verify(const img_hdr_t *h, const uint8_t *payload,
                       uint32_t slot_size, uint32_t min_sec_ver)
{
    uint8_t d[32];
    if (h->magic != IMG_MAGIC)  return E_MAGIC;         // 先做便宜的检查
    if (h->hw_id != MY_HW_ID)   return E_HW;
    if (h->length == 0 || h->length > slot_size - sizeof *h) return E_LEN;
    if (h->sec_ver < min_sec_ver) return E_ROLLBACK;
    if (crc32_calc(payload, h->length) != h->crc32) return E_CRC;
    sha256_calc(payload, h->length, d);                  // 以下函数名均为示意，
    if (memcmp(d, h->sha256, 32) != 0) return E_HASH;    // 实际来自所选密码库
    if (!sig_verify(PUBKEY, h, offsetof(img_hdr_t, sig), h->sig)) return E_SIG;
    return IMG_OK;                       // 签名覆盖了哈希、版本、长度、hw_id
}
```

注意验签要覆盖整个头，否则攻击者可以只改头里的版本号或硬件 id 而不动载荷。

### 完整性不等于真实性

| 手段 | 能发现 | 发现不了 |
| --- | --- | --- |
| CRC32 | 传输误码、Flash 写错、截断 | 有人故意改内容后重算 CRC，一秒的事 |
| SHA-256 哈希 | 同上，且无法靠凑数绕过 | 哈希本身也能被一并替换 |
| 哈希 + 签名（ECDSA、Ed25519、RSA 等） | 内容被改、来源不是持私钥的人 | 私钥泄露；公钥被换掉 |

签名的安全前提是**公钥可信**：它要放在 Bootloader 里，而 Bootloader 自身要有写保护，具体机制各芯片不同，以手册为准。私钥放在构建服务器的 HSM 或离线环境里，绝不进固件仓库。验签耗时可观，所以通常下载后验一次；启动时是否每次全量验，取决于你的威胁模型，以实测时间为准。

## 四、传输、断点续传与块大小

| 通道 | 速率量级 | 续传方式 | 特点 |
| --- | --- | --- | --- |
| UART + YMODEM | 115200 波特约 11.5 KB/s | 1 KB 块 + CRC16，序号自带 | 最简单，Bootloader 很小；要接线 |
| Modbus 文件记录 | 9600 波特约 1 KB/s | 记录号 / 偏移 | 复用现场总线；很慢，会占总线，见[Modbus RTU](#/periph/modbus) |
| MQTT / HTTP 分块 | 看网络，Wi-Fi 可到百 KB/s 量级 | HTTP Range 或自定块偏移 | 云端统一管理；TLS 栈要占 RAM 与 Flash |
| BLE DFU | 数 KB/s 到百 KB/s，随手机与连接参数变化 | 手机侧控制偏移 | 无需接线；协议栈占空间，见[无线通信选型](#/periph/wireless) |
| USB DFU | 总线很快，瓶颈在擦写 | 主机控制 | 免驱，适合产线；需 USB 栈，见[USB 设备入门](#/periph/usb) |

**断点续传靠「块偏移 + 每块校验」**：镜像按固定块号切分（如 256 B 或 1 KB），每块带自己的 CRC，设备只接受「恰好是期望偏移」的块，收到错块就回 NAK 重发。链路断开后，上位机问「你收到哪了」，设备回报下一个期望偏移，从那里继续。进度可以周期性写进配置区（不要每块都写，会磨损 Flash）；也可以扫描槽里第一个全 0xFF 的块，但真实镜像里可能有整块 0xFF 的填充，会误判，所以更稳的做法是定期记录进度，续传时再往前多退一块。

**块大小怎么定**：太小则头部开销占比大、往返次数多；太大则 RAM 缓冲吃不消，丢一块重发代价高。常见取 Flash 页（或其约数）：缓冲满一页、擦好、写入、回读再确认下一块。YMODEM 这类停等协议天然带流控：发送方收到 ACK 才发下一块，设备写 Flash 时线上没有数据。

## 五、状态机：试运行、确认与回滚

升级不是一步完成，而是走一串状态，每个状态只在条件满足时才前进：

<figure class="fig">
<svg viewBox="0 0 760 350" class="dg" role="img" aria-label="图 3：OTA 状态机，从 IDLE 到 CONFIRMED，未确认则回滚">
<text class="th" x="380" y="20" text-anchor="middle">升级状态机：状态存在配置区，每次跳转前先落盘</text>
<text class="ts" x="90" y="42" text-anchor="middle">等待升级命令</text>
<text class="ts" x="235" y="42" text-anchor="middle">分块写 B 槽</text>
<text class="ts" x="380" y="42" text-anchor="middle">头 + 哈希 + 签名</text>
<text class="ts" x="525" y="42" text-anchor="middle">只启动新槽一次</text>
<text class="ts" x="670" y="42" text-anchor="middle">写入确认标志</text>
<rect class="b" x="30" y="54" width="120" height="50" rx="9"/>
<text class="tb" x="90" y="79" text-anchor="middle" dominant-baseline="middle">IDLE</text>
<rect class="b1" x="175" y="54" width="120" height="50" rx="9"/>
<text class="tb" x="235" y="79" text-anchor="middle" dominant-baseline="middle">DOWNLOADING</text>
<rect class="b5" x="320" y="54" width="120" height="50" rx="9"/>
<text class="tb" x="380" y="79" text-anchor="middle" dominant-baseline="middle">VERIFIED</text>
<rect class="b3" x="465" y="54" width="120" height="50" rx="9"/>
<text class="tb" x="525" y="79" text-anchor="middle" dominant-baseline="middle">PENDING</text>
<rect class="b2" x="610" y="54" width="120" height="50" rx="9"/>
<text class="tb" x="670" y="79" text-anchor="middle" dominant-baseline="middle">CONFIRMED</text>
<line class="l" x1="150" y1="79" x2="175" y2="79" marker-end="url(#arr)"/>
<line class="l" x1="295" y1="79" x2="320" y2="79" marker-end="url(#arr)"/>
<line class="l" x1="440" y1="79" x2="465" y2="79" marker-end="url(#arr)"/>
<line class="l" x1="585" y1="79" x2="610" y2="79" marker-end="url(#arr)"/>
<rect class="b4" x="270" y="214" width="170" height="50" rx="9"/>
<text class="tb" x="355" y="239" text-anchor="middle" dominant-baseline="middle">ROLLBACK</text>
<line class="la" x1="500" y1="104" x2="420" y2="214" marker-end="url(#arr-a)"/>
<text class="ta" x="520" y="170" text-anchor="start" dominant-baseline="middle">未 confirm 或复位超限</text>
<line class="l" x1="270" y1="239" x2="90" y2="239"/>
<line class="l" x1="90" y1="239" x2="90" y2="104" marker-end="url(#arr)"/>
<text class="ts" x="180" y="228" text-anchor="middle">旧槽重新启用</text>
<rect class="bg" x="40" y="286" width="680" height="50" rx="9"/>
<text class="ts" x="380" y="304" text-anchor="middle" dominant-baseline="middle">下载或校验失败：丢弃新镜像回到 IDLE，旧槽从头到尾没被动过</text>
<text class="ts" x="380" y="322" text-anchor="middle" dominant-baseline="middle">只有 App 自检通过并主动 confirm，新镜像才算数</text>
</svg>
<figcaption>图 3：PENDING 是「试运行」状态：新固件只有一次机会，没确认就回滚到旧槽</figcaption>
</figure>

几个关键点：

- **试运行（try-once）**：进入 PENDING 时，Bootloader 先把「试运行，次数 +1」写入配置区，再跳转。若新固件启动后挂死或复位，下一次启动 Bootloader 看到「PENDING 且未 confirm」，就按次数上限（常设 1～3 次）决定回滚。
- **confirm 由 App 自己调**：App 起来之后做自检（外设能初始化、关键任务在跑、能联上云端或总线），通过了才把状态写成 CONFIRMED。**不要在 `main` 刚进入就 confirm**——那样「能启动但功能坏了」的固件也会被确认。
- **看门狗兜底**：新固件起来后用[独立看门狗](#/periph/rtc-lp)限制自检时间；卡死就复位，Bootloader 再记一次。有些 MCU 的独立看门狗一旦启动就关不掉，以手册为准，所以 Bootloader 里启用时要有对应喂狗。
- **配置区必须掉电安全**：状态、版本、尝试计数都在这里。见后面「深化」。

## 六、写 Flash 时的坑

OTA 时程序在写 Flash，而程序本身可能就在 Flash 里：

- **单 bank 的 MCU**：擦除或编程期间，同一个 bank 无法取指，CPU 会被挂起（stall）直到操作结束。擦一页往往要几十毫秒，这期间中断也得不到响应，串口字节可能溢出。办法是：用停等协议或足够大的 DMA 接收缓冲；或把擦写函数放进 RAM 执行。不同芯片行为以所用芯片的参考手册为准。
- **双 bank 变体**：部分 STM32 型号有双 bank，可以在一个 bank 擦写时，另一个 bank 正常取指（读同时写）。是否支持、怎么配置，请查你所用型号的参考手册。
- **不要擦自己**：App 升级时，绝不能擦写当前正在执行的槽。A/B 的好处正是只写不运行的那个槽。
- **外置 SPI Flash 作暂存区**：App 不用占片内空间，写外置 Flash 时片内取指不受影响，由 Bootloader 把镜像搬到片内。参见 [SPI NOR Flash 驱动](#/periph/spi-flash)与 [Flash、EEPROM 与数据存储](#/periph/storage)。
- **写后回读**：编程完成后逐页回读比较，低电压等情况下 Flash 写入可能静默失败，不回读就发现不了。

## 例子：200 KB 镜像要传多久

取 1 KB = 1000 B，镜像 200 000 B，不计协议开销，只看线上时间：

```text
UART 115200 8N1：每字节 10 bit，11520 B/s
  200000 / 11520 ≈ 17.4 s；YMODEM 约 0.5% 帧开销、停等往返，实际 18～20 s

LoRa 类 1.2 kbps：1200 / 8 = 150 B/s
  200000 / 150 ≈ 1333 s ≈ 22 min（未计占空比限制与重传，实际更长）

BLE（假设 20 KB/s，实测差异很大）：200000 / 20000 = 10 s；5 KB/s 则 40 s
```

LoRa 类链路上全量下载 22 分钟，加上占空比与丢包，现场意义不大，该用**差分升级**（只传变化部分）加**压缩**，把传输量压下来；差分的难点是旧镜像必须逐字节对得上，并且合成过程本身也要掉电安全。

再看写 Flash 的预算（以下为假设值，以所用芯片数据手册为准）：2 KB 页，擦一页 20 ms，半字编程 60 µs。

```text
槽 224 KB / 2 KB = 112 页；整槽预擦除 = 112 × 20 ms ≈ 2.2 s
写一页 = 1024 半字 × 60 µs ≈ 61 ms；200 KB ≈ 100 页 → 约 6.1 s
串口来 2 KB 要 2048 / 11520 ≈ 178 ms，擦 + 写 = 81 ms，Flash 不是瓶颈
但若边收边擦：擦 20 ms 内到达 11520 × 0.02 ≈ 230 B → 缓冲不够就丢字节
```

结论：下载开始时先把整个目标槽擦干净（2.2 s 换来后面不卡顿）；接收端用 DMA 环形缓冲或停等协议，保证擦写期间不丢数据。

## 深化：配置区怎么做到掉电安全

配置区的写入是最危险的一刻：Flash 要先擦再写，擦完还没写完就掉电，就什么都没有了。标准做法是**两份拷贝 + 序列号 + CRC**：

1. 配置区占两页（或两块），每份拷贝含：序列号 `seq`、状态、目标槽、尝试计数、`crc32`。
2. 读取：两份各自校验 CRC，在有效的里取 `seq` 较大的。
3. 写入：**写到较旧的那一份**，先擦后写，`seq` = 最新 + 1，最后写 CRC（或以写 CRC 为提交点）。
4. 掉电时最多损坏正在写的那一份，另一份完好，上次状态仍在。

序列号要考虑回绕；如果两份都无效（全新设备或双双损坏），Bootloader 要有安全缺省：比如视为「A 槽有效、状态 CONFIRMED」，而不是死循环。尝试计数这类频繁更新的字段不要放在普通 Flash 页里高频写，会磨损；可以用备份寄存器、RTC 备份域或带磨损均衡的方案，参见[Flash、EEPROM 与数据存储](#/periph/storage)。

## 进阶：防回滚、差分与现场测试

**防回滚计数器**：签名只证明镜像是合法的，不证明它是最新的。给每个镜像一个单调递增的安全版本号（`sec_ver`），Bootloader 拒绝低于已记录最小值的镜像。这个最小值要存在改不回去的地方（OTP、熔丝、安全元件或带保护的区域，视芯片而定）。**只在新镜像 CONFIRMED 之后才抬高计数器**，否则一个有 bug 的镜像一旦抬高计数就再也退不回去了。

**压缩与差分**：压缩要在设备端有解压空间与时间；差分更省流量，但要求设备上的旧镜像与服务器生成差分时的版本完全一致，适合版本管理严格的产品线。

**升级前检查**：电量（电池设备要有门限）、空闲存储、网络稳定、设备此刻是否在关键作业中。

**现场测试清单**（每项都要在真实硬件上做，不能只靠仿真）：

| 测试 | 做法 | 通过标准 |
| --- | --- | --- |
| 随机断电 | 用继电器或可编程电源，在擦、写、配置写入、跳转各阶段随机断电，重复 100 次以上 | 每次重启后设备都能进入旧版或新版，从不卡死 |
| 单字节损坏 | 分别翻转头、载荷中部、载荷末尾、签名中的一个字节 | 全部被拒收，旧固件继续运行 |
| 错误镜像 | 错 hw_id、较低 sec_ver、长度超槽、缺尾部 | 返回对应错误码，不写入 |
| 新固件挂死 | 构建一个死循环 / 反复复位的镜像 | 看门狗或计数触发回滚 |
| 新固件空 confirm | 构建一个能启动但自检必失败的镜像 | 不 confirm，回滚 |
| 链路中断 | 传一半拔线再续传；乱序、重复块 | 从正确偏移续传，最终哈希一致 |
| 低电量 | 电量低于门限时发起升级 | 拒绝开始，旧固件正常 |

## 常见坑

1. 把 CRC 当成安全措施：它只防误码，攻击者重算一遍就过。
2. 只在 App 里验签，Bootloader 照单全收。
3. 一进 `main` 就 confirm，坏固件也被确认。
4. 配置区只有一份，擦完掉电就全丢。
5. 签名没覆盖头，版本号、硬件 id 能被偷偷改。
6. 槽大小、起点没对齐擦除边界，擦槽时误伤邻居。
7. 在正在运行的槽里原地写新镜像，掉电即变砖。
8. 只测过「一切顺利」，从没拔过电。

## 自测题

> [!QUESTION] A/B 双槽方案里，为什么要先写非活动槽，再切换？
> 写入期间活动槽完全不动，任何时刻掉电都还有一份完整镜像可启动；写完、校验通过后，再改状态切换，失败就退回原槽。

> [!QUESTION] CRC32 与「哈希加签名」各能防什么？
> CRC32 只发现误码、截断等意外损坏，攻击者改动后重算即可通过；哈希加签名能拒绝未经私钥持有者签发的镜像，防篡改和伪造。

> [!QUESTION] 为什么 confirm 要由新固件在自检后调用，而不是 Bootloader 跳转时就算成功？
> 跳转成功只说明能启动，不说明功能正常。只有新固件自己跑起来、通过自检再写 CONFIRMED，Bootloader 才能在它挂死或反复复位时靠计数与看门狗回滚。

> [!QUESTION] 通过 115200 波特 UART 传 200 KB（取 200 000 B）约要多久？LoRa 类 1.2 kbps 又如何？
> UART：每字节 10 bit，11520 B/s，200000 / 11520 ≈ 17.4 s，加协议开销约 18～20 s；1.2 kbps = 150 B/s，200000 / 150 ≈ 1333 s ≈ 22 min，实际更长。

> [!QUESTION] 为什么配置区要用「两份拷贝 + 序列号 + CRC」？
> Flash 先擦后写，单份拷贝在擦完与写完之间掉电就彻底丢失。两份交替写、取序列号大的有效份，掉电最多损坏正在写的那份，旧状态仍完好。
