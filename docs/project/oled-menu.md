---
level: 进阶
tags: [项目, OLED, 菜单, 状态机, 人机交互]
summary: OLED 菜单系统：用状态机管理界面层级、用事件驱动刷新，避免按键扫描与显示刷新互相阻塞。
---

# OLED 菜单与人机交互

> [!ABSTRACT] 一句话版本
> - 菜单本质是一棵状态树：当前层级 + 光标位置 + 父节点，返回逻辑就清晰了。
> - 不要每轮全屏重绘：只在状态变化时刷新脏区域，降低 I2C/SPI 压力。
> - 按键事件要区分短按、长按与连续按，统一在一个输入模块里处理。

## 一、菜单数据结构

```c
typedef struct {
    const char **items;
    uint8_t count;
    uint8_t cursor;
    int parent;
} Menu;
```

每层菜单只存标题数组与父节点索引。进入子菜单时压栈，返回时出栈；不要在每个界面里写一份按键判断。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：菜单树与四个按键事件引起的状态转移">
<text class="th" x="380" y="30" text-anchor="middle">菜单就是一棵树，按键决定往哪走</text>
<rect class="b1" x="300" y="58" width="160" height="38" rx="8"/>
<text class="ts" x="380" y="77" text-anchor="middle" dominant-baseline="middle">主界面</text>
<line class="la" x1="380" y1="96" x2="380" y2="118" marker-end="url(#arr-a)"/>
<text class="ta" x="392" y="110" dominant-baseline="middle">ENTER</text>
<rect class="b2" x="180" y="120" width="150" height="38" rx="8"/>
<text class="ts" x="255" y="139" text-anchor="middle" dominant-baseline="middle">设置</text>
<rect class="b2" x="430" y="120" width="150" height="38" rx="8"/>
<text class="ts" x="505" y="139" text-anchor="middle" dominant-baseline="middle">查看数据</text>
<line class="la" x1="330" y1="139" x2="426" y2="139" marker-end="url(#arr-a)"/>
<text class="ta" x="378" y="128" text-anchor="middle">UP / DOWN</text>
<line class="la" x1="255" y1="158" x2="255" y2="180" marker-end="url(#arr-a)"/>
<rect class="b3" x="150" y="182" width="210" height="38" rx="8"/>
<text class="ts" x="255" y="201" text-anchor="middle" dominant-baseline="middle">设置 · 采样周期</text>
<rect class="bg" x="430" y="182" width="290" height="38" rx="8"/>
<text class="ts" x="575" y="201" text-anchor="middle" dominant-baseline="middle">BACK 一律回父节点，出栈即可</text>
<line class="la" x1="150" y1="201" x2="110" y2="201" marker-end="url(#arr-a)"/>
<text class="ts" x="104" y="201" text-anchor="end">BACK</text>
<rect class="bg" x="40" y="242" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="260" text-anchor="middle" dominant-baseline="middle">每层只存「标题数组 + 父节点」，进入压栈、返回出栈，四个事件走完全部逻辑</text>
<text class="ts" x="380" y="278" text-anchor="middle" dominant-baseline="middle">这样加一个菜单项只改数据表，不用再写一份按键判断——界面越多越划算</text>
</svg>
<figcaption>图 2：把菜单写成数据而不是代码。加菜单项时改的是表，不是 if-else</figcaption>
</figure>

这样做的好处在加功能时才体现出来：**加一个菜单项只改数据表，不用再写一份按键判断。**界面越多，省下的重复代码越多。

核心数据结构其实很小：

```c
typedef struct {
    const char *title;
    uint8_t     child_first;   // 子项在表里的起始下标
    uint8_t     child_count;
    void      (*action)(void); // 叶子节点才有
} menu_item_t;

uint8_t path[8];      // 当前路径，进入压栈、BACK 出栈
uint8_t depth;
```

四个事件走完全部逻辑：`UP/DOWN` 改当前层的选中下标，`ENTER` 压栈进子菜单（或者在叶子上执行 action），`BACK` 出栈。整个菜单引擎不到一百行，而且**和具体有哪些菜单完全解耦**。

> [!TIP] 菜单表放 const，省 RAM
> 菜单结构在运行时不会变，加 `const` 之后整张表留在 Flash 里，只有 `path` 和 `depth` 占 RAM。> 小 MCU 上这个差别很实在——几十个菜单项的表轻松上千字节。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：按键事件驱动菜单状态机，再由脏区域决定刷新范围">
<text class="ts" x="380" y="24" text-anchor="middle">菜单逻辑与显示驱动要分开</text>
<rect class="b1" x="25" y="68" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="120" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="155" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="315" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="475" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="625" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">按键</text>
<text class="ts" x="90" y="101" text-anchor="middle" dominant-baseline="middle">短按 / 长按</text>
<text class="ts" x="250" y="82" text-anchor="middle" dominant-baseline="middle">输入模块</text>
<text class="ts" x="250" y="101" text-anchor="middle" dominant-baseline="middle">产出事件</text>
<text class="ts" x="410" y="82" text-anchor="middle" dominant-baseline="middle">菜单状态机</text>
<text class="ts" x="410" y="101" text-anchor="middle" dominant-baseline="middle">层级 / 光标</text>
<text class="ts" x="565" y="82" text-anchor="middle" dominant-baseline="middle">脏区域</text>
<text class="ts" x="565" y="101" text-anchor="middle" dominant-baseline="middle">局部刷新</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">OLED</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">状态树 · 事件化输入 · 脏区域刷新，是三个关键设计</text>
</svg>
<figcaption>图 1：按键事件驱动菜单状态机，再由脏区域决定刷新范围</figcaption>
</figure>

## 二、输入事件化

按键模块输出三类事件：`KEY_UP`、`KEY_DOWN`、`KEY_ENTER`、`KEY_BACK`，并额外输出短按/长按标记。

长按加速滚动、短按确认，这些规则放在输入模块，菜单逻辑只消费事件。

## 三、刷新策略

| 变化 | 刷新方式 |
| --- | --- |
| 光标移动 | 只重绘两行 |
| 数值变化 | 重绘数值区域 |
| 进入/退出菜单 | 全屏重绘 |

全屏重绘在 128×64 单色屏上代价不小，尤其走软件 I2C 时。用脏标记记录需要刷新的区域。

代价有多大，算一下就知道：

```text
128×64 单色 = 1024 字节显存
软件 I2C 按 100 kHz 算，每字节 9 个时钟（8 位 + ACK）
1024 × 9 / 100k ≈ 92 ms —— 一秒钟连 11 帧都刷不到
```

所以**全屏重绘只能用在切换界面时**，日常的光标移动、数值更新必须只重绘那一小块。只刷两行 16×128 的区域就是 256 字节，约 23 ms，手感立刻不一样。

把 I2C 提到 400 kHz 还能再快四倍，但软件模拟很难稳定跑到那个速度——**这也是显示刷新值得用硬件 I2C 甚至 SPI 的原因**，OLED 走 SPI 时刷全屏只要几毫秒。

> [!TIP] 脏标记按区域而不是按像素
> 维护一个「哪几行需要重画」的位图就够了，不用精细到像素。粒度太细时，计算该刷哪些像素的开销反而超过了多刷几行的开销。

## 四、可测试性

把菜单逻辑与显示驱动分离：菜单状态可以在 PC 上用假屏幕跑单测，显示驱动只负责把「要显示的文本」画出来。

> [!TIP] 先做纯文本模拟
> 在串口上打印菜单状态树，确认层级与返回逻辑正确，再接OLED。

## 例子：菜单状态机的一次转移

当前状态 `MENU_MAIN`，光标在「设置」上，收到 `KEY_ENTER`：

```c
case MENU_MAIN:
    if (ev == EV_ENTER && cursor == 1) {
        stack_push(MENU_MAIN);
        state = MENU_SETTING;
        cursor = 0;
        dirty = 1;
    }
    break;
case MENU_SETTING:
    if (ev == EV_BACK) {
        state = stack_pop();
        dirty = 1;
    }
    break;
```

`dirty=1` 触发局部重绘。如果按下后界面没变化，先用串口打印 `state` 和 `ev`，确认状态机是否收到事件。

## 深化：返回逻辑要统一

- 所有子菜单共享一个返回事件处理，不要每个界面各写一份。
- 根菜单再按返回可以忽略或进入休眠，行为要一致。
- 光标越界要回绕或停住，二选一，不要有时回绕有时停住。

> [!TIP] 显示慢先看刷新范围
> OLED 卡顿通常不是屏幕问题，而是每轮都在全屏重绘。

## 进阶：可访问性与防误触

菜单做到进阶要处理三类边界：

- **长按/连按**：同一个事件持续 500 ms 后进入加速滚动，避免用户按几十次；
- **误触保护**：危险操作（恢复出厂、清除数据）要求二次确认或按住 2 秒；
- **状态提示**：正在处理时显示进度或禁用输入，防止重复提交。

数据驱动的做法是把菜单定义成常量数组，运行时只维护 `state` 与 `cursor`。这样换屏幕或改语言不用改逻辑。

## 常见坑

1. 每个菜单页面各写一份按键判断
2. 按键不区分短按长按
3. 每轮全屏重绘
4. 菜单状态与显示代码耦合
5. 光标越界未处理

## 自测题

> [!QUESTION] 菜单为什么要建成状态树？
> 用当前层级、光标和父节点表达位置，进入/返回逻辑统一，不用在每个页面重复写按键判断。

> [!QUESTION] 按键事件化有什么好处？
> 短按/长按/连按规则集中在输入模块，菜单逻辑只消费语义事件，便于测试与复用。

> [!QUESTION] 为什么要做局部刷新？
> 全屏重绘在软件 I2C 或 SPI 上开销明显；只刷新变化的区域能显著降低总线压力。

> [!QUESTION] 如何测试菜单逻辑？
> 把菜单状态机与显示驱动分离，用假屏幕或串口打印状态树，在 PC 上先验证层级和返回逻辑。
