local wlua = require "wlua"
local app = wlua:default()

app:static_file("/readme.txt", "readme.txt")
app:get("/report", function(c)
    c:file("readme.txt")
end)

local files = app:group("/files", function(c)
    local path = c.params.filepath
    if path:find("%z") or ("/" .. path .. "/"):find("/../", 1, true) then
        c:send("invalid file path", 400)
        c:abort()
    end
end)
files:static_dir("/", "assets")

app:run()
