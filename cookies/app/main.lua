local cookie = require "wlua.cookie"
local wlua = require "wlua"
local app = wlua:default()

app:get("/set", function(c)
    local jar = cookie:new(c)
    assert(jar:set({
        key = "theme",
        value = "dark",
        path = "/",
        httponly = true,
    }))
    c:send("Cookie set")
end)

app:get("/get", function(c)
    local jar = cookie:new(c)
    c:send(jar:get("theme") or "no theme cookie")
end)

app:run()
