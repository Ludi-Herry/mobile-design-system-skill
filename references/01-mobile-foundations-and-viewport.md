# 01 移动端设计基石：视口、安全区与触控物理法则 (Mobile Foundations & Viewport)

移动端与桌面 Web 的根本物理差异在于**触控介质（手指而非鼠标指针）**、**有限视口**以及**硬件异形屏幕（刘海、打孔、灵动岛、底部操作指示条）**。任何脱离物理特性的代码生成都会直接导致严重的交互灾难。

## 顶层极简主义与三效协同哲学 (UX × DX × AX)

1. **The Linear / Apple Notes Standard**：追求极致纯粹的简单目的、简单架构、简单设计、简单实现；删除所有多余标语、辅助文本与次要标签，让布局本身发挥解释作用。若页面必须依赖解释文字才合理，直接重构布局。
2. **UX × DX × AX 三效协同**：每个设计或技术决策必须同时提升用户体验 (UX)、开发者体验 (DX) 与智能体体验 (AX)，通过全局 Design Token 变量体系与组件语义 Do/Don't 范例保证 AI 协同永不走样。

---

## 一、画布定义与多密度分辨率换算 (Canvas & Density)

移动端设计必须严格基于**逻辑点（pt / dp）**进行，严禁直接使用物理像素（px）进行固定尺寸开发。

### 1. 标准画布基线表

| 平台 / 机型代表 | 逻辑画布尺寸 (pt / dp) | 渲染倍率 | 物理像素 (px) | 适用场景 |
| --- | --- | --- | --- | --- |
| **通用小程序 / 经典基准** | 375 × 667 / 812 | @2x | 750 × 1334 / 1624 | 微信小程序官方基线、经典开发兼容、轻量 H5 |
| **主流 iOS (iPhone 13-16)** | 390 × 844 / 393 × 852 | @3x | 1170 × 2532 / 1179 × 2556 | 当前现存主流 iPhone 普及机型 |
| **最新 iOS (iPhone 16/17 Pro)** | 402 × 874 / 440 × 956 | @3x | 1206 × 2622 / 1320 × 2868 | 现代新项目、设计系统旗舰级组件库基线 |
| **标准 Android (Material 3)** | 360 × 800 / 412 × 915 | xxhdpi (3x) | 1080 × 2400 / 1236 × 2745 | Android 主流机型开发与界面设计基线 |

### 2. 单位使用铁律
- **布局间距与容器尺寸**：iOS 使用 `pt`，Android 使用 `dp`，移动端 Web / H5 优先使用基于 `rem`、`viewport (vw/vh)` 或 `Tailwind` 标准步进。
- **字体尺寸**：Android 必须使用 `sp`（可随系统字体大小缩放设置自适应），iOS 使用 `pt` 并支持 Dynamic Type 动态字阶。
- **1px 物理边框**：在 @2x、@3x 高清屏上，`1px` 会渲染为 2 到 3 个物理像素的粗线。必须采用移动端专属的 0.5px 微边框配方。

---

## 二、安全区避让规范 (Safe Area Insets)

异形屏幕（刘海屏、灵动岛、打孔屏、底部 Home Bar）决定了内容不能撑满物理屏幕边缘。

### 1. 硬件尺寸基线
- **顶部状态栏 (Status Bar)**：
  - iOS 经典直面屏：20pt
  - iOS 刘海屏 / 挖孔屏：44pt – 50pt
  - iOS 最新灵动岛旗舰系统：54pt – 62pt
  - Android 标准机型：24dp – 36dp
- **顶部导航栏 (NavigationBar / TopAppBar)**：
  - iOS 标准导航栏高：44pt
  - Android Material 3 顶部栏高：56dp 或 64dp
- **底部安全操作指示条 (Home Indicator)**：
  - iOS 刘海及全面屏固定高度：34pt（横屏时为 21pt）
  - Android 手势横条区域：16dp – 24dp（传统三键导航栏为 48dp – 56dp）
- **底部标签栏 (TabBar / BottomNavigation)**：
  - iOS 官方高度：83pt（由 49pt 按钮操作区 + 34pt 底部安全区组成）
  - Android 官方高度：80dp（含触控热区与文字指示）

### 2. 现代工程标准避让配方 (CSS Safe Area)

```css
/* 根视口声明必须包含 viewport-fit=cover */
/* <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover"> */

/* 顶部安全区内边距（避免内容被状态栏/灵动岛遮挡） */
.safe-top {
  padding-top: max(20px, env(safe-area-inset-top));
}

/* 底部安全区内边距（避免操作被 Home Bar 遮挡并防止手滑退到桌面） */
.safe-bottom {
  padding-bottom: max(16px, env(safe-area-inset-bottom));
}

/* 底部常驻悬浮按钮 (Fixed CTA Button) 避让 */
/* 注意（输入框专题）：viewport-fit=cover 铺满整屏后，贴底栏必与 Home Indicator 重叠；
   safe-area-inset 只是硬件避让量，必须与原有内容边距叠加（calc），不可替代 margin/padding */
.fixed-bottom-cta {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 12px 16px;
  padding-bottom: calc(12px + env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(226, 232, 240, 0.7);
}
```

---

## 三、触控热区与费茨法则 (Touch Target & Fitts's Law)

手指的生理接触面是一个面积约为 8mm–10mm 的不规则椭圆。**视觉元素小不等于触控热区小**。

### 1. 平台最小触控热区要求
- **Apple iOS HIG 规范**：最小可交互点击区域必须 $\ge 44 \times 44\text{ pt}$。
- **Google Android Material 规范**：最小可交互点击区域必须 $\ge 48 \times 48\text{ dp}$。
- **两触控项安全间距**：相邻的可点击对象边缘之间必须保持至少 **8pt / 8dp** 的留白，防止误触。

### 2. 小图标热区外扩配方
当视觉设计需要一个 16px 或 20px 的微小图标（如返回箭头、关闭叉号、清除搜索框图标）时，严禁将容器尺寸锁死在 16px。采用以下两种手段扩大触控面：

```css
/* 方案 A：容器保留 44px 热区，内部居中对齐小图标 */
.touch-target {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 方案 B：伪元素向外扩张热区（保持原有布局紧凑） */
.expand-touch-area {
  position: relative;
}
.expand-touch-area::after {
  content: "";
  position: absolute;
  top: -10px;
  bottom: -10px;
  left: -10px;
  right: -10px;
}
```

---

## 四、移动端 0.5px 精细微边框体系 (Retina Hairline)

移动设备 @2x 和 @3x 屏幕如果直接写 `border: 1px solid #ccc`，边框在手机上看会极其粗笨。

### 标准工程实现

```css
/* 移动端 0.5px 分割线 */
.mobile-hairline-bottom {
  position: relative;
}
.mobile-hairline-bottom::after {
  content: "";
  position: absolute;
  left: 0;
  bottom: 0;
  width: 100%;
  height: 1px;
  background-color: rgba(226, 232, 240, 0.8);
  transform: scaleY(0.5);
  transform-origin: 0 100%;
}
```

---

## 五、单手操作与拇指舒适区法则 (Thumb Zone Rule)

用户在单手握持手机（尤其是 6.1 英寸以上的大屏手机）时，拇指可触及区域呈现明显的三层同心圆弧分布：

```text
┌─────────────────────────┐
│     困难触及区 (Hard)    │  <- 放置：辅助性状态、不可点击标题、纯展示数据
│   (需要调整握姿或双手)    │
├─────────────────────────┤
│     伸展触及区 (Stretch) │  <- 放置：次要操作、搜索框、分类 Tab
├─────────────────────────┤
│                         │
│     舒适自然区 (Natural) │  <- 放置：核心 CTA 提交按钮、底部 TabBar、
│    (单手拇指无压力覆盖)   │     列表核心高频点击项、主要输入卡片
└─────────────────────────┘
```

### 设计落地要求
1. **核心操作沉底**：表单保存、立即购买、确认授权等关键转化按钮一律放置在屏幕下方**自然舒适区**（距离底部 Safe Area 12px 处），严禁将单一主按钮孤立放在屏幕右上角。
2. **长列表下滑触发沉浸**：当用户在信息流中向上滚动阅读时，顶部导航栏可平滑上收折叠，为内容让出宝贵的一屏阅读垂直视野。

---

## 六、移动端排版、暗色补偿与等宽数字规范 (Mobile Typography & Dark Mode)

### 1. 深色模式四铁律与视网膜字重补偿 (Dark Mode ≠ 简单反色 · EP28)
依据 Apple HIG Dark Mode、Material Design Dark Theme 与 WCAG 2.1，深色模式绝非“底变黑、字变白”的简单对调，必须同时落实以下 4 项改造 + 字重补偿：
1. **背景用深灰，不用纯黑（`#000000`）**：深灰表面能让投影仍具可读性，同时降低浅色文字在纯黑底上的视觉眩光与疲劳。
2. **越靠前的层级越亮（iOS `base` vs `elevated`）**：深色底上阴影几乎隐身，前后层级必须靠表面亮度拉开——底层背景最暗 $\rightarrow$ 卡片亮一档 $\rightarrow$ 弹出的 Bottom Sheet / Modal / Popover 自动切到更亮的 `elevated` 背景层。
3. **所有语义色与自定义色单独配深色版**：不能只反黑白；自定义图标与文字须分别定义亮/暗两套色值，正文对比度严守 **$\ge 4.5:1$**（小字与高标准场景争取 **$7:1$**），杜绝浅色写死的深色图标在暗底上“隐身”。
4. **白底商品图适度压暗**：纯白底图片直接放入深色页会像发光方块一样刺眼，须适度降亮度（如 `filter: brightness(0.85~0.92)`）或提供暗色适配图。
5. **视网膜字重补偿**：深色背景下白色发光文字会因人眼光晕效应（Irradiation Phenomenon）显得发胖约 10%–15%，进入 Dark 模式后字重**自动下调一档**（Medium 500 $\rightarrow$ Regular 400，Semibold 600 $\rightarrow$ Medium 500）。

### 2. 动态数字与金额锁死等宽 (Tabular Numerals)
- 移动端商品价格（¥99.00）、秒杀倒计时（00:59:59）、计数步进器、资产余额展示，**必须全量启用等宽数字**：
  ```css
  .price-text, .countdown-timer {
    font-variant-numeric: tabular-nums;
  }
  ```
  在 Tailwind 中直接添加 `tabular-nums`。彻底解决数字跳动时由于不同数字字符宽度差异导致的左右震颤抖动。

### 3. 标题防孤字成行 (Text Wrap Balancing)
- 移动端小屏标题极易出现“上一行排满、下一行只孤零零掉下一个单字”的丑陋排版；
- 卡片主标题与活动标语强制声明 `text-wrap: balance`，由排版引擎智能平分两行长度，保持视觉饱满。

### 4. 光学视觉居中三处修正 (Optical Center vs Mathematical Center · EP27)
CSS 盒模型居中只看外接矩形的 $w/2$，以下 3 处必须按人眼视觉重心修正，并缩到真机实际尺寸肉眼复核：
1. **非对称图标按重心居中（如播放三角）**：向右三角的重心在离竖边 $w/3$ 处（比外框中心 $w/2$ 偏左 $w/6$）。优先复用 Material / Lucide 等已内置光学偏移的图标库（24px 网格宽 6px 三角均已右移 1px）；自绘 SVG 或 CSS 三角须手动向尖端偏移约 $w/6$。
2. **圆/方混排视觉过冲（Overshoot）**：同样大小的圆和方摆在一起，方看着更大；图标网格中圆形须比方形略大（Material 24px 网格方形 18px、圆形直径 20px；字体中圆形字母 O 比 H 顶底各过冲 1%–3%）。
3. **按钮文字裁切上下余白（`text-box`）与行内图标下沉**：字体上下自带半行距空白且因字体而异，现代浏览器（Chrome 133+ / Safari 18.2+）可在按钮文字上使用 `text-box: trim-both cap alphabetic;` 裁掉多余空白后再居中；行内混排小图标保留 `translate-y-[0.125em]` 或 `vertical-align: -0.125em` 与基线咬合。

### 5. 浮层阴影四参数铁律防“脏手印” (Layered Shadows · EP29)
常规卡片默认纯平，仅底部抽屉（BottomSheet）与悬浮操作条使用阴影；凡使用投影必须遵守四参数与分层规范：
- **单光源向下偏移**：`X = 0`、`Y > 0`（底部抽屉向上投射时方向与抽屉抬升逻辑统一），全页只当存在一个统一光源，禁止 `0 0 20px` 四周发黑；
- **模糊大于偏移（`Blur > Y`）且扩散不外撑（`Spread ≤ 0`）**：采用 `0` 或负扩散收紧边缘，抬升越高偏移与模糊按比例同增；
- **低不透明度与分层**：单层纯黑不透明度 **$\le 20\%$**（Tailwind 每层 10%、Material 12%–20%），或取背景色同色相降明度；浮层可叠 2–3 层（近层小而清晰、远层大而柔和），严禁 50% 纯黑脏手印。

---

## 七、下沉市场与真实环境场景现实主义 (Real-World & Pragmatic Mobile UX)

源自真实下沉市场千元机与户外现场实测（EP13）：移动端面对的不是设计室里的旗舰机，而是千元机、阳光直射与断断续续的弱网环境：

### 1. 户外阳光直射下的高对比度
- 移动端用户经常在户外烈日下骑车、步行或候车，屏幕亮度即使拉满也极易发灰；
- **硬规约**：正文与关键属性严禁使用浅灰色（如 `text-gray-400`、`#999999`）；核心文本对比度必须保证 $\ge 4.5:1$（建议 `text-slate-800` 或纯白反色），保证字形轮廓在眩光下依然清晰锐利。

### 2. 千元机卡顿与低算力动效降级
- 低端 Android 机 GPU 与内存极其孱弱，滥用大面积 `backdrop-filter: blur(12px)`（毛玻璃）与多重 JS 弹性物理动效会导致掉帧甚至直接卡死白屏；
- **降级规约**：非旗舰设备禁用全屏动态高斯模糊，改用微透明纯色底（如 `bg-white/95`）；动画采用 GPU 硬件加速的 `transform` 与 `opacity`，时长控制在 150–200ms 内，复杂手势阻尼降级为标准 CSS 缓动。

### 3. 超大指腹触控热区与防误触
- 外卖员、蓝领与老人指腹面积大，且常伴随手抖或走动中单手操作；
- 底部核心操作按钮高度强制 $\ge 48$px（建议 `h-12` 或 `h-14`）；两相邻独立点击项之间间距 $\ge 12$px，杜绝并排密集紧贴。

### 4. 弱网断网离线现实主义
- 进电梯、地下车库、隧道等信号中断区是高频场景；
- **规约**：用户点击“保存”、“收藏”、“点赞”后，界面**立即乐观更新 (Optimistic UI)**；若底层网络失败，弹出明确 Toast 提示并自动撤销状态或常驻“重试”悬浮条，**严禁整屏蒙层死锁转圈**。

---

## 八、圆角连续曲率、全局变量与 4px 对称间距 (Tokens & 4px Grid)

源自大厂精细做工实测与设计系统变量规范（EP15）：

1. **全局圆角变量与同心圆角平行公式**：
   使用全局变量统一管理圆角（如 `--radius-sm: 4px`, `--radius-md: 8px`, `--radius-lg: 12px`, `--radius-xl: 16px`），嵌套容器严格遵循：
   $$R_{outer} = R_{inner} + Padding$$
   严禁内层圆角大于外层导致“四角挤压畸变”。
2. **平滑圆角 (Squircle / 连续曲率)**：
   iOS 与大厂 App 的卡片圆角并非纯圆弧（曲率突变），在条件可行且性能无忧时（如非低端机重列表）优先使用超椭圆连续曲率过渡（`corner-smoothing` / SVG mask），使转角自然流淌。
3. **4px 间距体系与嵌套四边对称内边距**：
   全站内外边距**严格使用 4 的倍数**（`4 / 8 / 12 / 16 / 24 / 32px`）；根据逻辑嵌套关系分配间距，元素嵌套时在必要场景保持**上下左右内边距一致（Symmetric Padding）**。

---

## 九、移动端去 AI 味、去除多余 UX 文案与按钮完整态 (Anti-AI Slop · EP20/24)

源自 Tw93 的 11 条偏好档案（EP20）与原子组件实战（EP24）：
1. **页面默认平**：卡片容器一律纯平，用 0.5px 微边框切分；阴影**只留给底部弹出抽屉 (BottomSheet) 与悬浮操作条**；
2. **字号严格 $\le 4$ 档**：合并只差 1–2px 的杂乱字号。全屏严格限定：大数字 (24/28px) $\rightarrow$ 页面/卡片标题 (16px) $\rightarrow$ 正文 (14px) $\rightarrow$ 辅助说明 (12px)；
3. **单一强调色**：底栏仅一个高亮主行动按钮，禁止彩虹图标与紫蓝渐变；
4. **移除多余 UX 文案与折叠披露**：先明确页面定位，只保留核心标题与关键键值对。删除无意义悬顶小标签（eyebrow）、标语及占位副标题。说明文字符合书面表达规范，**严禁营销感或轻浮口语**；低频解释按频率用 `Tooltip`、`Alert` 或折叠抽屉收纳，不常驻显示。
5. **移动端按钮完整状态（防重复付款）**：虽无鼠标 Hover，但必须完整具备 **Default（明确可点）/ Active（按压下沉/缩放实感）/ Disabled（置灰不可点）/ Loading（等待 $>1$ 秒内部转圈 + 彻底锁死防二次点击）/ Focus-visible（支持外接键盘及无障碍聚焦外框）**。
