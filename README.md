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

如果参数不够，脚本会输出帮助信息。

## 基本用法

### 1. 手动生成

```bash
python3 keygen.py <machineId> permanent|single [version] [hashLen]
```

参数说明：

- `machineId`：机器 ID，字符串必填
- `permanent`：永久码
- `single`：单版本码
- `version`：仅 `single` 模式可选
- `hashLen`：截断哈希长度，默认 `12`

### 2. 自动生成

```bash
python3 keygen.py --auto [permanent|single] [version] [hashLen]
```

`--auto` 会从本机收集信息生成 `machineId`，然后直接输出结果。

## 支持的版本

`single` 模式目前只接受以下版本：

```text
1.3.0
1.3.1
1.3.2
1.3.3
1.0.0
1.0.1
```

如果不传 `version`，默认使用最后一个版本：`1.0.1`

## 输出格式

脚本会输出一个 JSON 对象，字段如下：

- `code`：生成的激活码
- `machineId`：传入或自动计算得到的机器 ID
- `type`：`permanent` 或 `single`
- `version`：仅 `single` 模式返回
- `hashLength`：哈希截断长度

示例：

```json
{
  "code": "VP-ABCDEF123456-0123456789ABCDEF",
  "machineId": "0123456789ABCDEF",
  "type": "permanent",
  "hashLength": 12
}
```

## 示例

### 生成永久码

```bash
python3 keygen.py 0123456789ABCDEF permanent
```

### 生成单版本码

```bash
python3 keygen.py 0123456789ABCDEF single 1.3.3
```

### 自动生成永久码

```bash
python3 keygen.py --auto permanent
```

### 自动生成单版本码并指定哈希长度

```bash
python3 keygen.py --auto single 1.3.1 16
```

## `machineId` 是怎么来的

在 `--auto` 模式下，脚本会尽量采集以下信息：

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

