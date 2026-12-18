# RSA2026NOV - r/Rorochan_1999 Subreddit Archive (2026 November)

[中文](README_CN.md) | [English](README.md) | [日本語](README_JA.md)

> **内容警告**：本存档为纪念日本主播 Rorochan_1999（2013 年去世）的 Reddit 板块
> r/rorochan_1999 的完整离线备份，含自杀题材的讨论与纪念内容。请酌情浏览。
> 尊重逝者，请勿传播或索要事件相关实况影像。

## 项目简介

r/rorochan_1999 是 2020 年 4 月建立的社区纪念与讨论板块。本存档在板块被
限制发帖（restricted）之后，完整保存其**全部公开历史数据**：自 2020-04-24
建板起，至 **2026-10-26 板块被限制发帖前最后一条帖子**（u/Benjamin_Sanchez22
发布的《Something that isn't talked about much about Rorochan.》）为止，无任何缺口。

原板块近期已因无人管理而被删除；本存档保存其完整的公开历史。

## 在线发布

- GitHub 仓库：<https://github.com/doincyberspace/RSA2026NOV>
- Internet Archive：<https://archive.org/details/RSA2026NOV>
- 网页版（Cloudflare Pages）：部署后把 \https://rsa2026nov.pages.dev  之类的域名补回本节

## 手动上传指南（不用命令行）

三个平台全部用浏览器操作。先在本目录准备好：三个 tar.gz
（raw / site / tools）、文档 md 文件、以及解压出来的 `site/` 文件夹。

### GitHub（<https://github.com/doincyberspace/RSA2026NOV>）

1. 登录后打开仓库页面 → **Add file** → **Upload files**（空仓库则直接
   点 "uploading an existing file"）
2. 拖入：`README*.md`、`UPDATE*.md`、`video_review*.md`、
   `r-rorochan_1999_tools_202611.tar.gz`（0.1 MB，没问题）；填 commit
   message → **Commit changes**
3. **大包走 Release**：仓库页 → **Releases** → **Draft a new release**
   → 填 tag（如 `2026-11`）→ 把 `r-rorochan_1999_raw_202611.tar.gz`
   （434 MB）与 `r-rorochan_1999_site_202611.tar.gz`（403 MB）拖到
   "Attach binaries" → **Publish**。Release 单文件上限 2 GB，够用
4. 注意：**普通 git 文件单文件不能超过 100 MB**，所以三个大 tar.gz
   千万别走步骤 2 的普通上传，只走 Release

### Internet Archive（<https://archive.org/details/RSA2026NOV>）

1. 注册/登录 archive.org，打开上面的条目页 → 右侧 **Edit** →
   **Edit page**（若条目不存在：右上角 Create → New item 新建）
2. 填 metadata：title、description（可贴"项目简介"一段）、
   Subject（如 `reddit; subreddit; archive; memorial`）、Language
   勾 zh/en/ja、License 按需（数据和文本建议 CC0-BY，代码 MIT）
3. 在 upload 区把三个 tar.gz 全部拖进去 → **Save changes**。
   IA 没有实用的单文件大小上限，434 MB 正常
4. 回到详情页确认 "DOWNLOAD OPTIONS" 列出三个包；条目页可粘贴
   README 的链接作为描述

### Cloudflare Pages（发布网页版）

1. 登录 <https://dash.cloudflare.com> → 左侧 **Workers & Pages** →
   **Create** → **Pages** 选项卡 → **Direct Upload**
2. 项目名填 `rsa2026nov` → Create project
3. 把 `site/` 文件夹**里面的内容**（不是 site 文件夹本身）拖进上传区
   → **Deploy**
4. 完成，得到 `https://rsa2026nov.pages.dev` 之类的域名；把域名填回
   本文件"在线发布"一节与 about 页（about 页链接在构建脚本中改）
5. **注意**：Pages 单文件上限 20 MB。唯一超限的文件
   `site/assets/media/jynesa/DASH_1080.mp4` 已就地替换为 20 MB 以下的
   **部署用转码副本**（23.7 MB 原始文件保留在 raw 包内，同 17sgdyz 替换
   机制，记录见 `raw/media_substitutes.json`），因此 `site/` 文件夹可
   直接上传 Pages。该转码仅重编码视频流（H.264 CRF 18，画质与源片肉眼
   无差异）；音轨为逐比特相同（流复制，未重编码）。改用 R2 存大文件
   不推荐，破坏离线完整性

| 项目              | 数量                         |
| --------------- | -------------------------- |
| 帖子（submissions） | 1,987                      |
| 评论（comments）    | 14,052（其中顶级 7,934）         |
| 独立发帖者           | 909                        |
| 帖子时间范围          | 2020-04-24 … 2026-10-26    |
| 评论时间范围          | 2020-04-30 … 2026-10-29    |
| 媒体文件（本地存档成功）    | 1,320 个（约 432 MB，含 18 个视频） |
| 死链 / 未能获取       | 224 条（全部记录原因）              |

## 数据来源

- 文本：Arctic Shift（arctic-shift.photon-reddit.com）REST API，`created_utc`
  升序分页遍历，免凭据；行数与其年度聚合统计逐项核对一致
- 媒体：reddit CDN（i.redd.it / v.redd.it / 缩略图服务器），在网络代理环境下
  抓取；网络受限期间部分图片经公共图片代理 images.weserv.nl 取回

## 技术流程

1. **文本抓取**——Arctic Shift REST API（arctic-shift.photon-reddit.com），
   按 `created_utc` 升序分页，采用"重叠游标"（after = 上一页最后时间戳
   − 1s）加 ID 去重，修复排他游标丢失边界行的问题；422 超时按指数退避
   重试。行数与 Arctic Shift 自身年度聚合统计逐项核对
   （`raw/stats.json`）。全程不使用 Reddit API、无需凭据
2. **媒体抓取**——从帖子 JSON 提取全部媒体 URL（i.redd.it / v.redd.it /
   画廊 / 缩略图 / 外部图床），由 `tools/download_media.py` 按帖子 ID
   组织下载。网络封锁期间图片经公共图片代理 images.weserv.nl 取回；
   视频随后直连（代理环境下）补齐。所有失败逐条记录状态与原因于
   `raw/dead_links.json`；文件类型经 magic-byte 校验
   （`tools/scan_media.py`）
3. **视频人工审核（强制暂停点）**——下载前全部 50 个视频条目经项目
   负责人逐条审核（`video_review_CN.md` 及英/日译版）。标记为自杀直播
   内容的 6 条从未下载，1 条放弃，20 条取回，23 条确认源站已删除；
   另 2 条后因潜在版权风险移除（`raw/removed_media.json`、
   `raw/video_decisions.json`）
4. **音频回填（2026-12-19）**——v.redd.it 的 DASH 将视频与音频分作独立
   文件；从各帖 `DASHPlaylist.mpd` 清单定位音频轨（`DASH_audio.mp4` /
   `CMAF_AUDIO_64.mp4`）取回，并无损合流入 15 个已存档 mp4
   （`tools/merge_audio.py`，记录见 `raw/audio_merge.json`）。其余 3 个
   视频源上传本身无音轨，保持无声
5. **站点构建**——`tools/build_site.py` 渲染整个站点（三语界面、
   file:// 兼容、数据内联为 `window.POSTS`）；`tools/validate_site.py`
   校验（0 错误）
6. **打包发布**——Windows 自带 `tar` 按文件夹分包（raw / site / tools）；
   文档 md 随目录分发；超过 100 MB 的包走 GitHub Releases

## 目录结构

```
rsa2026nov/
├── raw/                          原始数据（交付物）
│   ├── submissions.json          全部帖子（保留原始 Pushshift 风格字段）
│   ├── comments.json             全部评论
│   ├── media/                    按帖子 ID组织的媒体文件 <post_id>/<file>
│   ├── media_index.json          URL → 本地路径映射（含状态与原因）
│   ├── dead_links.json           全部失败媒体项清单（含 HTTP 状态/原因）
│   ├── media_av_scan.json        视频/音频清单（magic-byte 校验）
│   ├── media_av_review.txt       人工审查用清单
│   ├── media_compressed/         部署用压缩副本（原始文件保留在 media/）
│   ├── media_substitutes.json    站点部署用的媒体替换映射
│   ├── removed_media.json        被人工审核剔除的文件
│   ├── video_decisions.json      视频人工审核决定
│   ├── stats.json                校验统计
│   ├── crosscheck_pullpush.json  PullPush 交叉校验记录（未执行，见下）
│   ├── subreddit_info.json       板块说明与规则（保留原文）
│   └── .inprogress/              抓取中间文件（非交付内容）
├── site/                         可浏览静态站点（交付物）
│   ├── index.html                主页：搜索/排序/标签筛选/媒体筛选
│   ├── about.html                关于本存档
│   ├── post/<id>.html            每帖一页（正文/媒体/完整评论树）
│   └── assets/                   样式、三语脚本、本地媒体副本
├── tools/                        全部脚本（随档保留，另附 tools 包）
├── README.md / README_CN.md / README_JA.md   说明文档（英/中/日）
├── UPDATE.md / UPDATE_CN.md / UPDATE_JA.md   变更日志（英/中/日）
├── video_review.md                视频人工审核清单（英译版，共有）
├── video_review_CN.md             视频人工审核清单（中文原文）
├── video_review_JA.md             视频人工审核清单（日译版）
```

## 浏览方式

解压 `r-rorochan_1999_site_202611.tar.gz`，双击 `index.html` 即可。
站点为纯静态页面（file:// 协议可直接打开，断网功能完整）：

- **版块信息页**（`subreddit.html`）：板块说明、创建时间、十条规则与版主，保留原文
- **用户名链接**：点击任意用户名（帖子、评论、列表）在新标签页打开其 Reddit 主页
- **分页 / 瀑布流**：主页与帖子页评论均可切换分页（每页 25 条）与无限滚动
  瀑布流，设置保存在浏览器 localStorage
- **搜索**：按标题 / 正文 / 作者关键词过滤，大小写不敏感
- **排序**：最新在前 / 最旧在前 / 顶数最多 / 顶数最少
- **筛选**：按帖子标签（flair）多选；可叠加"仅显示含媒体"开关
- **三语界面**：中文 / English / 日本語（右上角切换，设置保存在浏览器
  localStorage，首次打开按浏览器语言自动选择）
- **日期**：一律显示绝对日期（YYYY-MM-DD）
- 已删除帖文以标题删除线 + "已删除" 标注

## 敏感内容处置

- **本事件相关的自杀直播原始视频/音频一律不在交付物中**：经逐条人工审核
  （`video_review_CN.md`，英文版 `video_review.md`、日文版
  `video_review_JA.md`），标记"剔除"的视频（共 6 条：1vzchqi、iey3u4、
  ioqdkl、ix4wpm、jnkw33、kvr2s9）从未下载，其缩略图亦已从交付物移除
  （`raw/removed_media.json`）
- 已获取的 18 个视频均为人工审核判定为无害的纪念、翻唱、绘画过程等内容；另有
  23 个视频经重试确认为源站已删除（死链），1 个按审核决定放弃抓取（源站媒体
  损坏）；另因潜在版权风险移除 2 个视频（v71dzv、or0cpw）及其缩略图（原帖
  作者翻奏/转载的受版权保护作品）
- **音频**：18 个已存档视频中的 15 个带有原音频轨（2026-12-19 将 v.redd.it
  DASH 的独立音频流无损合流入 mp4，见 `raw/audio_merge.json`）；其余 3 个
  （ivluuy、jlz7dc、jlz7q4）源上传本身不含音轨，保持无声
- 其余全部内容（含对事件的严肃讨论）按原样归档，不做内容审查

## 已知限制

1. `raw/.inprogress/` 为分页抓取的中间文件，内容与最终 JSON 重复，打包时
   排除；`raw/` 其他文件为最终结果
2. 部分媒体为死链或被剔除（源站已删除 / 审核剔除 / 版权移除）：224 条，逐条
   记录于 `dead_links.json`
3. PullPush 字段交叉校验未执行：api.pullpush.io 在抓取网络中不可达（连接被
   重置）；已用 Arctic Shift 自身的聚合统计替代核对（行数与年度分桶完全
   一致），见 `raw/stats.json`
4. 抓取环境曾对 reddit 系域名存在网络层封锁（i.redd.it 等无法直连），该期间
   的部分图片经公共图片代理 images.weserv.nl 取回；视频后来在网络代理环境下
   补齐（剔除项除外）。早期未能获取的条目已在后续轮次复核并记录

## 复现方法

```powershell
# 在网络代理环境下运行（按你的实际代理填写）
$env:HTTP_PROXY="http://proxy:port"; $env:HTTPS_PROXY="http://proxy:port"
py tools\fetch_arctic_shift.py    # 阶段 1：文本抓取
py tools\verify_stats.py          # 数据校验
py tools\download_media.py        # 阶段 2：媒体抓取（尊重 video_decisions.json）
py tools\scan_media.py            # 视频/音频扫描
py tools\build_site.py            # 阶段 3：站点生成
py tools\validate_site.py         # 站点校验
py tools\prepackage_report.py     # 打包前报告
# 打包（Windows 自带 tar。raw / site / tools 三个文件夹的全部文件
# 分别包含在对应的 tar.gz 中，文档 md 文件不在包内）
tar -czf r-rorochan_1999_raw_202611.tar.gz -C C:\DSED\rsa2026nov ^
    --exclude .inprogress raw
tar -czf r-rorochan_1999_site_202611.tar.gz -C C:\DSED\rsa2026nov site
tar -czf r-rorochan_1999_tools_202611.tar.gz -C C:\DSED\rsa2026nov tools
```

## 交付包说明

- `r-rorochan_1999_raw_202611.tar.gz`：`raw/` 文件夹的**全部**文件
  （抓取中间目录 `.inprogress/` 除外），即完整原始数据
- `r-rorochan_1999_site_202611.tar.gz`：`site/` 文件夹的**全部**文件，
  即可直接浏览的静态站点
- `r-rorochan_1999_tools_202611.tar.gz`：`tools/` 文件夹的**全部**文件，
  即全部构建/抓取/校验脚本
- 本目录下的 `README*.md`、`UPDATE*.md`、`video_review*.md` 为文档，
  不在任何 tar.gz 包内（随目录分发）
