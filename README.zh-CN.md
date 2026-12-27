# 大模型错误分析

[English](README.md) · [离线交互对照表](explore.html)

同一批影评，千问 4 判对了 1,905 条，Astra Max 判对了 1,945 条。**净增的 40 条，来自 59 条改对和 19 条改错。**

这 2,000 条影评里，**1,000 条来自训练集，1,000 条来自测试集**。两个来源各抽取了 500 条正评和 500 条负评。只看测试集，千问 4 判对 953 条，Max 判对 971 条，差距为 18 条。

## 同一条影评，两份预测

我按影评编号把两套预测配在一起。以千问 4 为参照，千问 4 错而 Max 对，记作“改对”。千问 4 对而 Max 错，记作“改错”。调换比较方向，这两列的数字也会对调。

| 数据来源 | 改对 | 改错 | 净变化 |
| --- | ---: | ---: | ---: |
| 训练集 | 32 | 10 | +22 |
| 测试集 | 27 | 9 | +18 |
| 合计 | 59 | 19 | +40 |

换个角度，把同一批数据按情感类别拆开，方向就不一样了。Max 在负评上净多对 55 条，在正评上净少对 15 条。

[逐条预测表](data/reviews.csv)保留了复算所需的标签和预测，未公开影评原文和提示词。仅凭这些数字无法解释某一条为什么会改判。

<details>
<summary>从 reviews.csv 按训练集和测试集分别复算</summary>

在仓库根目录使用 Python 3.11 或更高版本执行。

```sh
python3 -IB - <<'PY'
import csv

with open("data/reviews.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
for split in ("train", "test"):
    pairs = [(r["qwen"] == r["label"], r["max"] == r["label"])
             for r in rows if r["split"] == split]
    fixes = pairs.count((False, True))
    regressions = pairs.count((True, False))
    print(split, len(pairs), fixes, regressions, fixes - regressions)
PY
```

每行依次是来源、影评数、改对数、改错数和净变化。

</details>

下载 [explore.html](explore.html) 后在本地打开，就能在 GPT-OSS 20B、千问 4、Astra Low 和 Astra Max 之间切换比较方向。名称沿用实验记录，未独立核实后端身份。

交互页和 `compare` 命令展示合计结果及正负评拆分。要分开看训练集和测试集，请用上面的复算代码。运行命令需要 Python 3.11 或更高版本。

```sh
python3 -IB cli.py compare qwen max
python3 -IB cli.py compare low max
```

## Low 与 Max 只有 7 条判断不同

Astra Low 判对 1,946 条。以它为参照，Max 改对 3 条、改错 4 条。这批样本上 Low 多对 1 条。换一批影评后，这么小的差距能否保持还有待验证。

| 用量记录 | Low | Max |
| --- | ---: | ---: |
| 已完成请求 / 全部尝试 | 2,000 / 2,000 | 2,000 / 2,004 |
| 单次输出上限 | 512 | 4,096 |
| 已完成请求的输出 token | 10,974 | 115,007 |
| 其中的推理 token | 866 | 101,007 |
| 已完成请求的估算费用 | 5.951786 美元 | 10.113106 美元 |

两组有记录的输入 token 均为 677,259。推理设置与输出上限同时改变，无法单独估计其中一项的影响。费用按当时的价格估算，未经账单核实。Max 有 4 次超时没有用量回执，[用量表](data/usage.csv)为这些请求另列了最多 0.84322 美元的不确定额度。

## 换成你自己的预测

准备 UTF-8 CSV，每行的 `id` 唯一，`label`、`before`、`after` 三列填 0 或 1。先用[四行合成数据](examples/synthetic.csv)试跑，预期改对两条、改错一条。

```sh
python3 -IB cli.py paired examples/synthetic.csv
```

<details>
<summary>其他数据表、各自的分母和开发命令</summary>

- 全量影评有 50,000 条。提示词实验定向抽取了 150 条，千问 4 更换提示词后改对 1 条、改错 6 条。这 150 条中有 6 条也在上面的 2,000 条里。两组不能合并计数。
- 44 个标准 SQL 样例中，GPT-OSS 从 24 对增至 35 对。Astra 两档起初都是 44 对，没有初始错误可用于估计纠错率。12 个边界样例和 6 个预置故障另计。
- 商品实验有 50 件商品，每件两条描述。重试后千问 4 的格式合规数从 89 增至 99。合规输出与候选标签一致，未做人工准确率评定。

```sh
python3 -IB cli.py summary
python3 -IB explore.py > local-view.html
python3 -IB -m unittest discover -s tests -v
```

生成交互页请选一个新文件名。以上命令使用 Python 标准库，在本机执行。另可在虚拟环境中运行 `python3 -m pip install .`，安装后使用 `error-recount`。

</details>

实验与统计分析由 **ALivingFridge** 完成。[方法说明](docs/methods.md)记录了配置名称、抽样方式和分析工具中使用 AI 辅助的部分。

[数据字典](data/README.md) · [完整结果](examples/summary.json) · [隐私](SECURITY.md) · [参与贡献](CONTRIBUTING.md) · [代码许可](LICENSE)
