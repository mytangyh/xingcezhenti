# 把工作台用起来

## Windows：第一次安装

1. 安装 Python 3.12 和 Node.js 24 LTS（含 npm），关闭并重新打开终端。推荐放在你自己的可写目录，不要放在 Program Files。
2. 打开 `xingce_project`，双击 `setup.cmd`。它会建立 `.venv`、安装固定后端依赖、构建前端，再校验内容。首次安装需要联网；失败时窗口保留错误。
3. 若提示缺少内容，这表示程序已准备，但**公开源码没有私有题库**。按照下节恢复内容后再次校验。安装程序不会生成假题，不会删除 `releases` 或 `userdata`。
4. 校验通过后，每次双击 `start.cmd`。服务就绪后会打开浏览器；如未打开，访问 http://127.0.0.1:8765 。保留启动窗口，结束时按 Ctrl+C。

`setup.cmd` 与 `start.cmd` 不需要 PowerShell 激活权限。不建议修改系统执行策略。安装可以重试，已有虚拟环境会复用；损坏或跨系统复制的 `.venv` 请重命名后重新安装，不要移动个人数据。

## 恢复已有私有内容

- 若你拿到的是此前的 **25 个内容分卷**：全部放在同一目录，按包内说明解压并保留目录结构，运行包内 `assemble_content.py`，等到 `ALL FILES VERIFIED`。不要把单个分卷传给导入命令，也不要把 3 个重建输入分卷当作可练内容。
- 将组装结果的完整 `xingce_project/releases/` 放到当前项目对应目录，检查存在 `releases/current.json` 和它指向的版本目录。保留全部 JSONL、数据库、manifest 和 assets。若当前目录已存在同版本，不要覆盖，先运行检查；需要恢复时先备份。
- 如果你拿到的是**完整、可信的单个交付 ZIP**，可在本目录终端运行：

```powershell
.\setup.cmd --import-zip "D:\下载\完整内容包.zip" --trusted-content
```

导入仅恢复 ZIP 中 `xingce_project/releases/`，拒绝覆盖同名版本，不恢复旧源码或个人记录；成功会切换当前内容版本。哈希校验不代表发行者签名，只使用可信来源。已有同版本时报错是保护措施，去掉 `--import-zip` 再校验，不要删除内容来消除提示。

恢复后检查：

```powershell
.\.venv\Scripts\python.exe start_workbench.py --check
.\.venv\Scripts\python.exe start_workbench.py --diagnose
```

没有内容包时安装尚不能完成使用验收，需要从原私有交付取回内容，不要用公开源码替代数据包。

## macOS / Linux

从 `xingce_project` 目录运行 `./setup.sh`，恢复内容步骤同上，然后 `./start.sh --open-browser`。已拥有可信预构建前端时，可显式 `python3 setup_workbench.py --use-existing-dist`，无需 Node。正常启动不需要 Node，也不调用收费 API。

## 常见问题

- **缺少 Python / Node / npm**：安装上述工具后重新打开终端。运行 `python --version`（Windows 也可 `py -3.12 --version`）、`node --version` 和 `npm --version` 核实。
- **下载依赖失败**：检查联网或代理，修复后重跑安装。不要使用陌生安装脚本，不需要管理员权限。
- **缺少前端**：重跑安装构建，不要在缺少 dist 时使用 `--use-existing-dist`。
- **端口被占用**：先关闭旧工作台窗口，或运行 `start.cmd --port 8766`。请只在一个窗口运行同一套个人数据。
- **内容校验失败**：不要跳过校验；重新获取可信的完整内容，保留原数据以便排查。
- **个人记录在哪**：默认 `userdata/`，与 `releases/` 分开。日常用界面备份，升级前也备份；不要把这些目录提交公开仓库。

## 第一次使用建议

先看当前内容版本与可练数量，再从“今日路线”选择 20 分钟；完成练习并提交后查看复盘。退出前做一次个人数据备份。内容数量以实际校验结果为准，代码更新不等于私有内容已更新。

## 验证边界

安装编排有合成自动测试。云端测试不等于 Windows 实机通过；Windows 双击安装、浏览器启动和真实私有数据恢复仍需在目标机器验收。全量内容流水线依赖 `fcntl`，须用 Linux/macOS/WSL，不是本入口的运行前提。
