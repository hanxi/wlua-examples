local wlua = require "wlua"
local app = wlua:new()

local api = app:group("/api", function(c)
    c.steps = { "before" }
    c:next()
    table.insert(c.steps, "after")
    c:send(table.concat(c.steps, ","))
end)

api:use(function(c)
    table.insert(c.steps, "group")
end)

api:get("/items/:id", function(c)
    table.insert(c.steps, c.params.id)
end)

api:get("/blocked", function(c)
    table.insert(c.steps, "blocked")
    c.res.status = 403
    c:abort()
end, function(c)
    table.insert(c.steps, "unreachable")
end)

app:run()
