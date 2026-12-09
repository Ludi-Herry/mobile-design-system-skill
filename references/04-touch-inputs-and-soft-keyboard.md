# 04 触控输入与软键盘交互治理 (Touch Inputs & Soft Keyboard)

移动端输入体验是整个 App 流失率最高的环节。软键盘弹出时将占据屏幕 40% 到 55% 的绝对空间，处理不当会造成**输入框被键盘遮挡、页面布局被粗暴顶碎、吸底按钮遮挡视线、键盘无法收起**等一系列严重问题。

---

## 一、软键盘遮挡与视口自适应治理 (Keyboard Overlap)

### 1. 核心高频 Bug 场景
- **输入框盲打**：点击靠下方的输入框，软键盘弹起直接盖住输入框，用户完全看不见自己打的字。
- **Fixed 吸底按钮撞车**：使用 `position: fixed; bottom: 0` 的主按钮在 iOS/Android 键盘弹起时，被系统粗暴顶到键盘正上方，直接盖住正在编辑的内容区域。

### 2. 标准工程解决方案

```typescript
// 方案 A：输入框聚焦自动居中滚动 (Scroll Into Center View)
const handleInputFocus = (event: React.FocusEvent<HTMLInputElement | HTMLTextAreaElement>) => {
  const target = event.currentTarget;
  // 延迟 300ms 等待键盘弹起动效完成
  setTimeout(() => {
    target.scrollIntoView({
      behavior: "smooth",
      block: "center", // 将输入项滚动到可见视口的正中央，而非顶部或底部
    });
  }, 300);
};
```

```css
/* 方案 B：表单容器底部增加弹性内边距垫高 */
.form-scroll-container {
  padding-bottom: 350px; /* 预留给软键盘与吸底按钮的富余滚动空间 */
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}
```

---

## 二、字段类型与键盘外观的精准映射 (Inputmode & Keyboard Types)

> **铁律**：严禁在所有输入项上无脑使用通用的 `<input type="text">`！根据字段业务类型唤起最契合的原生键盘，能消灭 80% 的多余切换操作。

| 业务输入场景 | HTML5 标准属性配置 | 键盘唤起效果 | 关键增益与体验细节 |
| --- | --- | --- | --- |
| **手机号码** | `type="tel"`<br>`inputmode="tel"` | 纯数字九宫格大按键（带 `+ * #` 符号） | 按钮面积最大，单手按键极速输入，支持粘贴剪贴板号码 |
| **短信验证码** | `type="text"`<br>`inputmode="numeric"`<br>`autoComplete="one-time-code"` | 纯数字键盘 | **iOS Safari 12+ 短信验证码出现在键盘上方一键填入**；安卓 Chrome 走 WebOTP 接口，不靠这个写法 |
| **金额与纯数值** | `type="text"`<br>`inputmode="decimal"` | 带小数点的紧凑数字小键盘 | 杜绝用户误触打入字母或特殊字符 |
| **电子邮箱** | `type="email"`<br>`inputmode="email"` | 包含 `@` 和 `.` 独立按键的全键盘 | 消除用户在第二层标点符号面板找 `@` 的繁琐路径 |
| **搜索框** | `type="search"` | 键盘右下角键提示为 **“搜索”**（显示文字还是图标由键盘决定；也可用 `enterkeyhint="search"` 显式指定） | 监听键盘 Enter 事件直接触发搜索，免点页面搜索按钮 |
| **安全密码** | `type="password"` | 密码安全键盘，遮蔽内容，防录屏 | 必须在右侧配备“眼睛”图标，允许用户切换显隐核对 |

---

## 三、键盘收起交互行为的三种标准模式 (Keyboard Dismissal)

键盘不能只管弹出不管收回。必须在页面中提供自然的键盘关闭出口：

1. **轻触空白处立即收起 (Tap to Dismiss)**：
   - 用户点击表单外的任意空白区域或遮罩层，立即调用 `document.activeElement.blur()` 收起软键盘。
2. **列表滑动即收起 (On Drag Dismiss)**：
   - 在聊天界面、商品评论区、搜索结果长列表中，一旦用户手指开始向上或向下拖动滚动列表，键盘必须自动平滑退下（对齐 iOS 原生 `UIScrollView.KeyboardDismissMode.onDrag`）。
3. **完成动作自动收起**：
   - 验证码输满 4 位/6 位、点击了键盘右下角“搜索”或“完成”，系统在触发请求的同时必须自动收起键盘，露出完整的操作反馈结果。

---

## 四、移动端表单轻量化与单屏法则

在移动设备上填写长表单极易让人产生心理窒息感。

### 核心约束
- **单屏字段 $\le 5$ 项**：单页面表单核心字段尽量控制在 5 项以内，超出部分采用**分步向导 (Stepper)** 或**分组卡片**折叠承载。
- **占位符严禁废话**：占位提示仅用于展示示例格式（如 `例如: 13800000000`），不要在 placeholder 里写大段说明规则。
- **校验即时化**：在输入框失去焦点（`onBlur`）时立即触发局部校验，红字提示直接紧贴在输入框下方，严禁用模态弹窗打断输入心流。

---

## 五、移动端 Web 原生感硬防坑：输入框 $\ge 16\text{px}$ 与点击闪灰消除 (输入框专题)

### 1. iOS 输入框 $\ge 16\text{px}$ 防整页自动放大（严禁锁死 viewport 缩放）
- **根因（WebKit `WKWebViewIOS.mm` 硬编码）**：iOS Safari 与所有基于 `WKWebView` 的 App 内嵌网页，在输入框实际计算字号 `< 16px` 时，聚焦瞬间会将整页放大至“字看起来等效 16px”（14px 约放大 1.14×，12px 约放大 1.33×）；且失焦后**不会自动缩回**，导致页面出现横向滚动。
- **唯一正解**：将 `<input>`、`<textarea>`、`<select>` 的字号设为 **`font-size: 16px`（或 $\ge 16\text{px}$）**，页面其余文字无需改动。
- **严禁偏方（禁用缩放）**：绝不写 `maximum-scale=1` 或 `user-scalable=no` 来绕过放大——iOS 10+ 已忽略该属性允许用户双指缩放，但部分 Android 浏览器会真实锁死缩放，导致低视力人群无法放大阅读（**违反 WCAG 至少允许 2× 缩放、推荐 5× 的无障碍标准**）。

### 2. 消除点按闪灰块并补齐真实 `:active` 态
- **现象**：iOS Safari 默认在所有可点击元素被轻点时盖一块半透明灰色矩形，瞬间暴露“套壳网页感”。
- **正确配方**：
  ```css
  /* 1. 消除 WebKit 默认灰色点按高亮块 */
  html {
    -webkit-tap-highlight-color: transparent;
  }
  /* 2. 必须补齐真实 :active 按压反馈，不可毫无反应 */
  button:active, .tappable:active {
    opacity: 0.85;
    transform: scale(0.98);
  }
  /* 3. 将 :hover 隔离在真鼠标设备下，防止触屏点击后 hover 样式粘滞不退 */
  @media (hover: hover) {
    button:hover {
      filter: brightness(0.96);
    }
  }
  ```

---

## 六、Switch / Checkbox / Radio 选择控件三分法 (EP25)

依据 NN/g 与 MDN 标准，三类选择控件在移动端表单与设置页中绝不可混用：

| 控件 | 生效时机与语义 | 核心硬约束 |
| --- | --- | --- |
| **Switch（开关）** | 两种相反状态，**拨动即刻生效**（如飞行模式、消息推送） | **严禁放进需点底部“保存”才生效的长表单**；标签写开启时的正向陈述（如“邮件通知”），严禁写问句（“要不要接收邮件？”） |
| **Checkbox（勾选框）** | 多选（0 / 1 / 多个互不影响）或单项确认提交 | 独立单项（如同意协议）**默认不勾**、点提交后生效；**点旁边文字 `<label>` 必须联动勾选**；全选仅勾部分子项时支持**半选态 `indeterminate`（横杠）** |
| **Radio（单选框）** | 至少 2 项互斥，同组只能选 1 个（如支付/配送方式） | **必设 1 个默认选中项**；选中后再点自己不可取消，允许不选须显式增设“不需要 / 无”选项；严禁用 Checkbox 承载互斥项 |

---

## 七、键盘右下角那个键：enterkeyhint 与验证码防坑 (EP36)

右下角键上的字是一个预告：按下去会发生什么，用户按之前就该知道。它由页面指定，不是键盘自己猜的。

### 1. 三端写法
| 平台 | 属性 | 可选值 |
| --- | --- | --- |
| Web | `enterkeyhint` | 7 个：`enter`（换行）、`done`（完成）、`go`（前往）、`next`（下一项）、`previous`（上一项）、`search`（搜索）、`send`（发送） |
| iOS 原生 | `UIReturnKeyType` | 12 种，含 `join`、`route`、`emergencyCall` 等 |
| Android 原生 | `EditorInfo.IME_ACTION_*` | `GO`、`SEARCH`、`SEND`、`NEXT`、`DONE`、`PREVIOUS` 等 |

显示成文字还是图标，由各家键盘决定。不写时，浏览器可能根据 `inputmode`、`type`、`pattern` 推断，但不保证。

### 2. 按场景配置
- **登录 / 注册**：手机号框 `next`（光标跳到密码框），最后一个框 `go`，按下即提交。
- **聊天输入框**：`send`；多行备注才用 `enter`。
- **搜索框**：`search`，按下即触发搜索并收起键盘。
- **反模式**：每个输入框都是“换行”，按下去没反应，用户只能伸手去点下一个框。

### 3. 键盘类型与验证码
- `inputmode` 只决定弹哪种键盘（`tel`、`numeric`、`decimal`、`email`、`url`、`search`），**不做任何校验**，校验仍要另写。没写时浏览器只能猜，手机号框可能弹出全键盘。
- 验证码推荐写法：`<input type="text" inputmode="numeric" autocomplete="one-time-code" enterkeyhint="done">`。
- **禁用 `type="number"` 承载验证码、工号、邮编等数字串**：框里可能多出加减按钮，0 开头的验证码会被吞掉开头的 0。

---

## 八、传感器触发交互防误触 (Shake & Motion Triggers · EP34)

摇一摇、翻转、晃动这类动作触发，最容易把用户的日常动作误判成主动操作。

### 1. 参考阈值
团体标准 `T/TAF 078.7—2022` 与全国网安标委《网络安全标准实践指南——摇一摇广告触发行为安全要求》`TC260-PG-20256A` 给出的参考值：
- **加速度 $\ge 15\,\text{m/s}^2$**：加速度计读数包含重力，手机平放静止就约 $9.81\,\text{m/s}^2$，判定前必须扣除重力。
- **双向转动 $\ge 35°$**：要来回摆，不是歪一下。
- **操作时间 $\ge 3\,\text{s}$**。
指南允许“等效的其他参数设置”，但不能借此把触发线压到走路、乘车的抖动就能穿过。

### 2. 交互底线
- 设置页提供摇一摇关闭入口，关闭后不再触发。
- 跳过 / 关闭按钮不缩在角落，热区达标，避免用户伸手找按钮时一晃就跳走。
- 传感器只当帮手：导航、计步、横竖屏等正常功能需要传感器，不要为防误触一刀切关掉。
