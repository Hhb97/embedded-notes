---
level: 进阶
tags: [Bootloader, IAP, OTA, 固件升级, 回滚]
summary: Bootloader 与固件升级：向量表重定位、跳转条件、升级失败回滚，以及为什么“能写进去”不等于“能升级”。
---

# 烧录与 Bootloader

> [!ABSTRACT] 一句话版本
> - Bootloader 是上电后先运行的一小段程序，负责检查升级标志并跳转到 App。
> - 跳转到 App 前必须关闭中断、重定位向量表、设置栈指针。
> - 可靠的升级方案必须有回滚：新固件校验失败就切回旧区。

## 一、内存分区

典型布局：Bootloader 占 Flash 起始 16～32 KB，App 从偏移地址开始；再加一个备份区或下载区。

链接脚本里的 `FLASH.origin` 与向量表偏移必须一致，否则中断会跳到旧地址。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：Bootloader 的启动链路，任一步失败都应留在可恢复状态">
<text class="ts" x="380" y="24" text-anchor="middle">升级可靠性的核心是“失败也不变砖”</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="635" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">上电</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">Bootloader</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">检查标志</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">是否有新固件</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">校验 / 拷贝</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">CRC + 版本</text>
<text class="ts" x="585" y="82" text-anchor="middle" dominant-baseline="middle">重定位向量</text>
<text class="ts" x="585" y="101" text-anchor="middle" dominant-baseline="middle">VTOR / MSP</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">跳转 App</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">正常运行</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">向量表 · 栈指针 · CRC · 回滚，四件事缺一不可</text>
</svg>
<figcaption>图 1：Bootloader 的启动链路，任一步失败都应留在可恢复状态</figcaption>
</figure>

## 二、跳转的四步

```c
__disable_irq();
SCB->VTOR = APP_ADDR;              // 重定位向量表
__set_MSP(*(uint32_t*)APP_ADDR);   // 设置主栈指针
((void(*)(void))(*(uint32_t*)(APP_ADDR + 4)))();
```

次序不能乱：先关中断避免跳转途中被打断；最后才跳。跳转前把用到的外设反初始化，避免状态残留。

## 三、升级流程与回滚

1. App 收到升级命令，写入新固件到下载区并标记“待升级”；
2. 复位进入 Bootloader；
3. 校验新固件 CRC 与版本号；
4. 通过则拷贝到 App 区并清标志；失败则保持旧固件；
5. 跳转 App。

> [!CAUTION] 升级中断电
> 拷贝过程中掉电可能破坏 App 区。双区方案（A/B 槽位交替）能避免，代价是 Flash 占用翻倍。

## 四、OTA 的额外约束

无线升级还要考虑：分片传输的序号与重传、签名的验签、断点续传、升级窗口与电量检查。

签名验证必须在 Bootloader 里做；只在 App 里校验，攻击者绕过 App 就没用了。

## 例子：跳转到 App 前检查向量表

```c
uint32_t app_addr = 0x08004000;
if (((*(volatile uint32_t *)app_addr) & 0x2FFE0000) == 0x20000000) {
    __disable_irq();
    SCB->VTOR = app_addr;
    __set_MSP(*(volatile uint32_t *)app_addr);
    ((void (*)(void))(*(volatile uint32_t *)(app_addr + 4)))();
}
```

那个判断是在检查 App 的初始栈指针是否落在 RAM 范围内。若不检查就跳，App 区为空时会直接 HardFault，且很难定位。

## 深化：向量表偏移与链接脚本要对上

- App 链接脚本的起始地址必须与 Bootloader 跳转地址一致。
- 中断向量表未重定位时，程序看似能跑，但一进中断就跑飞。
- Bootloader 使用到的外设要在跳转前恢复默认状态。

> [!TIP] A/B 槽位最稳
> 能容忍升级中断电的方案，通常都靠两份固件加一个状态标记。

## 进阶：安全启动与防回滚

只校验 CRC 只能发现传输错误，防不住恶意固件。安全启动需要：

- 用非对称签名（如 Ed25519）验证固件，公钥固化在 Bootloader；
- 校验版本号，拒绝刷入更旧的固件（防回滚）；
- 关键字段放在受保护的 OTP 区域，运行时不可改。

验签本身很耗时，但只在启动时执行一次，可以接受。若 MCU 带硬件加密加速，优先使用；没有的话，选择轻量算法并固定栈使用。

最后要确保 Bootloader 自身不可被覆盖：通过选项字节写保护，把它所在的 Flash 扇区锁住。

## 常见坑

1. 跳转前没关中断
2. 向量表没重定位
3. 升级中途掉电没有回滚
4. 只在 App 里验签
5. App 链接地址与跳转地址不一致

## 自测题

> [!QUESTION] 跳转到 App 前必须做哪些事？
> 关中断、设置向量表偏移 VTOR、设置主栈指针 MSP、反初始化所用外设，最后跳转复位向量。

> [!QUESTION] 为什么升级要有回滚机制？
> 拷贝过程中掉电或新固件校验失败时，需要保留旧固件可用，否则设备变砖。

> [!QUESTION] 向量表没重定位会怎样？
> 程序可能正常运行，但中断到来时仍跳到 Bootloader 的向量表，造成跑飞或 HardFault。

> [!QUESTION] OTA 验签为什么必须在 Bootloader 里做？
> 只在 App 里验签时，攻击者可以绕过 App 直接加载未签名固件；启动阶段才是可信根。
