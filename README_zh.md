# wlua 示例

这些示例使用 Lua 版 wlua CLI，可在 Linux 和原生 Windows 上运行。请在各示例目录内执行命令。PowerShell 中请用 `curl.exe` 执行文档里的 curl 命令。

[English](README.md)

先安装 [wlua](https://github.com/hanxi/wlua)，并确保 `PATH` 中有 `wlua` 命令。每个示例都监听 `127.0.0.1:8081`。

在示例仓库根目录执行以下命令。第一个请求返回 `Hello wlua!`。

```sh
cd hello
wlua start
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:8081/
wlua stop
```

进入下面对应的示例目录，使用同样的 `wlua start` 和 `wlua stop` 命令。启动下一个示例前，请等待当前示例停止。

## HTTP 方法

运行 [methods](methods/app/main.lua)，体验七种 HTTP 方法的路由。`HEAD` 路由只返回响应头。

```sh
curl -fsS http://127.0.0.1:8081/someget
curl -fsS -X POST http://127.0.0.1:8081/somepost
curl -fsS -X PUT http://127.0.0.1:8081/someput
curl -fsS -X PATCH http://127.0.0.1:8081/somepatch
curl -fsS -X DELETE http://127.0.0.1:8081/somedelete
curl -fsSI http://127.0.0.1:8081/somehead
curl -fsS -X OPTIONS http://127.0.0.1:8081/someoptions
```

## 路径参数、查询字符串、表单、JSON 和文件上传

运行 [request](request/app/main.lua)。用 `c.params` 读取路由参数，用 `c.req.query` 读取查询参数。表单和 JSON 请求通过 `c.req.body` 读取。查询参数或表单字段重复时，取最后一个值。回显路由将这些输入组合起来，通过 `c:send_json` 返回 JSON 对象。

用 `--data-binary` 将文件作为请求体发送。上传路由通过 `c.req.body_raw` 统计原始字节数。默认请求体大小上限为 1 MiB。使用 `multipart/form-data` 时，应用需要自行解析原始请求体，提取各个部分。

```sh
curl -fsS 'http://127.0.0.1:8081/users/42?name=Ada'
curl -fsS -d 'value=hello+world' 'http://127.0.0.1:8081/echo/42?name=Ada'
curl -fsS -H 'Content-Type: application/json' \
    -d '{"value":"hello"}' http://127.0.0.1:8081/echo/42
curl -fsS -H 'Content-Type: application/octet-stream' \
    --data-binary @app/main.lua http://127.0.0.1:8081/upload
wc -c < app/main.lua
```

## 路由分组与中间件

运行 [routing](routing/app/main.lua)。`wlua:new()` 创建一个没有默认中间件的应用。分组中间件先于该组的路由处理器执行。最外层处理器调用 `c:next()`，等待后续处理器返回，再记录最后一步。拦截路由通过 `c:abort()` 跳过余下的处理器，最终由外层处理器返回 HTTP 403。

```sh
curl -fsS http://127.0.0.1:8081/api/items/42
curl -sSi http://127.0.0.1:8081/api/blocked
```

## 静态文件与文件响应

运行 [files](files/app/main.lua)。示例通过 `app:static_file` 注册单个文件，通过 `files:static_dir` 挂载资源目录，并在处理器中调用 `c:file()`。这些文件路径相对于配置的静态文件根目录，默认为应用下的 `static/`。

```sh
curl -fsS http://127.0.0.1:8081/readme.txt
curl -fsS http://127.0.0.1:8081/files/hello.txt
curl -fsS http://127.0.0.1:8081/report
```

## Cookie

运行 [cookies](cookies/app/main.lua)。第一个请求通过 `Set-Cookie` 响应头设置 `theme=dark`。第二个请求带上这个 Cookie，服务返回 `dark`。

```sh
curl -fsSi http://127.0.0.1:8081/set
curl -fsS -b 'theme=dark' http://127.0.0.1:8081/get
```

## 重载与停止

再次启动 [hello](hello/app/main.lua)。将 `app/main.lua` 中的响应内容改为 `Hello after reload!`，然后重载 HTTP agent 并等待新响应。

```sh
wlua reload
for attempt in $(seq 1 20); do
    if [ "$(curl -fsS http://127.0.0.1:8081/ 2>/dev/null)" = 'Hello after reload!' ]; then
        break
    fi
    sleep 0.2
done
curl -fsS http://127.0.0.1:8081/
wlua stop
```

替换 agent 时，在途请求可能中断。修改应用配置后需要重启应用。`wlua stop` 会终止 Skynet 进程。

## 原生 Skynet 服务与定时任务

运行 [skynet](skynet/app/main.lua)。第一个请求通过 `skynet.uniqueservice` 启动[定时服务](skynet/service/example_timer.lua)。服务通过 `skynet.timeout(100, tick)` 每秒增加一次计数。HTTP 请求通过 `skynet.call` 读取共享计数。

```sh
curl -fsS http://127.0.0.1:8081/ticks
sleep 1
curl -fsS http://127.0.0.1:8081/ticks
```

## 自动测试

向 `main` 推送或创建 PR 时，GitHub Actions 会在 Linux 上测试全部七个示例。将 `wlua` 加入 `PATH` 后，也可以在本地运行 `python3 tests/smoke.py` 执行相同的 HTTP 检查。
