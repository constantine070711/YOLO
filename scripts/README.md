# 实验工具

环境安装、完整使用示例见[项目首页](../README.md#快速开始)。新工具是对已有实验流程的可移植整理，本次发布未重新进行完整模型训练。

| 工具 | 输入 | 输出 |
|---|---|---|
| `prepare_public_subset.py` | 公开图片目录、已发布的标注 JSON | 独立的 YOLO 数据目录与 data.yaml |
| `run_helmet_experiment.py` | data.yaml、模型权重、运行参数 | 训练、验证测试或带置信度的预测记录 |
| `count_detections.py` | YOLO 真值 TXT、六列预测 TXT | 各置信度下的分类别与整体 TP / FP / FN、Precision、Recall、F1 |

## 数据整理

数据整理脚本按图片名遍历上游 train、val、test，随后按发布清单重新组织为 288/36/36。它拒绝覆盖已有输出目录，检查缺失图片、LFS 指针、重名主干、类别和坐标。脚本不读取私人照片目录，不会自动添加背景样本。

## 训练和评价

默认配置为 YOLOv8n、imgsz=640、batch=8、seed=42、epochs=100、patience=20、optimizer=auto。`--workers` 默认 0，便于不同操作系统运行。GPU 用户可指定 `--device 0`，具体速度和指标随环境与数据变化。

`evaluate` 保留 Ultralytics 的完整评价口径；`--conf` 仅控制 `predict` 导出。模型文件与生成结果存放在忽略的 `runs/` 中。Ultralytics 默认对重复运行的输出目录自动递增编号，应以本次实际输出路径为准。

## 匹配口径

真值每行为 `class x y w h`，预测每行为 `class x y w h confidence`，坐标均已归一化。每张图片先过滤置信度，再按预测置信度降序，匹配相同类别中 IoU 最大且尚未使用的真值；IoU 默认至少为 0.5。每个真值和预测最多匹配一次，类别混淆分别计为一个 FP 和一个 FN。

这是一种明确的贪心匹配统计，不是 COCO mAP 计算的替代品，也不保证与 Ultralytics 所有内部统计的匹配顺序一致。对已保存的同一次 NMS 输出做置信度筛选，不会重新执行 NMS。导出的预测置信度应不高于待比较的最小置信度。

默认情况下，缺少预测 TXT 会报错。Ultralytics 的零检测图片可能不生成 TXT，完成整批预测后才可指定 `--missing-predictions empty`；该选项无法区分零检测与遗漏导出。多出的预测文件会报错，以免混用不同实验的数据。

## 验证

```bash
python -m unittest discover -s tests -v
```

检查覆盖类别混淆、重复预测、空标签、无效标签、源文件缺失和输出目录保护，并验证公开子集的导出计数。

此外，测试会核对公开图片的上游索引、场景划分与标注数量、训练轮次与摘要、CSV 与 JSON 评价指标的一致性。这些检查不需要 GPU 或 Git LFS 图片；GitHub Actions 自动在 Windows 和 Linux 上执行。环境和运行范围说明见[复现文档](../docs/reproducibility.md)。
