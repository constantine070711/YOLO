# 400 张头盔检测实验数据记录

本目录归档已有 YOLOv8n 实验中的公开图片划分、YOLO 标注、训练曲线和评价指标。结果来自已保存的实验文件，本次上传没有重新训练模型。

## 数据组成

实验记录包含 360 张公开骑行图片和 40 张背景图片，按 320/40/40 划分为训练、验证、测试集。共有 913 个目标框，其中 `helmet_head` 597 个、`head` 316 个。

本目录仅发布 360 张公开图片的文件名、场景组、划分和标注。公开图片已在仓库的 `datasets/bike-helmet-detection/images/` 中，可按文件名查找；这里的实验划分与上游原始划分不同。40 张背景图及其文件名、来源清单不在本次发布范围内，因此本目录并不是可独立还原全部 400 张图片的完整训练集。

仓库 `photo/` 的原有废片归档和使用约定保持有效。本目录记录历史实验结果，不授权自动将归档照片用于后续训练。

## 文件说明

| 文件 | 内容 |
|---|---|
| `public_image_split.csv` | 360 张公开图片的场景组、实验划分与类别框数 |
| `public_yolo_labels.json` | 对应公开图片的 YOLO 归一化标注，类别 0 为 helmet_head，1 为 head |
| `dataset_statistics.csv` | 上游数据、360 张子集、加入背景图后 400 张实验的汇总统计 |
| `training_results.csv` | 51 轮已保存的训练记录 |
| `training_summary.json` | 训练配置摘要、最佳轮次与权重校验值 |
| `metrics.csv` | 验证和测试集的整体与分类指标 |
| `val_metrics.json`、`test_metrics.json` | 指标与推理耗时，已去除机器上的绝对路径 |
| `threshold_summary.json` | 30 张验证样本的置信度阈值对照汇总 |
| `figures/` | 训练曲线、测试集混淆矩阵、PR 曲线，已清除图片元数据 |

JSON 标注中的每行依次为 `[class_id, x_center, y_center, width, height]`。坐标相对图片尺寸归一化。图片和标签文件按同一文件名主干对应；空标签表示背景图片，但本次发布的 360 张公开图片均包含目标。

## 结果

| 划分 | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|
| 验证集 | 0.7355 | 0.7044 | 0.7339 | 0.4120 |
| 测试集 | 0.7548 | 0.6651 | 0.7238 | 0.3836 |

训练计划为 100 轮、patience=20，实际完成 51 轮，最佳权重来自第 31 轮。图表与指标对应包含背景图片的 400 张实验，而不是仅使用本目录发布的 360 张公开图片。自动检查和指标计算不能替代人工标注审核。

![训练曲线](figures/training.png)

![测试集 PR 曲线](figures/test_pr_curve.png)

## 来源与许可

公开骑行图片与原始标注来自 [Hugging Face Bike Helmet Dataset](https://huggingface.co/datasets/shravya11/bike-helmet-dataset)，上游项目为 [Roboflow Bike Helmet Detection](https://universe.roboflow.com/vehicle-tracking-wxxxy/bike-helmet-detection-2vdjo-dki1r)，原始整理者为 Syed Salman Reza。此处对所选标注进行了 YOLO 格式转换与实验划分整理。

Hugging Face 元数据标记为 CC BY 4.0，Roboflow 页面标记为 Public Domain / Public License；保留两处来源信息。仓库已有的[数据来源说明](../../datasets/bike-helmet-detection/README.md)提供更多背景。
