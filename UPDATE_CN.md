# UPDATE — r/rorochan_1999 存档变更日志（中文）

[中文](UPDATE_CN.md) | [English](UPDATE.md) | [日本語](UPDATE_JA.md)

> 每轮会话结束后按此格式记录：到了哪里、解决了什么问题、还有什么没解决。
> 其他语言：UPDATE.md（English）、UPDATE_JA.md（日本語）。

## 第 1 轮（2026-11-08 ~ 11-09）：文本抓取与首轮媒体

### 完成

- **全量文本数据**：Arctic Shift REST API 按 `created_utc` 升序分页遍历，
  抓取 submissions **1,987** 条、comments **14,052** 条，免凭据；行数与其
  年度聚合统计逐项核对一致（raw/stats.json）；无重复 ID、无缺失字段
- **分页丢数据问题的解决**：排他式游标（after > 时间戳）会跳过与页边界
  同秒的记录，改为**包含式重叠游标**（after = 上一页最后时间戳 − 1 秒）
  + ID 去重，行数与聚合完全吻合
- **服务端超时处理**：Arctic Shift 周期性返回 422 "Timeout"，以指数退避
  重试解决，全程零丢失
- **首轮媒体抓取**：当时抓取环境对 reddit 系域名存在网络层封锁
  （i.redd.it / v.redd.it / www.reddit.com 等均无法直连），发现公共
  图片代理 images.weserv.nl 可从其自身网络代取图片，据此取得 1,046 张
  图片；**视频无法获取**（该代理只输出图片），视频全部记为死链
- **初版静态站点**：Old Reddit 风格、三语切换、1,987 个帖子页，功能在
  file:// 下完整（validate_site.py 校验 0 error）
- **Redlib 近期补齐失败、PullPush 交叉校验跳过**：前者被 reddit 以 403
  拦截且无法直连 reddit RSS/JSON；后者 api.pullpush.io 不可达。均按任务
  定义记录、不视为失败，改用 Arctic Shift 自身聚合统计核对替代
- **视频审查暂停点**：生成 video_review/ 材料供人工审核，全程未下载
  任何视频实文件

### 遗留（进入第 2 轮）

- 50 个视频条目待人工审核决定；数据覆盖范围需确认

## 第 2 轮（2026-11-09）：视频人工审核

用户离线完成全部视频条目的人工审核（video_review/video_review.md）：

- 6 条标记"剔除"（自杀直播原视频/切片或内容不当）
- 1 条标记放弃（v1jeye，源站媒体损坏）
- 其余标记可重试或确认为源站已删除
- 确认关键事实：**不存在数据滞后**——板块限制发帖前最后一条帖子即
  2026-10-26 的《Something that isn't talked about much about Rorochan.》

## 第 3 轮（2026-11-09 ~ 11-10）：站点重设计、视频补抓、首次打包

### 完成

- **视频补抓**：在网络代理环境下恢复对 reddit CDN 的直连，按审核决定
  执行——6 条剔除项从未下载（其缩略图亦从交付物移除），1 条放弃，
  其余全部重试；**取回 20 个视频**（约 215 MB，均通过 mp4 magic-byte
  校验），23 条经重试确认源站已删除（死链），p14mbv（清单生成时遗漏、
  未单独审阅的嘲讽向视频）源站 403、未进入存档
- **站点重设计**（全部通过浏览器实测）：
  - 主页右溢出修复（`table-layout: fixed` + 换行；scrollWidth ==
    clientWidth，299 字符长标题正常换行）
  - 绝对日期（YYYY-MM-DD）取代相对时间
  - 搜索（标题/正文/作者，大小写不敏感）、四种排序、flair 多选 +
    媒体开关（可叠加）、一键清除
  - 数据内联 `window.POSTS`（无 fetch，file:// 兼容），列表引擎
    assets/list.js
  - about.html（三语、纯事实）
  - 视频缩略图替代（有视频→链本地文件；无视频有缩略图→链源站）
  - 已删除帖文标记（标题删除线 + 标签，669 帖，计入页脚）
  - 页脚真实插值（帖子/评论/删除数，三语正确）
  - 修复 i18n 劫持控件子节点的 bug（`data-i18n` 打在含 `<select>` 的
    `<label>` 上导致 applyLang 的 textContent= 替换掉整个控件）
- **文档措辞修正**：全部"数据滞后"表述改为"完整覆盖板块全部公开历史，
  至 2026-10-26 限制发帖前最后一条帖子"
- **首次打包**：r-rorochan_1999_raw_202611.tar.gz（2,096 条目）与
  r-rorochan_1999_site_202611.tar.gz（4,073 条目）；包内剔除项 0、
  `.inprogress` 0、抽查可正常解压

### 遗留（进入第 4 轮）

- 媒体不可用项未在网页上说明具体原因
- README/UPDATE 单语；无按日期筛选功能

## 第 4 轮（2026-11-10）：文档三语化、媒体原因标注、日期筛选、重打包

### 完成

- **README/UPDATE 三语化**：README.md / README_CN.md / README_JA.md，
  UPDATE.md / UPDATE_CN.md / UPDATE_JA.md；同时移除文档中的本地
  环境细节，改为"在网络代理环境下进行"的笼统表述
- **媒体不可用原因标注**：帖页中所有不可用的媒体现在显示具体原因
  （data-media-reason，三语）：源站已删除（404）、源站拒绝访问、
  源站限流（429）、源站错误（5xx）、源站不可达/超时、视频存在但
  图片代理不输出视频格式、取件通道禁止该域名、经人工审核剔除等；
  受影响页面清单写入 raw/unavailable_media_pages.json（共 99 帖页）
- **按年月日筛选**：主页新增 年/月/日 三级下拉（月、日选项随上层
  选择级联），可与搜索、排序、flair、媒体开关叠加；实测
  （2020 年 → 948 帖、+08 月 → 105 帖、+22 日 → 4 帖；清除时联动复位）
- **年月日筛选与既有功能回归测试**：搜索/排序/筛选/清除/三语切换/
    localStorage 持久化全部通过；validate_site.py 0 error
- **重新打包**：raw 包新增 unavailable_media_pages.json，site 包含上述
  全部改动

### 遗留问题（当前）

1. 23 个视频为源站已删除（死链，不可恢复）；1 个按审核决定放弃
2. PullPush 字段交叉校验缺失（网络不可达，以聚合核对替代）
3. 212 条媒体死链（源站已删除/失败/审核剔除），原因逐条记录于
   raw/dead_links.json 与 raw/unavailable_media_pages.json
4. 部分图片曾经公共图片代理取回（网络受限期间）；视频在网络代理
   环境下补齐（剔除项除外）

## 第 5 轮（2026-11-11）：压缩、版权移除、分页/瀑布流、重打包

### 完成

- **部署压缩**：17sgdyz 的 26.3MB 原图无损优化为 14.5MB（Pillow
  optimize，同名 PNG，像素不变），供站点部署使用；原图保留在
  `raw/media/`，映射记录于 `raw/media_substitutes.json`，部署副本在
  `raw/media_compressed/`。至此站点侧无任何文件超过 25MB
- **版权移除**：v71dzv（Kamattechan《るるちゃんの自殺配信》MV 转发）
  与 or0cpw（《さよなら人類》翻奏）两个视频及其缩略图从 raw 与站点
  移除（人工审核时即标注"可能遇到版权问题"），`media_index.json` 记录
  原因 removed_copyright，`removed_media.json` 附加版权移除清单
- **分页 / 瀑布流**：主页与帖子页评论新增视图切换（`view-paged` /
  `view-flow`）——分页模式每页 25 条，带页码栏（前/后翻、省略号窗口、
  "第 n/m 页"）；瀑布流模式用 IntersectionObserver 渐进追加。模式保存在
  localStorage，三语界面、与搜索/排序/筛选全部联动（条件变化时重置回第
  1 页）。实浏览器实测通过
- **重打包**：raw 包（新增 media_compressed/ 与 media_substitutes.json）
  与 site 包（含上述全部改动）；剔除项仍为 0

### 数据变化

- 媒体：1,324 → 1,320 个文件，约 420 MB；视频 20 → 18 本
- 死链/剔除：224 条（新增 4 条 removed_copyright）

## 第 6 轮（2026-11-11）：版块信息页、用户名链接、重打包

### 完成

- **新版块信息页 `site/subreddit.html`**：板块说明（含原介绍链接）、
  创建时间、十条规则、版主 u/TawmanPlays（含本地化的版主头像）。
  全部文本保留原文（英文原文 + 中文创建时间），仅页面外壳三语化；
  数据来源 `raw/subreddit_info.json`（由项目所有人提供的规则文本
  解析生成）。页头新增"板块信息"入口
- **用户名链接**：帖子页、评论、主页列表的任何用户名点击后在新标签页
  打开其 Reddit 主页（https://www.reddit.com/user/<name>/，外链需
  显式点击）；`[deleted]` / `[removed]` 用户名不加链接。服务端静态
  渲染与 JS 重渲染（i18n 切换）均一致
- **重打包**：raw 包新增 `subreddit_info.json`；site 包新增
  `subreddit.html`、`assets/mod-tawmanplays.jpg` 及上述改动

## 第 7 轮（2026-11-11）：subreddit 页修复、日期改写、video_review 三语化

### 完成

- **修复 subreddit.html 全白崩溃**：生成时该页错误使用了 `post/` 子目录页面
  的相对前缀 `../assets/...`，而它位于 `site/` 根，Chrome 按规范解析到
  不存在的 `C:/DSED/.../assets/`，CSS/JS/头像全部 404。改为根级相对路径
  `assets/...` 后样式恢复
- **创建时间改写**：版块信息页的"创建于 2020年4月24日"按用户要求改为
  ISO 格式 `2020-04-24`（规则正文保留原文不变）
- **video_review.md 三语化**：`video_review_CN.md`（中文，人工审核原文，
  仅加语言链接并把代理细节改为"在网络代理环境下"）；`video_review.md`
  改为英文译本（默认语言，与 README 命名一致）；新增 `video_review_JA.md`
  日文译本。全部 49 条目逐条翻译审核决定，ID/URL/文件名/标题/数值原样保留
- **文档引用更新**：README 三语中残留的 `video_review/video_review.md`
  旧路径改为三语文件名

## 第 8 轮（2026-11-11）：tools 独立打包、README 行宽恢复

### 完成

- **新增 tools 交付包**：`r-rorochan_1999_tools_202611.tar.gz`（约 0.1 MB，
  25 个文件），包含 `tools/` 全部脚本与运行日志（仅排除 Python 缓存
  `__pycache__`）。至此 raw / site / tools 三个文件夹各有独立 tar.gz，
  每个文件夹的全部文件都在对应包内；md 文档不打包、随目录分发
- **README 新增"交付包说明"章节**（三语），逐一说明各 tar.gz 的内容范围
  与排除项；复现方法的打包命令加入 tools 行
- **README_CN.md 行宽恢复为标准宽度**：之前多处长段未换行（最宽达 306
  显示列），统一重排为不超过 88 显示列（与英文版一致）；目录树过长行
  的注释精简，树的注释列对齐不变。README_JA.md 同步修正残余宽行

## 第 9 轮（2026-11-11）：在线链接与发布指南、about 页链接

### 完成

- **README 三语新增"在线发布"章节**：GitHub 仓库与 Internet Archive
  条目链接，预留 Cloudflare Pages 域名位置；并新增"手动上传指南
  （不用命令行）"章节：GitHub 网页上传 + Release 传大包（100MB 与
  2GB 限制说明）、archive.org 条目编辑与 metadata、Cloudflare Pages
  Direct Upload 步骤及 20MB 单文件限制提示
- **about 页面三语正文新增"在线获取"段**：含 GitHub 与 Internet
  Archive 两个外链（target="_blank" rel="nofollow"），随站点构建
  生成
- **提示**：`site/assets/media/jynesa/DASH_1080.mp4`（21.3MB）超出
  Cloudflare Pages 的 20MB 单文件上限，已在指南中写明处理方案
  （部署用压缩副本 / R2），需要时再做

## Round 10（2026-12-19）：音频回填、技术流程文档、AGENTS.md

### 已完成

- **18 个视频中的 15 个回填音频**：v.redd.it 的 DASH 将视频与音频分作
  独立文件；从各帖 `DASHPlaylist.mpd` 清单定位音频轨（`DASH_audio.mp4`，
  CMAF 时代上传为 `CMAF_AUDIO_64.mp4`）取回，经 ffmpeg 流复制无损合流入
  已存档 mp4——`raw/media/` 与 `site/assets/media/` 两份同步替换，文件名
  不变。新增工具 `tools/merge_audio.py`；逐帖记录见
  `raw/audio_merge.json`。其余 3 个视频（ivluuy、jlz7dc、jlz7q4）源上传
  本身无音轨，保持无声
- **刷新音视频清单**：`media_av_scan.json` / `media_av_review.txt` 按
  当前 raw 目录重新生成（18 个视频，合计约 123.5 MB，magic-byte 校验
  同前）
- **README 新增"技术流程"一节**（三语）：从 Arctic Shift 文本抓取
  （重叠游标、退避重试、聚合核对）到媒体抓取、视频人工审核暂停点、
  音频回填、站点构建、打包发布的完整管线
- **新增三语 `AGENTS.md`**：项目性质与内容警告、硬性规则（剔除条目永不
  抓取、raw/ 只增不改、file:// 约束、三语同步）与构建/校验/打包命令
- **数字更新**：媒体总量约 420 MB → 约 432 MB；jynesa `DASH_1080.mp4`
  21.3 MB → 23.7 MB（Cloudflare Pages 说明）

### 数据变化

- 视频：18 个文件，其中 15 个现含 aac 音轨（约 +8.8 MB）
- 媒体总量：1,320 个文件，约 432 MB

## Round 11（2026-12-19）：Cloudflare 直传部署副本、重新打包、发布 Release "RSA2026NOV"

### 已完成

- **唯一超限文件的部署转码**：`site/assets/media/jynesa/DASH_1080.mp4`
  （23.7 MB，超出 Cloudflare Pages 单文件 20 MB 上限）已转码为 4.75 MB
  （H.264 CRF 18——仅视频流重编码、画质与源片肉眼无差异；音频流复制、
  逐比特相同）并就地替换，`site/` 文件夹因此可直接上传
  Pages。23.7 MB 原始文件保留在 `raw/media/`；部署副本同时存于
  `raw/media_compressed/jynesa/DASH_1080.mp4`，替换记录见
  `raw/media_substitutes.json`（同 17sgdyz 机制）。站点现有任何文件
  均不超过 20 MB
- **README 注明原板块删除**（三语）：r/rorochan_1999 原板块近期因无人
  管理而被删除；本存档保存其完整公开历史
- **从当前目录树重新打包三个 tar.gz**（raw 排除 `.inprogress`、site、
  tools 排除 `__pycache__`）
- **发布 GitHub Release `RSA2026NOV`**：以三个 tar.gz 包与十份三语
  md 文档作为 release 资产

### 数据变化

- 站点：无超过 20 MB 的文件（jynesa 部署副本 4.75 MB）
- raw：除新增 `media_compressed/jynesa/` 副本与
  `media_substitutes.json` 记录外无变化
