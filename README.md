# wx_bridge 企业微信 Webhook 桥接器

接收标准企业微信机器人格式的 Webhook 请求（`/cgi-bin/webhook/send?key=<BRIDGE_KEY>`），转换为 `qywx_api` 所需的 JSON 格式并转发到 `QYWX_API_URL`。容器使用 `host` 网络，监听 `0.0.0.0:5006`。

## 三步部署（飞牛 fnOS / 群晖 DSM 图形界面）

不需要克隆仓库，不需要 SSH，不需要单独放脚本文件，也不需要发布镜像。

1. 在 NAS 的 Docker 管理中新建 **Compose 项目**，项目目录任选一个空文件夹，项目名称填 `wx-bridge`。
2. 把下面这段内容粘贴到 compose 编辑器，替换四处参数：

```yaml
services:
  wx-bridge:
    build: https://github.com/caodapengrom/wx-bridge.git#main
    image: wx-bridge:local
    container_name: wx_bridge
    restart: always
    network_mode: host
    environment:
      QYWX_API_URL: "改成qywx_api地址，例如 http://127.0.0.1:5005/wechat"
      QYWX_SECRET_KEY: "改成qywx_api的QYWX_SECRET_KEY"
      QYWX_TOUSER: "@all"
      BRIDGE_KEY: "改成自定义的桥接密钥"
    logging:
      driver: json-file
      options:
        max-size: "100m"
        max-file: "5"
```

3. 点击「构建并启动」。NAS 会自动从本仓库拉取源码并在本地构建镜像。

## 参数说明

| 变量 | 默认值 | 含义 |
| --- | --- | --- |
| `QYWX_API_URL` | `http://127.0.0.1:5005/wechat` | 下游 `qywx_api` 接口地址；host 网络下可用 `127.0.0.1` |
| `QYWX_SECRET_KEY` | 空（必填） | 下游 `qywx_api` 的密钥 |
| `QYWX_TOUSER` | `@all` | 企业微信接收人 |
| `BRIDGE_KEY` | 空（必填） | 本服务的 Webhook 访问密钥，对应 `?key=` 参数 |

## 验证

```bash
curl -X POST 'http://<NAS_IP>:5006/cgi-bin/webhook/send?key=<BRIDGE_KEY>' \
  -H 'Content-Type: application/json' \
  -d '{"msgtype":"text","text":{"content":"测试消息"}}'
```

返回 `{"errcode":0,"errmsg":"ok"}` 表示转发成功。

## 安全提示

1. `BRIDGE_KEY` 与 `QYWX_SECRET_KEY` 在本仓库中均为空占位符，实际值必须在部署时填写。源码相比原运行版本增加了一条保护：当 `BRIDGE_KEY` 为空时，所有 POST 请求一律返回 403，避免空密钥放行。
2. 根路径 `GET /` 会返回 `key` 字段（即 `BRIDGE_KEY`），这是原服务保留的兼容行为。请不要把 `5006` 端口暴露到公网，或自行删除 `root()` 中的 `"key"` 字段。

## 脚本升级

本仓库脚本更新后，在 NAS 上重新构建或重建该项目即可，compose 文本不用改。
