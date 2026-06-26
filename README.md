# VersePC 破解补丁

`keygen.py` 是一个防止豆杰大师圈钱过多而生的激活码生成脚本。  
你也不想圈了一千多假装搞科研，最后被人发现全都在蹬 AI 写了依托答辩出来继续圈钱吧，豆杰老师？  
支持两种输入方式：

1. 手动传入 `machineId`
2. 使用 `--auto` 自动读取当前机器信息并生成

## 运行环境

- Python 3

直接执行：

```bash
python3 keygen.py
```

## `machineId` 是怎么来的

脚本会尽量采集以下信息：

- 主机名
- CPU 架构
- 平台
- CPU 型号
- 总内存
- 网卡 MAC 地址

这些信息拼接后，再经过 SHA-256 计算，取前 16 位大写十六进制字符串作为 `machineId`

## 校验规则

### `permanent`

- 只需要 `machineId`
- 内部消息格式固定为 `machineId|PERM`
- 输出前缀为 `VP`

### `single`

- 需要 `machineId` 和版本号
- 内部消息格式固定为 `machineId|SINGLE|version`
- 输出前缀为 `VS`

## 常见错误

### `machineId and type are required`

说明缺少必填参数，至少需要：

```bash
python3 keygen.py <machineId> permanent
```

### `type must be "permanent" or "single"`

说明第二个参数不是合法类型。

### `Invalid version`

说明 `single` 模式下传入的版本不在允许列表里。

## 备注

- `hashLen` 只是截断长度，不改变底层 HMAC 算法
- 该脚本是确定性的：相同输入会得到相同输出
- `--auto` 依赖当前机器环境，适合内部测试，不适合跨机器复用

