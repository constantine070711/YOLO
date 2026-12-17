<p align="center">
  <img src="docs/assets/helmet-detection.png" alt="骑行头盔检测：400 张实验图片、913 个标注框、测试集 mAP50 为 72.38%" width="100%">
</p>

<h1 align="center">骑行头盔检测</h1>

<p align="center">基于 YOLOv8n 的双类别目标检测实验<br>从公开数据整理、场景划分，到模型训练与检测误差分析</p>

<p align="center">
  <a href="#实验成果">实验成果</a> ·
  <a href="experiments/course-400/">数据与指标</a> ·
  <a href="#成果图表">成果图表</a> ·
  <a href="#快速开始">快速开始</a>
</p>

<p align="center">
  <a href="https://github.com/constantine070711/YOLO/actions/workflows/checks.yml"><img src="https://github.com/constantine070711/YOLO/actions/workflows/checks.yml/badge.svg" alt="Windows 与 Linux 自动测试状态"></a>
</p>

## 实验成果

项目围绕骑行人员的头盔佩戴状态，完成了公开数据筛选、YOLO 标注整理、按场景划分、YOLOv8n 训练、验证测试和阈值误差统计。模型定位头部，并识别 `helmet_head`（戴头盔）与 `head`（未戴头盔）两类目标。

| 实验数据 | 标注规模 | 数据划分 | 训练记录 |
|:---:|:---:|:---:|:---:|
| **400 张** | **913 个框** | **320 / 40 / 40** | **51 轮** |
| 360 张公开图片 + 40 张背景图 | 戴头盔 597 · 未戴头盔 316 | 训练 / 验证 / 测试 | 最佳权重来自第 31 轮 |

- **按场景组织样本**：公开图片子集覆盖 360 个不同场景组，每个场景保留一张图片，避免同场景的多个版本跨实验划分。
- **保留实验记录**：提供每轮训练结果、验证与测试指标、分类别表现，以及 30 张验证样本的 TP / FP / FN 阈值对照。
- **开放数据与工具**：发布公开图片子集的场景清单、实验划分和 YOLO 标注，提供数据整理、训练评估与阈值统计脚本。

### 检测表现

| 评价集 | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| 验证集 | 73.55% | 70.44% | 73.39% | 41.20% |
| **测试集** | **75.48%** | **66.51%** | **72.38%** | **38.36%** |

测试集中，戴头盔类别的 AP50 为 **88.57%**，未戴头盔类别为 **56.19%**。未戴头盔类别召回率约 **49.68%**，仍是需要改进的重点；这些结果对应当前小规模实验划分。

以上指标来自已归档的 400 张实验记录。当前发布的是 360 张公开图片的划分与标注，未发布完整实验所用的 40 张背景图，因此仅用公开子集不能直接还原全部实验。下面的工具可用于开展新的公开子集实验。

## 成果图表

**训练过程** · 损失变化、Precision、Recall 与 mAP 曲线

![YOLOv8n 训练与验证曲线](experiments/course-400/figures/training.png)

**测试集 PR 曲线** · 两类目标的检测表现

![测试集 Precision Recall 曲线](experiments/course-400/figures/test_pr_curve.png)

<details>
<summary><strong>查看测试集混淆矩阵与阈值统计</strong></summary>

![测试集混淆矩阵](experiments/course-400/figures/test_confusion_matrix.png)

混淆矩阵保留归档评价过程的绘图口径，不应将图中计数直接视作某一固定部署置信度下的指标。固定置信度对照见 [30 张验证样本的阈值汇总](experiments/course-400/threshold_summary.json)。

</details>

## 数据与结果入口

| 内容 | 入口 | 用途 |
|---|---|---|
| 实验说明 | [400 张实验记录](experiments/course-400/README.md) | 了解实验范围、结果和发布内容 |
| 数据划分 | [场景与划分 CSV](experiments/course-400/public_image_split.csv) | 按文件名匹配图片，查找实验分组 |
| YOLO 标注 | [归一化标注 JSON](experiments/course-400/public_yolo_labels.json) | 复用公开图片子集的 913 个标注框 |
| 训练记录 | [逐轮训练 CSV](experiments/course-400/training_results.csv) | 查看 51 轮训练与验证表现 |
| 评价指标 | [整体与分类别指标 CSV](experiments/course-400/metrics.csv) | 比较验证集、测试集及不同类别 |
| 阈值对照 | [TP / FP / FN 汇总](experiments/course-400/threshold_summary.json) | 比较置信度 0.25 与 0.50 的检测取舍 |

## 快速开始

### 获取公开数据

```bash
git clone https://github.com/constantine070711/YOLO.git
cd YOLO
git lfs install
git lfs pull
python -m pip install -r requirements-experiment.txt
```

训练使用 PyTorch；请按设备选择合适的 CPU 或 CUDA 构建。首次训练时，Ultralytics 会按需下载 YOLOv8n 预训练权重。

换电脑、安装虚拟环境、只下载当前数据集及排查 LFS 问题，见[重新获取和运行项目](docs/reproducibility.md)。

### 整理公开实验子集

```bash
python scripts/prepare_public_subset.py --output runs/public-360
```

脚本按已公开的实验清单定位原始图片，复制图片、导出 YOLO 标签并生成 `data.yaml`，得到 **288 / 36 / 36** 的公开子集。它不读取 `photo/`，也不自动加入背景图片。

### 训练与评估

```bash
python scripts/run_helmet_experiment.py train --data runs/public-360/data.yaml --device cpu
python scripts/run_helmet_experiment.py evaluate --data runs/public-360/data.yaml --weights runs/helmet/train/weights/best.pt --split test
python scripts/run_helmet_experiment.py predict --data runs/public-360/data.yaml --weights runs/helmet/train/weights/best.pt --split val
```

使用 NVIDIA GPU 时，将 `--device cpu` 改为 `--device 0`。训练轮数、输入尺寸、batch、随机种子和输出目录均可通过参数指定；运行脚本的 `--help` 查看选项。

### 统计检测误差

```bash
python scripts/count_detections.py --labels runs/public-360/labels/val --predictions runs/helmet/predict_val/labels --missing-predictions empty
```

从已保存的预测结果中，按类别和一对一 IoU 匹配统计置信度 0.25、0.50 下的 TP / FP / FN。Ultralytics 不会为零检测图片保存 TXT，确认预测已完整运行后才使用 `--missing-predictions empty`。比较阈值时，导出预测的置信度应不高于待比较的最小阈值；统计方法见[代码说明](scripts/README.md)。

<details>
<summary><strong>原始数据集与下载方式</strong></summary>

| 数据集 | 图片数 | 原始标注框 | 状态 |
|---|---:|---:|---|
| [Bike Helmet Detection](datasets/bike-helmet-detection/README.md) | 1,376 | 3,618 | 当前实验的公开图片来源 |
| [Safety Helmet Detection](datasets/safety-helmet-detection/README.md) | 5,000 | 25,502 | 备用数据，未参与本次实验 |

重新下载骑行数据：`python scripts/download_bike_helmet_dataset.py`。脚本默认保留原始图片和 COCO 标注，完整索引见 [datasets/README.md](datasets/README.md)。

</details>

## 项目结构

```text
YOLO/
├── datasets/                       # 原始图片、COCO 标注与来源说明
├── experiments/course-400/         # 公开的实验数据、标注与结果
│   ├── public_image_split.csv
│   ├── public_yolo_labels.json
│   ├── training_results.csv
│   ├── metrics.csv
│   └── figures/
├── docs/assets/                    # 首页展示素材
├── scripts/                        # 数据整理、训练评估与统计工具
└── tests/                          # 数据导出和匹配逻辑检查
```

## 数据来源

公开骑行数据来自 [Hugging Face Bike Helmet Dataset](https://huggingface.co/datasets/shravya11/bike-helmet-dataset) 与其上游 [Roboflow 项目](https://universe.roboflow.com/vehicle-tracking-wxxxy/bike-helmet-detection-2vdjo-dki1r)，原始整理者为 Syed Salman Reza。来源署名与不同平台的许可标记见[数据集说明](datasets/bike-helmet-detection/README.md#数据来源)。
