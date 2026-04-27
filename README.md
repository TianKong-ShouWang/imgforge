# ImgForge — 批量图片处理工具

缩放、裁剪、旋转、水印、格式转换、压缩 —— 两种方式随心用。

## 方式一：交互式 CLI（推荐新手）

```bash
pip install -r requirements.txt
python main.py
```

Rich 美化终端界面，菜单式交互，带进度条和结果表格。

支持 5 种操作：
1. **缩放** — 等比/强制缩放
2. **裁剪** — 居中裁剪
3. **旋转** — 角度 / EXIF 自适应
4. **水印** — 文字水印
5. **格式转换** — JPG / PNG / WebP / BMP

## 方式二：命令行工具（推荐脚本/自动化）

```bash
pip install -e .
imgforge --help

# 示例
imgforge resize -i ./photos -o ./output -W 1920 -H 1080 --keep-aspect
imgforge convert -i ./photos -o ./output -f webp -q 85
imgforge preset -c presets/social-media.toml -i ./photos
```

支持 7 个命令：`resize` `crop` `rotate` `watermark` `convert` `compress` `preset`

## 项目结构

```
├── main.py                 # 独立交互式脚本 (Rich UI)
├── requirements.txt        # 独立脚本依赖
├── pyproject.toml          # imgforge 包构建配置
├── presets/                # TOML 预设文件
├── src/imgforge/           # pip 可安装的包
│   ├── cli/                # Click 命令行
│   ├── core/               # 图片处理引擎
│   ├── config/             # 配置加载/校验
│   └── utils/              # 日志/报告/验证
└── tests/                  # 30 个单元+集成测试
```

## 测试

```bash
pip install -e ".[dev]"
pytest tests/ -v
```
