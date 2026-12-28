---
title: "用 Rust 实现本地 HTTPS 代理视频抓包、DASH 双轨重组与无损导出 MP4"
date: 2026-12-28T16:20:00+08:00
summary: "从架构选型到实测踩坑：用 Rust（hudsucker + SQLite FTS5 + FFmpeg）搭建本地 HTTPS 代理嗅探、206 分片重组、DASH 音视频双轨识别与一键自动化导出 MP4 工具。"
tags: ["rust", "architecture", "media-engineering"]
---

开源仓库：[jasoncai0/douyin-sniffer](https://github.com/jasoncai0/douyin-sniffer)（MIT）。

本文记录用 Rust 从零搭建一个本地视频抓包、分片重组、全文检索与无损 MP4 导出工具的架构选型、实现细节与真实踩坑过程。合规边界限定在个人学习调试与已授权内容的本地归档，不涉及绕过 DRM、SSL Pinning 或私有风控签名。

## 为什么选「本地 HTTPS 代理」而不是网卡裸抓包

抓包方案直接决定后续解析成本：

| 方案 | 原理 | 优点 | 缺点 |
| :--- | :--- | :--- | :--- |
| 本地 HTTPS 代理（采用） | 启动本地 MITM 代理并签发本地 CA 证书，拦截 HTTP/1.1 与 HTTP/2 媒体响应 | 直接拿到明文响应头与字节流，自动处理 TLS 与分帧 | 需要浏览器或测试环境配置代理 |
| 网卡原始抓包（pcap） | 通过 `pcap` / `pnet` 抓取网卡 TCP 包 | 对客户端无侵入 | HTTPS 流量加密无法直接解出视频载荷；需手写 TCP 重组、TLS 解密与 HTTP/2 解帧 |

因此整体架构采用「**本地 HTTPS 代理嗅探 + 分片流无损封装 MP4 + 本地 SQLite FTS5 索引**」三层设计：

{{< fig "diagrams/01-architecture.svg" "douyin-sniffer 整体三层架构与模块协作" >}}

## Rust 核心模块与依赖选型

项目拆成 6 个职责清晰的模块：

1. **URL 解析（`src/url_parser.rs`）**：解析抖音搜索页链接（`/search/<关键词>?modal_id=<id>`）或视频页链接，提取 `search_keyword`、`modal_id`（`aweme_id`）和规范视频页地址 `https://www.douyin.com/video/<id>`。
2. **本地 HTTPS 代理（`src/proxy.rs`）**：基于 `hudsucker 0.24` + `rcgen` + `rustls`（`aws-lc-rs`）实现本地 CA 签发与透明转发，同时从请求 URL 与 `Referer` 自动提取当前会话的 `modal_id` 和搜索词，给后续嗅探到的所有媒体流打标。
3. **媒体流嗅探与落盘（`src/sniffer.rs`）**：过滤 `video/*`、`audio/mp4`、`application/vnd.apple.mpegurl` 等媒体响应，解析 `Content-Range` 按精确字节偏移 `seek(start)` 直写磁盘，并内置 `fetch` 流式补全函数，大文件分块落盘不常驻内存。
4. **存储与全文检索（`src/storage.rs`）**：基于 `rusqlite`（内置 SQLite + FTS5），保存流元数据与 `stream_ranges` 字节区间表，支持按关键词、作者、`modal_id`、内容类型、最小体积、完整度多条件组合检索。
5. **无损封装与探测（`src/remux.rs`）**：封装本地 `ffmpeg`（`-c copy -movflags +faststart`）与 `ffprobe`，只做容器封装不做重编码，支持单流直出与 DASH 音视频双轨合流。
6. **自动化工作流（`src/workflow.rs`）**：将整套手工抓包流程固化为 `capture` 子命令，一键完成建代理、拉起隔离 Chrome、探测双轨、补全分片、合流导出与清理临时进程。

## 实测中踩到的 3 个真实问题与解法

在用真实搜索链接（关键词 `AAA宇宙边角料`，`modal_id=7723612505989336370`）端到端实测时，遇到了三个纸上设计容易忽略的工程细节：

### 1. 探测片与特效流干扰

页面刚打开时，代理最先抓到的是 `douyinstatic.com/obj/douyin-pc-web/uuu_265.mp4`（199 KB，2.6 秒，HEVC）以及 `byteeffecttos.com` 下的几十 KB 特效动画。前者是播放器启动时用于探测浏览器是否支持 H.265 硬件解码的测试片，并非目标视频。

解法：在自动化流程中过滤 `uuu_265.mp4`、`douyinstatic.com`、`byteeffecttos.com` 等静态探测/特效域，并结合 `--min-size`（默认 500 KB）与 `ffprobe` 流信息筛选真实正片轨道。

### 2. CDN 边缘节点漂移导致同流拆裂

实测播放目标视频时，发现同一条 19.8 MB 的 AAC 音频流：
- 首片（`bytes 0-6357`，包含 `ftyp` + `moov`）来自 `v11-weba.douyinvod.com`
- 后续媒体分片（`bytes 6358-...`）被播放器切到了 `v26-web.douyinvod.com`

如果按完整 `host + path` 计算 `stream_id`，会导致 `moov` 头和后续分片落进两个不同文件，`ffprobe` 直接报 `moov atom not found`。

解法：`compute_stream_id()` 对包含 `/video/tos/` 的点播路径剥离边缘节点主机名与前段签名路径，仅按对象路径与 `video_id` 计算 SHA-256；配合 SQLite 中的 `stream_ranges` 表按区间合并算法自动处理乱序与重叠 `206` 分片：

{{< fig "diagrams/02-range-reassembly.svg" "HTTP 206 乱序/重叠分片重组与 CDN 节点切换归一化" >}}

### 3. 长视频的 DASH 双轨分离与实时缓冲耗时

实测的这条视频总时长 **46 分 17 秒**，Web 端以 DASH 音视频分离形式下发：
- 视频轨：`hevc` 1280x720，`136,839,029` 字节（130.5 MB）
- 音频轨：`aac` 44100Hz 双声道，`20,778,868` 字节（19.8 MB）

浏览器正常播放只会按进度条逐步拉取前几 MB，如果纯靠播放器缓冲完要等 46 分钟。因此补齐了 `fetch` 能力：代理只要嗅探到视频轨与音频轨的首片与签名 URL，即可关闭浏览器，直接用异步 HTTP 流在 24 秒内拉完两条完整轨道，再交给 `ffmpeg -c copy` 无损合流：

{{< fig "diagrams/03-capture-workflow.svg" "capture 一键自动化工作流闭环与实测数据" >}}

## 快速上手与常用命令

环境要求：Rust 1.80+、`ffmpeg`/`ffprobe`、本机 Chrome/Chromium。

### 方式一：全自动一条命令（推荐）

```bash
git clone https://github.com/jasoncai0/douyin-sniffer.git
cd douyin-sniffer
cargo build --release

./target/release/douyin-sniffer capture \
  "https://www.douyin.com/search/AAA%E5%AE%87%E5%AE%99%E8%BE%B9%E8%A7%92%E6%96%99?aid=649a2b98-97cb-496c-82dc-a55f94f80a81&modal_id=7723612505989336370&type=general"
```

实测输出：

```json
{
  "modal_id": "7723612505989336370",
  "search_keyword": "AAA宇宙边角料",
  "video_stream_id": "9a37ddd7adb3c103731fc155",
  "audio_stream_id": "dcbf73e8cc787baea1062562",
  "output_mp4": "./data/exports/7723612505989336370-AAA宇宙边角料.mp4",
  "probe": {
    "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
    "duration_secs": 2777.272993,
    "size_bytes": 158674827,
    "codecs": ["hevc", "aac"]
  }
}
```

### 方式二：分步手动模式（适合需登录或人工过验证的页面）

```bash
# 1. 启动本地代理并绑定目标上下文
douyin-sniffer proxy --addr 127.0.0.1:8888 \
  --target-url "https://www.douyin.com/video/7723612505989336370"

# 2. 在挂了 127.0.0.1:8888 代理的浏览器中打开页面并播放视频

# 3. 使用 SQLite FTS5 检索已抓到的流
douyin-sniffer search --query "宇宙边角料" --min-size 500000

# 4. 流式补全剩余字节并双轨无损合流导出 MP4
douyin-sniffer fetch <video_stream_id> <audio_stream_id>
douyin-sniffer export <video_stream_id> --audio-stream-id <audio_stream_id>
```

### 测试验证

项目自带 5 项单元测试与 1 项端到端集成测试（本地用 `ffmpeg` 生成真实 H.264 + AAC 测试片 → 启动模拟 `206 Partial Content` 乱序重叠分片服务 → 经本地代理抓包重组 → FTS5 检索命中 → FFmpeg 无损导出并 `ffprobe` 校验），本地与 GitHub Actions CI 均可通过一条命令复跑：

```bash
cargo test
```
