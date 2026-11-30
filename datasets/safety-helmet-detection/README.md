# Safety Helmet Detection

用于识别工地与户外作业场景中头部、安全帽和人员的安全帽检测数据集。

## 数据概览

| 项目 | 内容 |
| --- | --- |
| 任务 | 目标检测 |
| 图片总数 | 5,000 |
| 标注框总数 | 25,502 |
| 训练集 | 4,000 张，20,336 个标注框 |
| 验证集 | 1,000 张，5,166 个标注框 |
| 图片格式 | JPG |
| 标注格式 | YOLO detection |
| 本地大小 | 240.36 MB |

## 类别

| ID | 名称 | 说明 | 训练集框数 | 验证集框数 |
| ---: | --- | --- | ---: | ---: |
| 0 | `head` | 头部区域，用于区分未佩戴安全帽的头部 | 4,585 | 1,200 |
| 1 | `helmet` | 安全帽 | 15,133 | 3,833 |
| 2 | `person` | 人体 | 618 | 133 |

`helmet` 标注数量明显多于 `person`，训练和评估时应分别查看各类别指标，不能只依赖总体 mAP。

## 数据来源

- 原始数据集：Andrew Maranhão, *Hard Hat Detection*, Kaggle, 2020
- Kaggle 地址：<https://www.kaggle.com/datasets/andrewmvd/hard-hat-detection>
- 当前导出：Ultralytics Safety Helmet Detection
- 导出地址：<https://platform.ultralytics.com/ultralytics/datasets/safety-helmet-detection>
- 导出版本：`latest`

当前 NDJSON 元数据未包含明确的许可证字段。公开或商用前请核对原始 Kaggle 数据集页面中的许可证和署名要求，并保留上述来源信息。

## 目录结构

```text
safety-helmet-detection/
├── README.md
├── data.yaml
├── dataset_info.json
├── images/
│   ├── train/   # 4,000 张图片
│   └── val/     # 1,000 张图片
└── labels/
    ├── train/   # 4,000 个标签文件
    └── val/     # 1,000 个标签文件
```

## 标注格式

每张图片对应一个同名 `.txt` 标签文件：

```text
<class_id> <x_center> <y_center> <width> <height>
```

示例：

```text
1 0.29805000 0.34937000 0.08171000 0.11083000
2 0.59854000 0.52401000 0.07448000 0.09371000
```

示例第一列 `1` 表示 `helmet`。所有坐标相对于图片宽高归一化到 `[0, 1]`，其中 `(x_center, y_center)` 是目标框中心点，`(width, height)` 是目标框宽高。

## 训练

安装依赖：

```bash
pip install ultralytics
```

从仓库根目录运行：

```bash
yolo detect train \
  data=datasets/safety-helmet-detection/data.yaml \
  model=yolo11n.pt \
  imgsz=640 \
  epochs=100 \
  batch=16
```

验证模型：

```bash
yolo detect val \
  model=runs/detect/train/weights/best.pt \
  data=datasets/safety-helmet-detection/data.yaml
```

## 重建数据

图片和标签已经保存在仓库中。若需要从 NDJSON 导出重新构建，请把原始 `safety-helmet-detection.ndjson` 放到仓库根目录，然后运行：

```bash
python scripts/download_safety_helmet_dataset.py
```

脚本支持断点续传，重复运行时会跳过已存在的非空图片。可用 `--workers` 调整并行下载数，用 `--output` 指定输出目录。

## 质量检查

- 图片数与标签数：5,000 / 5,000
- 缺失标签：0
- 孤立标签：0
- 非法类别或越界坐标：0
- Pillow 图片解码失败：0
- 下载失败：0

## 已知限制

- 图片来源以新闻和现场照片为主，包含拥挤场景、小目标、远距离头部和夜间照片。
- `person` 类别数量较少，类别分布不均衡。
- 数据集只适用于目标检测训练和课程实验，不能单独作为真实工地的安全合规判定依据。
- 模型效果可能受光照、遮挡、拍摄角度和场景差异影响，部署前应使用目标场景数据重新评估。
