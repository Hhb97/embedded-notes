---
level: 进阶
tags: [步进电机, A4988, ULN2003, 细分, 加减速, 失步]
summary: 步进电机的步距角、拍序、细分与驱动器接线，脉冲到距离的换算，以及梯形加减速的步间隔计算与失步排查。
---

# 步进电机：驱动、细分与加减速

> [!ABSTRACT] 一句话版本
> - 步进电机是「一个脉冲转一小步」的开环执行器：速度由脉冲频率决定，位置由脉冲个数决定，但没有任何反馈，丢了步 MCU 不知道。
> - 驱动的核心是给两相线圈按拍序轮流通电；细分就是让两相电流按正弦、余弦变化，换来更平滑，而不是等比提升的精度。
> - 脉冲频率不能从零直接跳到目标值：要有梯形（加速、匀速、减速）曲线，否则在起跳频率以上必然失步或堵转。

## 一、它为什么能「一步一步」转

电机里有两部分：定子上绕着线圈，转子是永磁体加齿。给某一相线圈通电，转子的齿就被吸到与该相磁极对齐的位置；换成下一相通电，转子再转到新的平衡位置。每换一次通电状态转过的角度就是**步距角**。

常见的两相混合式步进电机步距角是 **1.8°**，转一圈 360° ÷ 1.8° = **200 步**；也有 0.9° 的，一圈 **400 步**。永磁转子即使断电也有微弱的定位力矩（detent torque），所以断电后轴并非完全自由，但这点力矩顶不住真正的负载。

> [!NOTE] 脉冲频率就是转速
> 转速（r/s）= 步频 f_step ÷ 每圈步数。200 步/圈的电机，步频 200 Hz 就是 1 r/s = 60 r/min。位置则是脉冲个数乘步距角。

## 二、两种最常见的组合

| 项目 | 28BYJ-48 + ULN2003 | NEMA17 + A4988 / DRV8825 |
| --- | --- | --- |
| 电机类型 | 单极性（unipolar），5 线 | 双极性（bipolar），4 线 |
| 供电 | 5 V | 电机侧 8～35 V 量级（以驱动板资料为准） |
| 驱动方式 | ULN2003 只是 7 路达林顿阵列，MCU 自己输出拍序 | 驱动芯片自带拍序和斩波限流，MCU 只给 STEP / DIR |
| 减速 | 内置减速箱，约 64:1 | 通常直驱 |
| 每圈步数 | 约 4096 半步 / 输出轴圈 | 200 步 × 细分 |
| 适合 | 学习、指针、小玩具，力矩小 | 3D 打印、小型滑台，力矩大 |

28BYJ-48 的数字要解释一下：转子一圈是 64 个半步（32 个全步），再经约 64:1 的减速箱，所以常说输出轴一圈 **4096 个半步**。但齿轮箱实际减速比有测量报告说是 63.68:1，因此 4096 只能当近似值；做角度精确的指针时要自己标定。

这颗电机的 5 根线里，中间那根红线接 5 V，其余四根接 ULN2003 的输出。ULN2003 只是低边开关，线圈的反向电动势靠芯片内的续流二极管吸收，原理和[继电器与电机驱动电路](#/circuit/driver)里讲的是同一件事。

## 三、拍序：波形驱动、全步、半步

设四个线圈端（对单极性电机）按顺序记作 A、B、A'、B'。把它们依次通电，就是图 1 的八拍序列。

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 1：四个线圈的半步八拍通电序列波形">
<text class="th" x="380" y="24" text-anchor="middle">半步八拍：每拍转半个全步，8 拍一个电周期</text>
<text class="ts" x="148" y="52" text-anchor="middle">1</text>
<text class="ts" x="223" y="52" text-anchor="middle">2</text>
<text class="ts" x="298" y="52" text-anchor="middle">3</text>
<text class="ts" x="373" y="52" text-anchor="middle">4</text>
<text class="ts" x="448" y="52" text-anchor="middle">5</text>
<text class="ts" x="523" y="52" text-anchor="middle">6</text>
<text class="ts" x="598" y="52" text-anchor="middle">7</text>
<text class="ts" x="673" y="52" text-anchor="middle">8</text>
<line class="ld" x1="110" y1="64" x2="110" y2="262"/>
<line class="ld" x1="185" y1="64" x2="185" y2="262"/>
<line class="ld" x1="260" y1="64" x2="260" y2="262"/>
<line class="ld" x1="335" y1="64" x2="335" y2="262"/>
<line class="ld" x1="410" y1="64" x2="410" y2="262"/>
<line class="ld" x1="485" y1="64" x2="485" y2="262"/>
<line class="ld" x1="560" y1="64" x2="560" y2="262"/>
<line class="ld" x1="635" y1="64" x2="635" y2="262"/>
<line class="ld" x1="710" y1="64" x2="710" y2="262"/>
<text class="tb" x="70" y="87" text-anchor="middle" dominant-baseline="middle">A</text>
<line class="la" x1="110" y1="76" x2="260" y2="76"/>
<line class="la" x1="260" y1="76" x2="260" y2="98"/>
<line class="la" x1="260" y1="98" x2="635" y2="98"/>
<line class="la" x1="635" y1="98" x2="635" y2="76"/>
<line class="la" x1="635" y1="76" x2="710" y2="76"/>
<text class="tb" x="70" y="137" text-anchor="middle" dominant-baseline="middle">B</text>
<line class="la" x1="110" y1="148" x2="185" y2="148"/>
<line class="la" x1="185" y1="148" x2="185" y2="126"/>
<line class="la" x1="185" y1="126" x2="410" y2="126"/>
<line class="la" x1="410" y1="126" x2="410" y2="148"/>
<line class="la" x1="410" y1="148" x2="710" y2="148"/>
<text class="tb" x="70" y="187" text-anchor="middle" dominant-baseline="middle">A'</text>
<line class="la" x1="110" y1="198" x2="335" y2="198"/>
<line class="la" x1="335" y1="198" x2="335" y2="176"/>
<line class="la" x1="335" y1="176" x2="560" y2="176"/>
<line class="la" x1="560" y1="176" x2="560" y2="198"/>
<line class="la" x1="560" y1="198" x2="710" y2="198"/>
<text class="tb" x="70" y="237" text-anchor="middle" dominant-baseline="middle">B'</text>
<line class="la" x1="110" y1="248" x2="485" y2="248"/>
<line class="la" x1="485" y1="248" x2="485" y2="226"/>
<line class="la" x1="485" y1="226" x2="710" y2="226"/>
<rect class="bg" x="40" y="274" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">波形驱动：只取 1、3、5、7 拍，单相通电，力矩小；全步（两相同时导通）：只取 2、4、6、8 拍，力矩最大</text>
<text class="ts" x="380" y="310" text-anchor="middle" dominant-baseline="middle">半步：8 拍全用，单相与双相交替，分辨率翻倍，但力矩一拍大一拍小</text>
</svg>
<figcaption>图 1：高电平表示该线圈通电。每拍的通电状态依次沿 A→B→A'→B' 移动，反过来排就是反转</figcaption>
</figure>

对应的位码表（bit0～bit3 依次是 A、B、A'、B'）：

| 拍 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 通电 | A | A+B | B | B+A' | A' | A'+B' | B' | B'+A |
| 位码 | 0x01 | 0x03 | 0x02 | 0x06 | 0x04 | 0x0C | 0x08 | 0x09 |

```c
// 半步拍序表：bit0..3 = A B A' B'，直接写到驱动 ULN2003 的四个 IO
static const uint8_t HALF[8] = {0x01,0x03,0x02,0x06,0x04,0x0C,0x08,0x09};
static uint8_t phase;                      // 当前拍号 0..7

void step_once(int dir)                    // dir > 0 正转，否则反转
{
    phase = (phase + (dir > 0 ? 1 : 7)) & 7;   // +1 或 -1，模 8
    gpio_write_port(COIL_PORT, HALF[phase]);   // gpio_write_port：示意，一次写四个脚
}

void coils_off(void) { gpio_write_port(COIL_PORT, 0); }   // 停止后释放，省电防热
```

> [!WARNING] 电机只抖不转，先查相序
> IN1～IN4 与线圈的对应关系取决于板子和接线，顺序错了电机会抖动、嗡嗡响而不转。把拍序表的位序换一换，或者用万用表测线圈阻值找出同一相的两根线，再按以实物为准的顺序配置。

### 细分：用电流比例插值

全步和半步只有「通电」或「不通电」两种状态。**细分**（microstepping）让两相电流按正弦和余弦变化：A 相电流 ∝ cos θ，B 相 ∝ sin θ，合成磁场方向就可以停在两个全步之间的任意位置。1/16 细分就是把一个全步拆成 16 份。

细分的好处是转动更平滑、噪声和共振都小一些；它**不会**把定位精度同比提高 16 倍：越细的微步，每一步产生的增量力矩越小，负载稍大就推不动，微步位置的实际误差跟电机和负载有关。把它理解成「更顺滑」比理解成「更精确」更稳妥。

## 四、驱动器接线：STEP / DIR / EN 与限流

NEMA17 这类双极性电机用 A4988、DRV8825 这类驱动板。MCU 一侧只有三根常用信号，其余交给驱动芯片的内部译码器和斩波器：

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：MCU、步进驱动器、电机与两路电源的连接关系">
<rect class="b2" x="30" y="16" width="140" height="34" rx="8"/>
<text class="ts" x="100" y="33" text-anchor="middle" dominant-baseline="middle">3.3 V / 5 V 逻辑</text>
<rect class="b3" x="300" y="16" width="170" height="34" rx="8"/>
<text class="ts" x="385" y="33" text-anchor="middle" dominant-baseline="middle">电机电源 12～24 V</text>
<line class="l" x1="385" y1="50" x2="385" y2="70" marker-end="url(#arr)"/>
<text class="ts" x="395" y="60" text-anchor="start" dominant-baseline="middle">VMOT + 100 µF</text>
<line class="l" x1="100" y1="50" x2="100" y2="90" marker-end="url(#arr)"/>
<rect class="b1" x="30" y="90" width="140" height="120" rx="9"/>
<text class="tb" x="100" y="112" text-anchor="middle" dominant-baseline="middle">MCU</text>
<text class="ts" x="100" y="145" text-anchor="middle" dominant-baseline="middle">定时器产生脉冲</text>
<text class="ts" x="100" y="170" text-anchor="middle" dominant-baseline="middle">GPIO 给方向</text>
<text class="ts" x="100" y="195" text-anchor="middle" dominant-baseline="middle">GPIO 给使能</text>
<line class="l" x1="170" y1="110" x2="300" y2="110" marker-end="url(#arr)"/>
<line class="l" x1="170" y1="150" x2="300" y2="150" marker-end="url(#arr)"/>
<line class="l" x1="170" y1="190" x2="300" y2="190" marker-end="url(#arr)"/>
<text class="tm" x="235" y="101" text-anchor="middle">STEP</text>
<text class="tm" x="235" y="141" text-anchor="middle">DIR</text>
<text class="tm" x="235" y="181" text-anchor="middle">EN</text>
<rect class="b5" x="300" y="70" width="170" height="160" rx="9"/>
<text class="tb" x="385" y="94" text-anchor="middle" dominant-baseline="middle">A4988 / DRV8825</text>
<text class="ts" x="385" y="124" text-anchor="middle" dominant-baseline="middle">STEP 上升沿走一步</text>
<text class="ts" x="385" y="149" text-anchor="middle" dominant-baseline="middle">MS 引脚选细分</text>
<text class="ts" x="385" y="174" text-anchor="middle" dominant-baseline="middle">Vref 设电流上限</text>
<text class="ts" x="385" y="199" text-anchor="middle" dominant-baseline="middle">EN 低电平才输出</text>
<line class="l" x1="470" y1="110" x2="600" y2="110"/>
<line class="l" x1="470" y1="140" x2="600" y2="140"/>
<line class="l" x1="470" y1="170" x2="600" y2="170"/>
<line class="l" x1="470" y1="200" x2="600" y2="200"/>
<text class="ts" x="535" y="102" text-anchor="middle">A+</text>
<text class="ts" x="535" y="132" text-anchor="middle">A-</text>
<text class="ts" x="535" y="162" text-anchor="middle">B+</text>
<text class="ts" x="535" y="192" text-anchor="middle">B-</text>
<rect class="b4" x="600" y="90" width="130" height="130" rx="9"/>
<text class="tb" x="665" y="125" text-anchor="middle" dominant-baseline="middle">步进电机</text>
<text class="ts" x="665" y="155" text-anchor="middle" dominant-baseline="middle">两相四线</text>
<text class="ts" x="665" y="180" text-anchor="middle" dominant-baseline="middle">1.8° / 步</text>
<rect class="bg" x="40" y="254" width="680" height="62" rx="9"/>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">三处 GND 必须连在一起：MCU、驱动板、电机电源</text>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">VMOT 旁电解电容要靠近引脚；电机只能断电后插拔，带电插拔会击穿驱动芯片</text>
</svg>
<figcaption>图 2：MCU 只发三根控制线；电机电流由驱动芯片斩波产生，限流值靠 Vref 设定</figcaption>
</figure>

- **STEP**：每个上升沿走一个微步（步数由 MS 引脚决定）。高、低电平都有最小宽度（量级是 1～2 µs，以所用芯片手册为准），MCU 输出 50% 占空比的方波通常没有问题。
- **DIR**：方向电平，要在 STEP 沿之前稳定，改方向后留几微秒。
- **EN**：低电平有效，拉高则输出全部关闭，电机失去保持力矩。

A4988 的 MS1～MS3 对应关系（按 Pololu 的资料）：

| MS1 | MS2 | MS3 | 细分 |
| --- | --- | --- | --- |
| L | L | L | 全步 |
| H | L | L | 1/2 |
| L | H | L | 1/4 |
| H | H | L | 1/8 |
| H | H | H | 1/16 |

DRV8825 的引脚叫 M0～M2，最高到 1/32，真值表和 A4988 不同，千万不要照搬。

> [!CAUTION] 电容与热插拔
> 驱动板的 VMOT 与 GND 之间要跨一只 **100 µF 电解电容**（离引脚越近越好），吸收电机的回馈电压和电源跌落。**绝不要在通电时插拔电机**：线圈电流被突然切断，电感会把高压顶到驱动芯片上，A4988 一次就能烧。

**电流怎么设**：驱动芯片检测电阻两端的电压，与 Vref 比较来斩波。按 Pololu 对 A4988 的说明，I_max = Vref / (8 × R_sense)。检测电阻依板子版本而定，**请先看你手上这块板的 R_sense 标注**：若是 0.068 Ω，要 1.0 A 就需 Vref = 1.0 × 8 × 0.068 = 0.544 V。DRV8825 的系数不同，以其资料为准。设置方法是：调板上电位器，用万用表量 Vref（对地），再按电机额定相电流的 70%～100% 取值，之后看温升。

## 五、速度、距离与脉冲来源

速度由步频决定，距离由脉冲个数决定，所以脉冲的发生方式就是软件设计的关键：

| 方式 | 做法 | 适合 | 代价 |
| --- | --- | --- | --- |
| 定时器中断翻转 IO | 每个半周期进一次 ISR，改 ARR 变速 | 步频不高（几 kHz），逻辑最灵活 | CPU 负担随步频线性上升 |
| 定时器 PWM / 比较输出 | 硬件直接出 STEP，用计数中断统计步数 | 步频高、多轴并行 | 变速要更新 ARR，需保证更新时机，以所用芯片手册为准 |
| 延时循环 | 忙等 | 仅用于调试 | 阻塞，不要用于产品 |

STEP 只关心上升沿和最小脉宽，所以一般用定时器的比较输出出方波，更新中断里给下一步的周期重装 ARR，计数够了关输出。定时器 PWM 的配置参见[定时器：PWM 与输入捕获](#/stm32/timer)。在 ISR 里只做「更新周期、步数加一」，不要打印、不要长时间占用，规则见[中断服务程序设计](#/rtos/isr-design)。

## 六、加减速：为什么不能一步跳到目标频率

电机有一个**起跳频率**（start-stop frequency）：从静止起步时，转子惯性加上负载惯量，决定了能直接跟上的最高脉冲频率。步频超过它，转子来不及跟随磁场，就会丢步或原地抖动。要想转得更快，就必须逐步提高步频；停止同理，不能在高速时突然断脉冲，否则转子冲过头。

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 3：梯形加减速的步频与时间曲线">
<text class="ts" x="80" y="26" text-anchor="start">步频 f_step</text>
<line class="l" x1="80" y1="230" x2="80" y2="38" marker-end="url(#arr)"/>
<line class="l" x1="80" y1="230" x2="710" y2="230" marker-end="url(#arr)"/>
<text class="ts" x="714" y="244" text-anchor="end">t</text>
<line class="ld" x1="80" y1="70" x2="240" y2="70"/>
<text class="ts" x="74" y="70" text-anchor="end" dominant-baseline="middle">4000</text>
<line class="ld" x1="80" y1="200" x2="132" y2="200"/>
<text class="ts" x="74" y="200" text-anchor="end" dominant-baseline="middle">起跳</text>
<line class="ld" x1="240" y1="70" x2="240" y2="230"/>
<line class="ld" x1="520" y1="70" x2="520" y2="230"/>
<line class="la" x1="80" y1="200" x2="240" y2="70"/>
<line class="la" x1="240" y1="70" x2="520" y2="70"/>
<line class="la" x1="520" y1="70" x2="680" y2="200"/>
<line class="la" x1="680" y1="200" x2="680" y2="230"/>
<line class="la" x1="80" y1="200" x2="80" y2="230"/>
<text class="tb" x="160" y="248" text-anchor="middle" dominant-baseline="middle">加速段</text>
<text class="tb" x="380" y="248" text-anchor="middle" dominant-baseline="middle">匀速段</text>
<text class="tb" x="600" y="248" text-anchor="middle" dominant-baseline="middle">减速段</text>
<text class="ts" x="380" y="52" text-anchor="middle" dominant-baseline="middle">v_max = 4000 步/s（周期 250 µs）</text>
<text class="ts" x="160" y="150" text-anchor="middle" dominant-baseline="middle">斜率 = 加速度 a</text>
<text class="ts" x="600" y="150" text-anchor="middle" dominant-baseline="middle">对称，提前开始</text>
<rect class="bg" x="40" y="272" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="290" text-anchor="middle" dominant-baseline="middle">曲线下的面积 = 总步数：加速段步数 n = v²/(2a)，减速段步数相同</text>
<text class="ts" x="380" y="308" text-anchor="middle" dominant-baseline="middle">总步数不够长时退化成三角形：没有匀速段，到不了 v_max 就开始减速</text>
</svg>
<figcaption>图 3：梯形加减速。起跳频率不为零；减速必须在到位之前提前开始</figcaption>
</figure>

恒定加速度下，速度与步数满足 v² = 2·a·n（单位：步/s、步/s²、步），第 n 步的时刻 t_n = √(2n/a)，所以相邻两步的间隔：

c_n = t_(n+1) − t_n，c_0 ≈ √(2/a)

每一步都开方、除法对小 MCU 太重。David Austin 在 *Generate stepper-motor speed profiles in real time*（2004）里给出一个整数友好的递推：

c_n = c_(n−1) − 2·c_(n−1) / (4n + 1)，首步 c_0 ≈ 0.676 · √(2/a)

c 是步间隔，单位取定时器 tick（比如 1 MHz 时 1 tick = 1 µs）。n 为正是加速；到巡航阶段 c 保持在 c_min 不再变；进入减速段令 n 变成负数（n = −剩余步数），同一公式使 c 逐步变大，**不需要另一套公式**。

```c
typedef struct { int32_t c, c_min, n; uint32_t i, total; } ramp_t;
// c: 当前步间隔(tick)；n: >0 加速，<0 减速；i: 已走步数；初始 n=0, c=c0, i=0

// 每走完一步，在定时器更新中断里调一次，返回下一步的间隔；0 表示到位
uint32_t ramp_next(ramp_t *r)
{
    if (r->i >= r->total) return 0;
    uint32_t left = r->total - r->i++;            // 本步之前剩余步数
    if (r->n > 0 && left <= (uint32_t)r->n)       // 剩余 <= 已加速步数：转入减速
        r->n = -(int32_t)left;
    else if (r->n < 0)       r->n++;              // 减速中，n 向 0 靠拢
    else if (r->c > r->c_min) r->n++;             // 还在加速
    else { r->c = r->c_min; return r->c; }        // 巡航，间隔不变
    r->c -= (2 * r->c) / (4 * r->n + 1);          // n<0 时分母为负，c 变大
    return (uint32_t)r->c;
}
```

整数除法的截断误差会累积，Austin 的文章里有保留余数的改进写法；对一般应用，把 tick 取得足够细（1 MHz 以上）就够用。调试时先在 PC 上打印整条 c_n 曲线，与 √ 公式比较，再上板。

S 曲线（梯形的加速度也做平滑，即「加加速度」受限）能进一步减小启停时的机械冲击和共振，代价是算法更复杂，通常用查表实现。普通小滑台和打印机，梯形就够了。

## 例子：丝杠滑台走 200 mm

条件：丝杠导程 8 mm/圈，电机 1.8°（200 步/圈），驱动器 1/16 细分。

```text
每圈微步数   = 200 × 16 = 3200 步
每步位移     = 8 mm ÷ 3200 = 0.0025 mm（2.5 µm）
走 200 mm    = 200 ÷ 0.0025 = 80000 步
步频 4 kHz   → 转速 4000 ÷ 3200 = 1.25 r/s → 速度 = 1.25 × 8 = 10 mm/s
设加速度 a = 8000 步/s²（= 20 mm/s²）
加速段：时间 v/a = 4000/8000 = 0.5 s，步数 n = v²/(2a) = 1000 步 = 2.5 mm
首步间隔 c_0 ≈ 0.676 × √(2/8000) = 10.7 ms（约 94 Hz）
巡航间隔 c_min = 1/4000 = 250 µs
总时间 = 0.5 + (80000 − 2000)/4000 + 0.5 = 20.5 s
```

验证做法：在丝杠上贴胶带做标记，让 MCU 走整数圈（3200 步 × N）后停止，若标记回到原位说明没丢步；再让它往返 100 次，回零位置有漂移就说明有丢步。注意 1/16 微步每步 2.5 µm 是**理论**分辨率，机械间隙和负载变形决定实际精度，不要把它写进精度指标。

## 深化：开环意味着丢了步没人知道

步进电机没有位置反馈。MCU 数了 80000 个脉冲，只表示「发出了 80000 个脉冲」，不表示电机真的转了这么多。失步的常见原因：

- **力矩随转速下降**：线圈有电感，电流上升需要时间。以 L = 3 mH、I = 1 A（举例，以电机手册为准）估算，电流从 0 升到 1 A 约需 L·I/V = 3 mH × 1 A / 24 V = 125 µs；若电源只有 12 V，要 250 µs，几乎占满 4 kHz 的整个步间隔，电流达不到设定值，力矩变小。转速越高，反电动势也越大。所以提高速度的办法之一是提高供电电压（驱动器限流，电机不会超流）。
- **共振**：每步转子会过冲振荡，步频撞上固有频率时振幅叠加，通常出现在每秒几十到几百全步的中低速区，表现为嗡嗡响、突然堵转。对策是快速越过这个区间、用细分，或在机械上加阻尼。
- **加速太猛或负载突变**：加速度超出电机在该转速下能提供的力矩，就丢步。

要根除，就上闭环：带编码器的闭环步进，或者改用伺服；成本和调试复杂度会上升，参考[电机控制与 PID 小车](#/project/motor-pid)里「有反馈」和「没有反馈」的差别。

## 进阶：归零、保持电流与发热

- **归零（homing）**：开环系统上电后不知道自己在哪，要靠限位开关定零点。常用的两段法：高速靠近开关，碰到后反向退出，再以很低的速度重新碰一次，用这次触发点定零；慢速保证重复性，并对开关做去抖。部分带 StallGuard 之类功能的驱动芯片（如 TMC 系列）可以做无传感器堵转检测，可靠性和精度有限，以所用芯片手册为准。
- **保持电流**：停下后线圈仍通着额定电流，这就是保持力矩的来源，也是发热的来源。若没有自动降流功能，要么让 EN 保持有效（发热、噪声），要么关闭输出（会失去保持力矩，垂直轴会掉）。有些驱动芯片带自动降流；否则可以在停止一段时间后降低 Vref，实现要看硬件。
- **发热**：电机表面烫手（几十摄氏度到 80 ℃ 量级）在步进电机上很常见，具体允许温升以电机手册为准；驱动芯片则靠散热片和 EN，并避免把 Vref 调到超过额定电流。

## 常见坑

1. 通电插拔电机，驱动芯片当场损坏。
2. VMOT 旁没有大电解电容，电机一制动驱动芯片就复位或损坏。
3. 没看自己板子的 R_sense 就套用公式，Vref 调高了，电机和驱动器烫手。
4. 一上来用目标频率发脉冲，电机啸叫但不转。
5. 减速没有提前开始，在终点前 n 步才开始，到位前来不及降速，过冲或丢步。
6. 拍序与接线不匹配，电机抖动不转；DIR 改变后紧接着发 STEP，方向沿太近。
7. 把微步当精度：1/16 细分后每步 2.5 µm，不等于定位精度 2.5 µm。

## 自测题

> [!QUESTION] 1.8° 步进电机在 1/16 细分下，一圈需要多少个脉冲？
> 200 × 16 = 3200 个。每个脉冲转 1.8° ÷ 16 = 0.1125°。

> [!QUESTION] 导程 8 mm 的丝杠，3200 步/圈，要以 10 mm/s 前进，步频应是多少？
> 10 mm/s ÷ 8 mm/圈 = 1.25 r/s，再乘以 3200 步/圈 = 4000 Hz，即步间隔 250 µs。

> [!QUESTION] 为什么不能从 0 直接跳到 4 kHz 步频？
> 转子和负载有惯性，起跳频率以上无法跟上旋转磁场，会失步或堵转；必须用加速曲线逐步提高频率，并在到位前提前减速。

> [!QUESTION] 驱动板上 R_sense = 0.068 Ω，要把 A4988 的限流设为 1 A，Vref 调多少？
> 按 I_max = Vref / (8 × R_sense)，Vref = 1 × 8 × 0.068 = 0.544 V。公式依 Pololu 资料，换了板子要先核对 R_sense。

> [!QUESTION] 为什么说细分提高的是平滑度而不是同比提高精度？
> 越细的微步增量力矩越小，负载稍大就推不动；实际位置误差由电机、负载和机械间隙决定，所以不能把 1/16 细分的理论步距当成定位精度。
