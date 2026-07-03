# AI 学习宝典 · 运营状态存档

> 最后更新：2026-07-03

## 当前状态

- **形态**：PyQt5 桌面应用，打包成单文件 `.exe`（约35MB），完全离线，不是网页/服务，**没有"部署"这个概念**
- **分发方式**：把 `dist/AI学习宝典.exe` 拷给用户，双击运行即可，数据存本地 `userdata.json`
- **GitHub**：https://github.com/harryjzhang69-web/ai-study-app （已同步，打包产物 `build/`/`dist/` 已被 `.gitignore` 排除，仓库里只有源码）
- 内容：10 章节 8.5万字 + 350题题库 + 模拟考试 + 错题本

## 换电脑须知

这是纯本地桌面软件，没有云服务器依赖。换电脑后：
- 想改源码 → `git clone` 仓库即可，跟平时一样
- 想重新打包 exe → 需要在新电脑装 Python + PyInstaller，跑 `py -m PyInstaller --clean AI学习宝典.spec`
- 之前打包好的 `dist/AI学习宝典.exe` 本身不在 GitHub 里（体积大+是产物不是源码），如果需要这个具体的 exe 文件，要从本地/网盘/Release 附件里找，不在仓库里

## 下次要做的事

暂无明确路线图记录，如果用户提出新需求（比如上架应用商店、加新章节），在这里补充。
