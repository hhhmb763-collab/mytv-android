# 上游基线与同步机制

- 上游仓库：https://github.com/mytv-android/mytv-android（AGPL-3.0）
- 上游源码分支：`stable`（上游 `main` 分支与 Release 标签只有文档、无源码，故不跟踪 Release 标签）
- 当前基线提交：`49f4232e961f316240721b34180ce2906017c571`（2026-12-11，上游将开源协议更正为 AGPL-3.0）
- 适配版版本：v0.0.1（versionCode 1），与上游版本号独立递增
- 机器可读记录：`.github/upstream.json`（自动同步 workflow 以此判断上游是否有新提交）

## 自动同步流程

`.github/workflows/upstream-sync.yml` 每 6 小时（及手动触发）执行：

1. 读取上游 `stable` 分支最新提交，与 `.github/upstream.json` 的基线比较；相同则结束，不发版。
2. 不同则 fetch 上游并 merge 进本仓库 `main`（适配版改动是 main 上的提交，合并保留）。
3. 合并冲突：自动开/更新 Issue 列出冲突文件，workflow 失败，不发版。
4. 合并干净：递增适配版 patch 版本与 versionCode，更新 CHANGELOG 与基线记录，提交并打标签。
5. 调用 `build-release.yml` 云端构建 armeabi-v7a（arm32）签名 APK，校验包名/版本/ABI/签名后发布 Release；构建失败自动开 Issue。

## 适配版改动清单（相对上游）

- 包名：`io.github.hhhmb763.mytv`（disguised/x5offline 变体为 `.disguised` / `.x5offline` 后缀），只改 applicationId。
- 设置开关「启动时自动进入全部频道」默认关闭（Configs / MainScreen / MainActivity / 设置外观页 / 设置搜索 / 三语文案）。
- 检测更新指向本仓库 GitHub Releases，GitHub 解析器按 ABI+变体选资产。
- 版本号由 `VERSION_NAME`/`VERSION_CODE` 环境变量注入，默认 0.0.1/1。
- 只构建 arm32：Gradle ABI splits 只含 armeabi-v7a，更新检测固定选 armeabi-v7a 资产（v0.0.1 首发曾附带 arm64 包）。
- 上游 `build.yml` 改为仅手动触发并移除写死的第三方令牌；新增适配版构建与上游同步 workflow。
