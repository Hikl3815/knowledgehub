# KnowledgeHub · 本地文档检索实验

[English](README.md) / 简体中文

当一个问答工具给出引用时，能否回到原文，核实它究竟引用了哪一句？这个项目把检索、提示词准备和引文核对拆开，方便分别测试。初版由 AI 生成并测试，供后续学习和独立改进。

## 先跑通一次

在仓库根目录使用 Python 3.10 以上版本，无须安装依赖。

```sh
python search_api.py --query "引用核对"
python evidence.py p95
python evidence.py p95 --check example.json
python evaluate.py
python -m unittest -v
```

第一条命令返回 retrieval.md 的第 2 段。第二条生成带证据的提示词，第三条核对手写示例中的引文。修改 example.json 里的 quote 再运行，观察为什么会失败。程序只检查原句是否存在，无法判断结论是否正确。上述命令不需要模型。

## 可选的本地问答

已有 Ollama 本地服务和本地模型时，把 MODEL_NAME 换成已安装的模型名，运行 `python ask.py "What does p95 mean?" --model MODEL_NAME`。程序将问题和检索结果发到本机 11434 端口。仅使用可信的本地模型和非敏感资料。未检索到段落时跳过推理，引文校验失败时隐藏回答。Ollama 接口测试使用模拟响应。下方的独立网关路径已完成真实推理。

启动本地接口后，另开终端用 JDK 17 或更新版本运行客户端。

```sh
python search_api.py
```

```sh
java SearchClient.java p95
```

## 四周接手计划

| 周次 | 独立练习 | 验收 |
| --- | --- | --- |
| 1 | 跟踪 terms、Index 和 search，手算一次候选段落排序 | 添加两篇笔记和三条断言，解释中文双字切分的局限 |
| 2 | 阅读 Java 请求和 Python 响应，增加可配置的 k | 展示正常请求、参数越界和服务离线三种结果 |
| 3 | 给检索器增加可选同义词扩展 | 先准备独立测试问题，再对比原版和新版，记录至少一个误匹配 |
| 4 | 实测本地模型并对比无模型模式 | 对比无证据、引用错位、引文正确但结论错误三类情况 |

## 如何理解结果

示例共 5 段、8 个问题，每个问题指定一个正确段落。首位命中 7 次。speed 与原文 latency 没有公共词，扩大返回数量也找不回来。这个例子只用于回归测试。实际评估应固定语料和问题，分开开发集与测试集，另测无答案问题。

只对本机开放服务。使用自己的文档时，运行 python search_api.py --docs 路径，避免将私人资料提交到公开仓库。段落编号会随编辑变化，核对引用应使用同一版本的文档。

## 真实推理

按[复现步骤](https://github.com/Hikl3815/llm-eval#reproduce)启动 Java 网关和 llama.cpp，在本仓库运行 `python gateway_client.py "What is reciprocal rank?"`。另可用评测脚本对比生成和原句选择。上文的 8 条检索测试与[10 条推理测试](https://github.com/Hikl3815/llm-eval)分开统计。
