# AzurLua-NoFade

**角色反虚化** · camera.nofade **0.1.2**

Author: **horizon8964** · [MIT](LICENSE) · Windows x64

This repository contains only this optional mod. The loader and EXE manager are maintained separately in **AzurLua**.

## 安装 / Install

1. 先安装独立仓库 AzurLua 的 EXE 加载器（推荐 0.2.19，运行时脚本需 0.2.12+）。
2. 从本仓库 Releases 下载 `camera.nofade-0.1.2.zip`。
3. 在管理器点击 **导入 Lua 模组**，选择 ZIP 后勾选启用；导入默认关闭。
4. 正常启动游戏进入大世界，在管理器打开此模组配置。

## 使用

启用后关闭自机俯视和近距离虚化，并修复宿舍人物靠近镜头时仍会虚化的问题。宿舍内临时关闭人物遮挡淡出，物理碰撞保持原值；退出宿舍恢复大世界 NPC 遮挡，停用恢复原参数。宿舍效果已在实际游戏中验证。

AzurLua 0.2.19+ 可在“获取模组 → 可更新”直接更新，保留启用状态和配置；旧管理器可先升级加载器。

## Tests and packaging

Build the separate AzurLua source, then run:

```powershell
powershell -ExecutionPolicy Bypass -File .\test.ps1 -LoaderRoot ..\AzurLua
python tools/package.py --output release
```

The test fixture/runtime are supplied by the loader tree; module source is only under `mod/`. Packaging creates one ZIP that the manager can import and refuses to overwrite an existing archive.

## Compatibility

Currently tested on the Chinese client. Other clients and game versions require runtime/API validation. No game models, textures, executables, personal configuration or runtime logs are included.
