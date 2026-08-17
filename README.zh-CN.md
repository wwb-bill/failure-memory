# 🧠 failure-memory

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**失败记忆 + 预动作门禁(Memory-as-Governance)。** 2026 转向:仅回答 agent 的记忆(Memory-as-Tool)正走向*动作前*确定性干预的记忆(Memory-as-Governance)。本库记录失败与修复,然后在 agent 重复已知失败模式前**警告——或阻止**。

配套 [decision-memory](https://github.com/wwb-bill/decision-memory)(why-决策)— failure-memory 记住*什么坏了*。零依赖。

```python
from failure_memory import FailureStore, check_action
store = FailureStore("failures.jsonl")
store.record("apply hotfix to prod", "schema mismatch", fix="run migrations first",
             signatures=["hotfix", "prod"], verified=True)
print(check_action(store, "apply hotfix to prod now").should_block)  # True
```

```bash
pip install failure-memory
failure-memory record 'apply hotfix' --failure 'schema mismatch' --fix 'run migrations first' --sig hotfix,prod
failure-memory check 'apply hotfix to prod' --json
failure-memory verify <id>
```

MIT © [wwb-bill](https://github.com/wwb-bill)
