# wlua examples

These applications require the Lua-based wlua CLI and work on Linux and native Windows. Run the commands from each example directory. In PowerShell, use `curl.exe` for the curl examples.

[简体中文](README_zh.md)

Install [wlua](https://github.com/hanxi/wlua) and put the `wlua` command on your `PATH`. Each sample listens on `127.0.0.1:8081`.

Run the following commands from the examples repository. The first request returns `Hello wlua!`.

```sh
cd hello
wlua start
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:8081/
wlua stop
```

Use the same `wlua start` and `wlua stop` commands in the directory for each example below. Wait for the active example to stop before starting another.

## HTTP methods

Run [methods](methods/app/main.lua) to try the seven method-specific routes. The `HEAD` route returns headers only.

```sh
curl -fsS http://127.0.0.1:8081/someget
curl -fsS -X POST http://127.0.0.1:8081/somepost
curl -fsS -X PUT http://127.0.0.1:8081/someput
curl -fsS -X PATCH http://127.0.0.1:8081/somepatch
curl -fsS -X DELETE http://127.0.0.1:8081/somedelete
curl -fsSI http://127.0.0.1:8081/somehead
curl -fsS -X OPTIONS http://127.0.0.1:8081/someoptions
```

## Path parameters, query strings, forms, JSON, and uploads

Run [request](request/app/main.lua). Use `c.params` for route captures and `c.req.query` for query strings. Form and JSON requests use `c.req.body`. When a query parameter or form field repeats, the last value wins. The echo route combines these inputs and uses `c:send_json` to return a JSON object.

Send a file as the request body with `--data-binary`. The upload route counts the bytes in `c.req.body_raw`. The default request body limit is 1 MiB. For `multipart/form-data`, the application needs to parse the raw body to extract individual parts.

```sh
curl -fsS 'http://127.0.0.1:8081/users/42?name=Ada'
curl -fsS -d 'value=hello+world' 'http://127.0.0.1:8081/echo/42?name=Ada'
curl -fsS -H 'Content-Type: application/json' \
    -d '{"value":"hello"}' http://127.0.0.1:8081/echo/42
curl -fsS -H 'Content-Type: application/octet-stream' \
    --data-binary @app/main.lua http://127.0.0.1:8081/upload
wc -c < app/main.lua
```

## Route groups and middleware

Run [routing](routing/app/main.lua). `wlua:new()` creates an app without default middleware. Group middleware runs before the registered route handlers. The outer handler calls `c:next()` and adds a final step after downstream handlers return. The blocked route uses `c:abort()` to skip the remaining handlers, then the outer handler returns HTTP 403.

```sh
curl -fsS http://127.0.0.1:8081/api/items/42
curl -sSi http://127.0.0.1:8081/api/blocked
```

## Static files and file responses

Run [files](files/app/main.lua). The example uses `app:static_file` for one asset, `files:static_dir` to mount the assets directory, and `c:file()` inside a handler. The file paths are relative to the configured static root, which defaults to the app's `static/` directory.

```sh
curl -fsS http://127.0.0.1:8081/readme.txt
curl -fsS http://127.0.0.1:8081/files/hello.txt
curl -fsS http://127.0.0.1:8081/report
```

## Cookies

Run [cookies](cookies/app/main.lua). The first request sets `theme=dark` with a `Set-Cookie` header. The second sends that cookie back and returns `dark`.

```sh
curl -fsSi http://127.0.0.1:8081/set
curl -fsS -b 'theme=dark' http://127.0.0.1:8081/get
```

## Reloading and stopping

Start [hello](hello/app/main.lua) again. Change the response in `app/main.lua` to `Hello after reload!`, then reload the HTTP agents and wait for the new response.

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

In-flight requests can be interrupted when the agents are replaced. Restart the app after changing its configuration. `wlua stop` terminates the Skynet process.

## Native Skynet service and timer

Run [skynet](skynet/app/main.lua). The first request starts the [timer service](skynet/service/example_timer.lua) via `skynet.uniqueservice`. The service increments a counter every second with `skynet.timeout(100, tick)`. Each HTTP request reads the shared counter via `skynet.call`.

```sh
curl -fsS http://127.0.0.1:8081/ticks
sleep 1
curl -fsS http://127.0.0.1:8081/ticks
```

## Automated tests

GitHub Actions runs all seven examples on Linux for pushes to `main` and pull requests. With `wlua` on your `PATH`, run `python3 tests/smoke.py` to run the same HTTP checks locally.
