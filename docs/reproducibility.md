# 重新获取和运行项目

公开代码和实验记录可从 GitHub 重新获取，不依赖原来的本地文件夹。原始图片使用 Git LFS 管理，网页上的 Download ZIP 通常不能代替完整的 LFS 拉取。

## 换电脑后开始

先安装 Python 3.11、Git 和 Git LFS，然后执行：

```bash
git clone https://github.com/constantine070711/YOLO.git
cd YOLO
git lfs install
git lfs pull --include="datasets/bike-helmet-detection/images/**" --exclude=""
python -m venv .venv
```

激活虚拟环境：

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

再安装依赖和运行检查：

```bash
python -m pip install -r requirements-experiment.txt
python -m unittest discover -s tests -v
python scripts/prepare_public_subset.py --output runs/public-360
```

首次克隆时 Git LFS 可能自动下载其他已跟踪的图片；上面的 include 规则将额外的显式拉取限制在当前公开骑行数据。只需要检查工具和记录时，可不下载图片，只安装 `PyYAML>=6,<7`，然后运行测试。

## 能重新获取的内容

| 内容 | 获取方式 |
|---|---|
| 360 张公开图片 | 按公开清单匹配仓库中的上游图片，图片文件由 Git LFS 提供 |
| 913 个目标框和 288/36/36 划分 | `experiments/course-400/public_yolo_labels.json` 与对应 CSV |
| 已归档指标、51 轮记录和曲线 | `experiments/course-400/` |
| 数据整理、训练评估与误差统计工具 | `scripts/` |

完整 400 张实验使用的 40 张背景图和已训练的权重没有作为本次成果发布，因此重新训练公开的 360 张子集会形成一项新实验。不要将它的指标直接标记为原 400 张实验的复现结果。

## 环境与数值口径

原始训练日志记录了 Python 3.11.9、Ultralytics 8.4.223、PyTorch 2.14.1 + CUDA 13.0。训练采用 imgsz=640、batch=8、seed=42、epochs=100、patience=20，自动优化器选择 AdamW；最佳权重来自第 31 轮，训练于第 51 轮结束。

发布的工具默认 workers=0，原始记录为 workers=2；`requirements-experiment.txt` 提供兼容范围而非原环境锁定。不同依赖、设备、数据规模和线程配置可能产生数值差异。归档的训练最佳轮指标与单独执行评价的指标也应分别阅读。

## 本次代码验证

- 数据整理脚本已实际导出 360 张图片、360 个标签文件、913 个目标框。
- 预测与评估入口已在 36 张公开验证图片上完成 CPU 检查，阈值统计脚本已读取这批预测结果运行。
- 本次发布没有重新执行完整训练；首页展示的 400 张实验成绩来自归档记录。
- GitHub Actions 在 Windows 与 Linux 上运行工具单元测试和公开记录一致性检查，无需 GPU、模型权重或 LFS 图片下载。

## 常见问题

**图片是很小的文本文件。** 这通常是 Git LFS 指针，执行上面的 `git lfs pull`。数据整理脚本会拒绝把指针当作图片使用。

**提示输出目录已存在。** 整理脚本不会覆盖已有数据，请选择新的 `--output` 目录。Ultralytics 的训练和预测目录可能自动编号，应使用本次实际输出路径。

**某张图片没有预测 TXT。** Ultralytics 对零检测图片可能不保存 TXT。确认整批预测完整运行后，再使用统计工具的 `--missing-predictions empty`。

**没有 GPU。** 数据整理、记录检查和模型推理可在 CPU 上运行。训练默认也支持 CPU，但耗时会更长；有合适的 CUDA 环境时可指定 `--device 0`。
