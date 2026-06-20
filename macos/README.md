# macOS Version

此版本適合 macOS 使用。Apple Silicon 與 Intel Mac 都可使用 CPU 模式，速度會比 GPU 慢，但適合教學示範、短句生成與本機測試。

## Install

在專案根目錄執行：

```bash
bash macos/install_macos.sh
```

安裝內容：

- 建立 `.venv`
- 安裝 `torch`
- 安裝 `voxcpm`
- 安裝 `sounddevice`、`resampy`、`gradio`
- 寫入 `.gpu_type=cpu`

## Start

```bash
bash macos/start_macos.sh
```

然後打開：

```text
http://127.0.0.1:7860
```

## Notes

- 首次生成語音會下載 VoxCPM2 模型，約 5GB。
- CPU 推論較慢，建議先用短句測試。
- `voices/` 與 `output/` 都是本機資料，不會被推送到 GitHub。
