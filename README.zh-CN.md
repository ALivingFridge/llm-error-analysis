# LLM Error Analysis · 大模型错误与推理用量

**作者与维护者 · ALivingFridge**

我独立完成了数据整理、实验运行、逐题错误分析和推理用量核算。

[English](README.md) · [下载后打开交互对照](explore.html) · [完整结果](examples/summary.json) · [字段说明](data/README.md)

整体多判对了 40 条影评，原先答对的题里有多少被改错？这个项目用同题记录复算四组配置的得失，也保留了 SQL 纠错、提示增强和商品图文格式检查。

## 2,000 条同题影评

| 记录的模型配置 | 正确率 | 负评误判 | 正评误判 |
| --- | ---: | ---: | ---: |
| GPT-OSS 20B | 91.90% | 22 | 140 |
| 千问4 | 95.25% | 82 | 13 |
| Astra Low | 97.30% | 28 | 26 |
| Astra Max | 97.25% | 27 | 28 |

千问4 到 Max，59 条改对、19 条改错，净多答对 40 条。负评少错 55 条，正评反而多错 15 条。Low 到 Max 只有 7 条改变，3 条改对、4 条改错。这个差距不足以推出哪一档普遍更好。

```sh
python3 -IB cli.py compare qwen max
python3 -IB cli.py compare low max
python3 -IB cli.py summary
```

使用 Python 3.11 及以上版本。下载后打开 [explore.html](explore.html)，可切换四个模型的对照方向。全部计算在本地完成。

## 推理用量与费用

| 指标 | Low | Max |
| --- | ---: | ---: |
| 请求次数 / 有效判断 | 2,000 / 2,000 | 2,004 / 2,000 |
| 有回执的输入 Token | 677,259 | 677,259 |
| 总输出 Token | 10,974 | 115,007 |
| 其中推理 Token | 866 | 101,007 |
| 按当时回执估价 | 5.951786 美元 | 10.113106 美元 |

推理 Token 总量约为原来的 116.64 倍，估价约为 1.70 倍。输出上限也从 512 改为 4,096，不能把所有差异归因于推理量。Max 有 4 次超时没有用量回执，原记录另留最多 0.84322 美元的不确定额度，实际账单未核实。

## 其他实验

- 5 万条全量影评中，千问4 相比历史系统在正评上净多对 3,007 条，负评上净少对 1,472 条。
- 定向筛选的 150 条与随机组重合 6 条。增强提示使千问4 改对 1 条、改错 6 条。
- 标准 SQL 的 44 个题目与规模组合中，GPT-OSS 从 24 对增到 35 对。另有 12 个边界样例、6 个预置故障，分开计算。
- 50 件商品各有两条描述。千问4 严格格式可用数从 89 增至 99。这里比较的是候选标签，不能写成人工确认准确率。

## 自己试用

```sh
python3 -IB cli.py paired examples/synthetic.csv
python3 -IB explore.py > local-view.html
python3 -IB -m unittest discover -s tests -v
```

将示例替换成自己的 UTF-8 CSV，包含 id、label、before、after 四列，后三列为 0 或 1。程序拒绝重复编号与无效标签。可用 `python3 -m pip install .` 安装命令行工具 `error-recount`。

[实验来源与限制](docs/methods.md) · [贡献](CONTRIBUTING.md) · [隐私](SECURITY.md) · [代码许可](LICENSE)
