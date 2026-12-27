# PWA 独立模式与 WebKit 弹窗滚动锁规范

本规范沉淀自真实移动与平板设备（含 Safari 与主屏幕独立模式）的反复实测，适用于所有 Web / PWA 应用。

## 一、PWA 基础元信息与运行态同步

1. **HTML `<head>` 基线**
   - `viewport` 必须包含 `viewport-fit=cover` 与 `interactive-widget=resizes-content`，确保软键盘弹起时弹窗底部按钮和输入框不被顶飞或遮挡。
   - 提供 `manifest.webmanifest`（`display: "standalone"`，至少包含 `192×192` 与 `512×512` 图标）、`apple-touch-icon`、`apple-mobile-web-app-capable=yes`、`mobile-web-app-capable=yes`。
   - **动态 `theme-color`**：切换亮/暗主题或跟随系统深浅色时，实时同步更新 `<meta name="theme-color">` 为当前画布底色，避免主屏幕独立模式顶部状态栏出现异色条。
2. **运行态标识同步**
   - 在应用启动阶段检测 `matchMedia('(display-mode: standalone)').matches || navigator.standalone === true`，同步写入 `document.documentElement.dataset.displayMode = 'standalone' | 'browser'`，并监听媒体查询 `change` 事件。
   - 在 `standalone` 模式下适当提高吸顶顶栏与悬浮底栏背景不透明度，防止系统滚动边缘模糊与半透明玻璃叠加产生重影或双层黑墙。

## 二、四向安全区变量约定

在全局 `:root` 统一定义四向安全区变量，便于全局一致引用与自动化巡检模拟注入：

```css
:root {
  --safe-top: env(safe-area-inset-top, 0px);
  --safe-right: env(safe-area-inset-right, 0px);
  --safe-bottom: env(safe-area-inset-bottom, 0px);
  --safe-left: env(safe-area-inset-left, 0px);
}
```

必须覆盖的四类区域：
- **吸顶顶栏 / 顶部视觉区**：`padding-top` 叠加 `var(--safe-top)`，左右内边距取 `max(原边距, var(--safe-left/right))`。
- **左侧导航轨 / 侧边栏**：横屏时左侧可能有刘海或摄像头开孔，左侧留白与总宽须计入 `var(--safe-left)`，上下计入 `var(--safe-top)` 与 `var(--safe-bottom)`。
- **底部导航栏与主区底留白**：底栏容器与正文 `padding-bottom` 均叠加 `var(--safe-bottom)`，防止末尾内容被底栏或系统指示条遮盖。
- **弹窗、底部抽屉与全屏预览**：全屏弹窗补四向安全区；底部弹层底边距叠加 `var(--safe-bottom)`；锚定气泡定位计算须预留视口安全边距，不贴边截断。

## 三、iOS / iPadOS WebKit 弹窗防滚动穿透硬规矩

### 为什么仅设 `overflow: hidden` 会失效

在 iPadOS / iOS WebKit（尤其 Safari 与 PWA 独立模式）中，只对 `html` 和 `body` 设置 `overflow: hidden` 与 `overscroll-behavior: none` 无法阻断以下穿透场景：
1. 手指在弹窗遮罩层、标题栏、页脚或非滚动表单区域滑动，手势会直接驱动底层文档滚动；
2. 弹窗内容区本身内容较短、未形成真实溢出（`scrollHeight <= clientHeight`）时，`overscroll-behavior: contain` 在 WebKit 下不生效，轻滑直接穿透到后面页面；
3. 弹窗内滚动容器滑到顶部或底部后继续拖动，橡皮筋链式传递到背景；
4. 弹窗内部包了一层 `<form>` 或包装容器时，仅写直接子选择器（例如 `[data-modal] > .scroll-body`）会漏命中真正的滚动区。

### 推荐复合实现方案（不破坏 `scrollY` 与吸顶顶栏）

不要优先采用 `body { position: fixed; top: -scrollY }`（会令 `window.scrollY` 归零，破坏路由滚动记忆并引发吸顶顶栏与锚定气泡跳动），改用**引用计数锁 + 非被动触摸/滚轮边界守卫 + CSS 双保险**：

1. **统一单一入口与多层引用计数**：全站所有模态弹窗（含原生 `<dialog>`、全屏预览、打印预览、抽屉与**平板/桌面模态气泡**）一律接入同一滚动锁入口（例如 React 项目用共享 `useScrollLock` 钩子，原生/其他框架用共享模块）；严禁零散弹窗手写 `body.style.overflow = 'hidden'` 或遗漏锁滚动。
2. **最顶层模态层判定与防死锁**：多层嵌套弹窗打开时，按 Top Layer（`dialog:modal`）→ `z-index` → DOM 顺序找出当前最顶层可见且祖先链无 `display: none`/`inert` 的模态节点。移动抽屉等条件弹层跨越响应式断点被隐藏时必须自动关闭并释放锁；若守卫找不到任何可见模态层，严禁拦截全局滚动以免全站死锁。
3. **非被动捕获阶段守卫**（`capture: true, passive: false`）：
   - 放行多指手势（`touches.length > 1`）、`wheel` 缩放（`ctrlKey`）以及滑块控件（`input[type="range"]`）。
   - 对单指 `touchmove`（核对同一 `touch.identifier` 并为首帧设 `2–3px` 小位移死区防肉垫微抖动取消原生滚动）与 `wheel`，严格按主滚动轴判定：仅当命中**允许滚动的真实溢出容器**且在主轴方向尚未触达顶/底边界时放行（不因 1px 副轴偏移放行主轴越界），其余情况一律 `event.preventDefault()`。
4. **CSS 辅助防线（保留双指缩放）**：
   - 锁定态通过统一标记（如 `html[data-scroll-locked]`、`body[data-scroll-locked]` 与 `html:has(dialog:modal)`）设置 `overflow: hidden !important; overscroll-behavior: none;`；同时给 `html` 保留 `scrollbar-gutter: stable` 防止锁滚动引起桌面横向抖动。
   - **严禁把 `touch-action: none` 挂在包裹弹窗内容的外层父容器上**（Pointer Events 沿祖先链求交集会直接封死原件/图片双指缩放）；必须只挂在独立兄弟遮罩节点上，外层容器仅设 `overscroll-behavior: contain`。
   - 弹窗内所有后代滚动容器使用后代选择器（而非脆弱的直接子选择器 `>`）统一设置 `overscroll-behavior-y: contain; touch-action: pan-x pan-y pinch-zoom;`；非滚动的标题栏、页脚与 `dialog::backdrop` 设置 `touch-action: none;`。
   - 底部安全区由弹层外壳统一负责，下游子组件禁止重复叠加 `env(safe-area-inset-bottom)`；大屏断点改写 `padding` 时保留 `var(--safe-*)` 计算，禁止用固定 `padding` 覆盖横屏安全区。
