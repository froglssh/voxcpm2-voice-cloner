#!/usr/bin/env python3
"""
clone.py - 用 VoxCPM2 Ultimate Cloning 生成你的克隆語音。

預設使用「三師爸」聲音。也可以用 --voice 指定其他聲音，或用 --reference/--text-file 自訂。

用法：
  python clone.py "你好，這是我的克隆聲音。"
  python clone.py "文字" --voice 三師爸
  python clone.py --file my_script.txt
  python clone.py "文字" --output output/my_voice.wav
  python clone.py "文字" --reference my_ref.wav --text-file my_ref_text.txt
"""

import os
import sys
import time
import argparse

REPO_DIR = os.path.dirname(os.path.abspath(__file__))

def detect_device():
    """從 install.ps1 產生的 .gpu_type 讀取，或自動偵測。"""
    gpu_type_file = os.path.join(REPO_DIR, '.gpu_type')
    if os.path.exists(gpu_type_file):
        with open(gpu_type_file, 'r', encoding='utf-8') as f:
            gpu_type = f.read().strip()
    else:
        import torch
        if torch.cuda.is_available():
            gpu_type = 'cuda'
        elif hasattr(torch, 'xpu') and torch.xpu.is_available():
            gpu_type = 'xpu'
        else:
            gpu_type = 'cpu'

    device_map = {'cuda': 'cuda', 'xpu': 'xpu', 'cpu': 'cpu'}
    return device_map.get(gpu_type, 'cpu')


def resolve_voice_files(voice, reference_override, text_override):
    """根據 voice 名稱解析參考音和逐字稿路徑。"""
    voice_dir = os.path.join(REPO_DIR, 'voices', voice)
    reference = reference_override or os.path.join(voice_dir, 'ref_voice.wav')
    text_file = text_override or os.path.join(voice_dir, 'prompt.txt')
    return reference, text_file


def preprocess_text(text, emotion, rhythm):
    import re
    # Process emotion tags
    if emotion == 'laughter':
        text = "[laughter]" + text.replace("，", "，[laughter]").replace("。", "。[laughter]")
    elif emotion == 'sigh':
        text = "[sigh]" + text.replace("，", "，[sigh]").replace("。", "。[sigh]")
    elif emotion == 'gasp':
        text = "[gasp]" + text.replace("，", "，[gasp]").replace("。", "。[gasp]")
        
    # Process rhythm tags
    if rhythm == 'uv_break':
        text = text.replace("，", "，[uv_break]").replace("。", "。[uv_break]")
    elif rhythm == 'lbreak':
        text = text.replace("，", "，[lbreak]").replace("。", "。[lbreak]")
        
    # Clean up double tags if any
    text = re.sub(r'(\[[a-z_]+\]\s*)+', r'\1', text)
    return text


def main():
    parser = argparse.ArgumentParser(description='VoxCPM2 Ultimate Cloning 語音生成')
    parser.add_argument('text', nargs='?', help='要生成的文字')
    parser.add_argument('--file', '-f', help='從文字檔讀取要生成的內容')
    parser.add_argument('--output', '-o', default='output/cloned_voice.wav',
                        help='輸出檔案路徑（預設: output/cloned_voice.wav）')
    parser.add_argument('--voice', '-v', default='三師爸',
                        help='聲音名稱，對應 voices/ 目錄（預設: 三師爸）')
    parser.add_argument('--reference', '-r',
                        help='覆蓋參考音檔路徑（預設由 --voice 決定）')
    parser.add_argument('--text-file', '-t',
                        help='覆蓋逐字稿檔案路徑（預設由 --voice 決定）')
    parser.add_argument('--device', '-d', help='強制指定裝置 (cuda/xpu/cpu)')
    parser.add_argument('--inference-timesteps', type=int, default=10, help='聲音精緻度（擴散步數，預設 10）')
    parser.add_argument('--cfg-value', type=float, default=2.0, help='聲音還原度（CFG Scale，預設 2.0）')
    parser.add_argument('--denoise', action='store_true', help='是否降噪參考音檔')
    parser.add_argument('--normalize', action='store_true', help='是否對輸入文字進行正規化')
    parser.add_argument('--pitch', type=float, default=0.0, help='音調調整（半音，例如 +1.5 或 -1.0）')
    parser.add_argument('--speed', type=float, default=1.0, help='播放速度調整（例如 1.2 或 0.9）')
    parser.add_argument('--eq-mode', default='none', choices=['none', 'clarity', 'warm', 'telephone'], help='等化器音質模式')
    parser.add_argument('--emotion', default='none', choices=['none', 'laughter', 'sigh', 'gasp'], help='說話情緒模式')
    parser.add_argument('--rhythm', default='none', choices=['none', 'uv_break', 'lbreak'], help='說話節奏模式')
    args = parser.parse_args()

    # 取得要生成的文字
    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            gen_text = f.read().strip()
    elif args.text:
        gen_text = args.text
    else:
        print('錯誤：請提供要生成的文字，或用 --file 指定文字檔。')
        print('範例: python clone.py "你好，這是我的克隆聲音。"')
        sys.exit(1)

    # 預處理文字（情緒與節奏）
    if args.emotion != 'none' or args.rhythm != 'none':
        gen_text = preprocess_text(gen_text, args.emotion, args.rhythm)
        print(f'預處理後文字: {gen_text}')

    # 根據 voice 名稱解析參考音和逐字稿
    reference, text_file = resolve_voice_files(args.voice, args.reference, args.text_file)

    # 檢查參考音檔
    if not os.path.exists(reference):
        print(f'錯誤：找不到參考音檔 {reference}')
        if args.voice:
            print(f'請先錄製「{args.voice}」聲音: python record.py --voice {args.voice}')
        sys.exit(1)

    # 讀取逐字稿
    if not os.path.exists(text_file):
        print(f'錯誤：找不到逐字稿檔案 {text_file}')
        sys.exit(1)
    with open(text_file, 'r', encoding='utf-8') as f:
        prompt_text = f.read().strip()

    # 偵測裝置
    device = args.device or detect_device()

    # 載入模型
    from voxcpm import VoxCPM
    import soundfile as sf

    print(f'聲音: {args.voice}')
    print(f'裝置: {device}')
    print('載入 VoxCPM2 模型（首次會下載權重，約 4.7GB）...')
    t0 = time.time()
    model = VoxCPM.from_pretrained(
        'openbmb/VoxCPM2',
        load_denoiser=False,
        device=device,
        optimize=False,
    )
    print(f'模型載入完成，耗時 {time.time()-t0:.1f}s')

    # 生成語音
    print(f'生成中（{len(gen_text)} 字）...')
    t1 = time.time()
    wav = model.generate(
        text=gen_text,
        prompt_wav_path=reference,
        prompt_text=prompt_text,
        reference_wav_path=reference,
        cfg_value=args.cfg_value,
        inference_timesteps=args.inference_timesteps,
        denoise=args.denoise,
        normalize=args.normalize,
    )
    elapsed = time.time() - t1
    sample_rate = model.tts_model.sample_rate
    duration = len(wav) / sample_rate
    print(f'生成完成，耗時 {elapsed:.1f}s（原始語音長度 {duration:.1f}s，RTF={elapsed/duration:.1f}）')

    # 後處理音訊
    has_postprocessed = False
    
    # 1. 音調與語速調整
    if args.pitch != 0.0 or args.speed != 1.0:
        import librosa
        print(f'音訊後處理：音調={args.pitch:+g}半音，語速={args.speed:g}x')
        if args.pitch != 0.0:
            wav = librosa.effects.pitch_shift(wav, sr=sample_rate, n_steps=args.pitch)
        if args.speed != 1.0:
            wav = librosa.effects.time_stretch(wav, rate=args.speed)
        has_postprocessed = True

    # 2. 等化器調整
    if args.eq_mode != 'none':
        from scipy import signal
        import numpy as np
        print(f'音訊後處理：套用等化器模式 - {args.eq_mode}')
        if args.eq_mode == 'clarity':
            sos = signal.butter(2, 3000, 'hp', fs=sample_rate, output='sos')
            highs = signal.sosfilt(sos, wav)
            wav = wav + 1.2 * highs
        elif args.eq_mode == 'warm':
            sos = signal.butter(2, 300, 'lp', fs=sample_rate, output='sos')
            lows = signal.sosfilt(sos, wav)
            wav = wav + 1.2 * lows
        elif args.eq_mode == 'telephone':
            sos = signal.butter(2, [300, 3400], 'bp', fs=sample_rate, output='sos')
            wav = signal.sosfilt(sos, wav)
        has_postprocessed = True

    # 如果有做後處理，進行音量正規化以防止破音
    if has_postprocessed:
        import numpy as np
        peak = np.abs(wav).max()
        if peak > 0:
            wav = wav / peak * 0.95

    # 存檔
    os.makedirs(os.path.dirname(args.output) or '.', exist_ok=True)
    sf.write(args.output, wav, sample_rate)
    print(f'已存檔: {args.output}')


if __name__ == '__main__':
    main()
