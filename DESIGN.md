# 设计说明

这份文档记录「五百站 SiteAtlas」第二版界面的设计方向、取用数值与出处。页面是纯静态 HTML / CSS / JS，没有构建步骤，也没有引入任何 UI 库或外部字体。

## 方向

内容是 500 个网站的首页截图，所以界面本身要让位给图片：

- **深色画布，截图即主角。** 页面底色 `#0a0a0a`，卡片是 `#161618` 的圆角容器；白底截图在深色背景上自己就会跳出来，不需要再加边框特效或渐变。
- **appleslides.com 的陈列方式。** 参考它的深色底、16–28px 大圆角、胶囊形控件和「左栏集合 + 右侧图像墙」的结构：首屏右侧是 6 张 S 级站点的首页拼图，左侧是带封面的品类列表。
- **人眼可扫。** 每张卡片固定五个层次：截图、站名、域名、一句话自述、品类圆点 + 品类 / 类型 / 语种。标题与元信息都单行截断，卡片节奏一致；同一品类在卡片、侧栏、预览里始终用同一个识别色圆点。
- **去掉「AI 味」。** 去掉奶油底 + 黄铜色、每个链接后的箭头、emoji 当项目符号、渐变文字、划词高亮色块、滚动时逐张淡入、装饰性的星标。文案改回平实陈述句，标题用「500 个知识型网站 / 截图即入口」两句，没有问句、感叹号和堆叠的比喻。

## 取用的设计令牌

| 类别 | 取值 | 出处 |
| --- | --- | --- |
| 系统字体栈 | `-apple-system, BlinkMacSystemFont, "SF Pro Text", … "PingFang SC"` | 苹果 HIG「使用系统字体」；中文落在苹方 |
| 字号 | 标题 68/44px clamp，站名 17px，正文 15px，辅助 13px，说明 12px，最小 11px | HIG 字体阶梯（Large Title 34 / Headline 17 / Body 17 / Footnote 13 / Caption 12）按桌面比例放大 |
| 间距 | 4 / 8 / 12 / 16 / 20 / 24 / 32 / 48 / 64 px | HIG 参考实现给出的 4px 基准；滚动与卡距取 24/20px |
| 圆角 | 10（控件）/ 14（拼图）/ 20（卡片）/ 28（弹层） | HIG 参考实现的 10 / 14 / 22 同心圆角 |
| 触控区 | 移动端按钮 44px、无悬停设备上预览按钮常显 | HIG 44pt 最小点击区 |
| 对比度 | 正文与辅助文字组合后均 ≥ 4.5:1，主按钮白字 ≥ 4.5:1 | HIG 无障碍对比度 |
| 外观 | 默认深色，可切浅色；深浅两套语义色板 | appleslides.com 深色底；语义命名沿用 `label / fill / separator` 思路 |

颜色没有照抄任何一家：深色底 `#0a0a0a`、表面 `#161618`、主文字 `#f5f5f7`、次文字 `#a1a1a6`、弱文字 `#86868b`、强调蓝 `#0a84ff`（按钮填充 `#0974df` 保证白字对比度）；浅色底 `#f5f5f7`、卡片 `#ffffff`、主文字 `#1d1d1f`。15 个品类各有一个 7px 圆点识别色，只出现在圆点上，不做大面积着色。

## 动效

| 动作 | 时长 | 说明 |
| --- | --- | --- |
| 悬停进入 | 150ms | 卡片上移 2px、边框提亮、图片放大到 1.03、预览按钮浮现 |
| 悬停离开 | 120ms | 回落到原状 |
| 按下 | 90ms | 按钮与图标缩到 0.94–0.985 |
| 弹层开合 | 240ms / 120ms | 快速预览对话框缩放 + 上移 10px 淡入，关闭反向；`@starting-style` 实现进出过渡 |
| 图片缩放 | 600ms 进入 / 400ms 离开 | 只在卡片与拼图上，容器本身不放大 |
| 首屏入场 | 700ms，四段错开 40–280ms | 眉题、标题、导语、统计、右侧拼图依次上移 14px 淡入，只播一次 |
| 主题切换 | 320ms | 支持 View Transitions 的浏览器做整页淡入淡出，否则即时切换 |
| 曲线 | `cubic-bezier(0.32, 0.72, 0, 1)`；入场 `cubic-bezier(0.22, 1, 0.36, 1)` | 无回弹、无过冲；只动 transform / opacity，不动布局属性 |

规则：滚动本身不触发任何卡片动画；`prefers-reduced-motion: reduce` 下所有过渡与动画降到 0.001ms，主题切换不用 View Transitions，锚点滚动改为即时。这些令牌在 Carbon（70/110/150/240/400/700ms，productive/expressive 曲线）、Chakra（50–500ms，含同款 `cubic-bezier(0.32, 0.72, 0, 1)`）、Material Web 与 Fluent 的公开取值区间内。

## 结构与组件

- **顶栏**：56px，半透明毛玻璃（`backdrop-filter: saturate(180%) blur(20px)`），品牌标 + 导航 + 外观切换；窄屏隐藏「数据表」。
- **首屏**：左文右图。右侧 6 张 S 级标杆拼图（3×2，窄屏 2 列），顶部有「查看全部 101 个」直接跳到筛选后的列表。
- **左侧栏（≥1080px 粘性）**：16 个品类行（每个带一张代表性截图封面 + 短名 + 数量），下方是评级分段控件、语种与类型下拉。宽度收窄时整栏隐藏，由工具栏内的横向品类胶囊 + 同样的控件接替。
- **卡片网格**：`auto-fill, minmax(290px, 1fr)`，1440px 下 3 列；`content-visibility: auto` 让 500 张卡片只渲染视口附近的内容。整卡是链接，右上角另有独立的预览按钮（移动端常显）。
- **快速预览**：原生 `<dialog>`，大图 16:9、站名、品类 · 类型 · 语种、自述、入选理由、标签、「访问网站」主按钮、序号与上一个 / 下一个；支持 ← → 键切换、Esc 或点遮罩关闭，关闭后焦点回到触发按钮。
- **评级徽章**：截图左上角的毛玻璃小方块，S 黄 / A 绿 / B 青 / C 灰。
- **页脚**：三栏（说明、评级释义、数据与文档链接）加一行版权与快捷键提示。

## 参考项目

以下仓库在 2026-12-18 查阅，只提炼规则与数值，没有复制代码或执行其中的脚本：

| 项目 | Stars | 取用 |
| --- | --- | --- |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | 130k | 动效令牌（150/120/90/200/240/600ms，两条 UI 曲线，卡片上移 2px、图片 1.03）；「拒绝清单」与文案自查表（禁奶油黄铜配色、滚动逐个淡入、每链箭头、emoji 列表、渐变字） |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | 142k | DESIGN.md 的写法：把颜色、字号、间距、动效写成可核对的表 |
| [donnemartin/system-design-primer](https://github.com/donnemartin/system-design-primer) | 381k | 榜单第一名但主题是系统设计，仅说明榜单本身噪声很大 |
| [mui/material-ui](https://github.com/mui/material-ui) | 100k | 组件无障碍基线（焦点可见、对话框语义） |
| [saadeghi/daisyui](https://github.com/saadeghi/daisyui) | 43k | 组件命名与主题变量的组织方式，未直接取用 |
| [chakra-ui/chakra-ui](https://github.com/chakra-ui/chakra-ui) | 41k | 时长与缓动令牌（50–500ms；`ease-in-smooth` = `cubic-bezier(0.32, 0.72, 0, 1)`） |
| [primer/css](https://github.com/primer/css) · [primer/react](https://github.com/primer/react) | 13k · 4k | GitHub 自家设计系统：4px 间距节奏、细边框 + 轻阴影的卡片层次、按钮按下态 |
| [material-components/material-web](https://github.com/material-components/material-web) | 12k | `md.sys.motion` 的时长分档思路（short / medium / long） |
| [DouyinFE/semi-design](https://github.com/DouyinFE/semi-design) | 11k | 缓动曲线集合，确认无回弹缓动更适合内容型界面 |
| [carbon-design-system/carbon](https://github.com/carbon-design-system/carbon) | 9.7k | IBM Carbon 的 motion token（fast 70/110、moderate 150/240、slow 400/700；productive / expressive 缓动） |
| [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill) | 8.7k | 苹果 HIG 数值对照表（字号阶梯、28/44pt 点击区、4.5:1 对比度、间距与圆角建议、`cubic-bezier(0.32, 0.72, 0, 1)`） |
| [nateherkai/scroll-craft](https://github.com/nateherkai/scroll-craft) | 6.5k | 排版与配色下限（两套字族、行宽 45–75ch、颜色六角色一强调、拒绝清单） |
| [arco-design/arco-design](https://github.com/arco-design/arco-design) | 5.8k | 动效命名与层级约定 |
| [ant-design/ant-design](https://github.com/ant-design/ant-design) | — | 校验过其运动时长常量的量级（与上表一致） |

另参考了 [appleslides.com](https://appleslides.com/)（版式与深色画布方向）。

### 附：GitHub `topic:design-system` 按 star 排序前 50（2026-12-18 查询结果）

这张表是 `gh api search/repositories -f q=topic:design-system -f sort=stars -f per_page=50` 的原始结果，用来筛选值得读的规范；其中不少只是带了该标签，并不都是设计系统。★ 表示实际打开读过规则或令牌。

| # | 仓库 | Stars | # | 仓库 | Stars |
| --- | --- | --- | --- | --- | --- |
| 1 | donnemartin/system-design-primer | 381k | 26 | ★ nateherkai/scroll-craft | 6.5k |
| 2 | ★ VoltAgent/awesome-design-md | 142k | 27 | elastic/eui | 6.4k |
| 3 | ★ Leonxlnx/taste-skill | 130k | 28 | vmware-archive/clarity | 6.4k |
| 4 | mui/material-ui | 100k | 29 | chakra-ui/panda | 6.3k |
| 5 | saadeghi/daisyui | 43k | 30 | Appllama/appllama-skills | 6.2k |
| 6 | ★ chakra-ui/chakra-ui | 41k | 31 | Shopify/polaris-react-archive | 6.1k |
| 7 | onlook-dev/onlook | 28k | 32 | skeletonlabs/skeleton | 6.1k |
| 8 | pedronauck/docz | 24k | 33 | basscss/basscss | 5.9k |
| 9 | gztchan/awesome-design | 18k | 34 | ★ arco-design/arco-design | 5.8k |
| 10 | stenciljs/core | 13k | 35 | chakra-ui/ark | 5.5k |
| 11 | ★ primer/css | 13k | 36 | system-ui/theme-ui | 5.4k |
| 12 | markmead/hyperui | 12k | 37 | gluestack-ui/gluestack-ui | 5.4k |
| 13 | jdan/98.css | 12k | 38 | Manavarya09/design-extract | 5.3k |
| 14 | mui/base-ui | 12k | 39 | VoltAgent/awesome-claude-design | 4.9k |
| 15 | ★ material-components/material-web | 12k | 40 | oil-oil/oil-ui | 4.7k |
| 16 | ★ DouyinFE/semi-design | 11k | 41 | alibaba-fusion/next | 4.7k |
| 17 | akveo/react-native-ui-kitten | 11k | 42 | geist-org/geist-ui | 4.5k |
| 18 | ★ carbon-design-system/carbon | 9.7k | 43 | pinterest/gestalt | 4.4k |
| 19 | themesberg/flowbite | 9.4k | 44 | dembrandt/dembrandt | 4.3k |
| 20 | nuejs/nue | 8.8k | 45 | bergside/awesome-design-skills | 4.1k |
| 21 | ★ dickwu/apple-design-skill | 8.7k | 46 | ★ primer/react | 4.0k |
| 22 | grommet/grommet | 8.4k | 47 | sakofchit/system.css | 4.0k |
| 23 | rebassjs/rebass | 7.9k | 48 | youneslaaroussi/ui-buttons | 3.9k |
| 24 | react95-io/React95 | 7.3k | 49 | shadcn-ui/lint | 3.9k |
| 25 | unovue/reka-ui | 7.0k | 50 | React95/React95 | 3.8k |
