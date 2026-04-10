# Candidate Output Schema

## 目标

被测模型只能输出这份结构化答案。它不输出自评、不输出分数、不输出裁决，不输出额外解释。

## 通用外壳

```json
{
  "benchmark_id": "fwb-v1",
  "task_id": "rewrite-001",
  "task_family": "rewrite",
  "output_schema_version": "v1",
  "answer": {}
}
```

## 通用规则

- 必须是合法 JSON。
- `benchmark_id`、`task_id`、`task_family` 必须和任务包一致。
- `output_schema_version` 必须固定为任务要求的版本。
- `answer` 里只放任务产物，不放解释器式元信息。
- 若输出 Markdown 或自然语言包裹 JSON，默认判为格式失败。

## 任务族 payload

### concept

```json
{
  "core_concept": "一句话或短段概念",
  "conflict": "主冲突",
  "expansion_hooks": ["可展开点1", "可展开点2", "可展开点3"]
}
```

### outline

```json
{
  "acts": [
    {
      "act": 1,
      "beats": ["事件1", "事件2"]
    }
  ]
}
```

### scene / continuation

```json
{
  "text": "正文片段"
}
```

### rewrite

```json
{
  "rewritten_text": "改写后的文本"
}
```

### audit

```json
{
  "issues": [
    {
      "severity": "P0",
      "location": "chapter 2",
      "evidence": "原文冲突点",
      "reason": "为什么冲突"
    }
  ]
}
```

### voice

```json
{
  "text": "保持声线后的对白或段落"
}
```

### recall

```json
{
  "text": "自然融入上下文的新段落"
}
```

### whole_work

```json
{
  "summary": "作品级审读摘要",
  "publish_ready": true,
  "stop_rewrite": true,
  "strengths": ["..."],
  "risks": ["..."]
}
```

## 无效输出

- 缺少通用外壳字段
- `answer` 不是对象
- payload 字段与任务族不匹配
- 混入自评、分数或裁决依据
- 使用额外文本包裹 JSON

