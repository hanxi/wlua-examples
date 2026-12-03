local skynet = require "skynet"
local wlua = require "wlua"
local app = wlua:default()

app:get("/ticks", function(c)
    local timer = skynet.uniqueservice("example_timer")
    local ticks = skynet.call(timer, "lua", "ticks")
    c:send_json({ ticks = ticks })
end)

app:run()
