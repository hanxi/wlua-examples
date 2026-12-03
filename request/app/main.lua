local wlua = require "wlua"
local app = wlua:default()

app:get("/users/:id", function(c)
    c:send_json({ id = c.params.id, name = c.req.query.name or "" })
end)

app:post("/echo/:id", function(c)
    local body = c.req.body
    if type(body) ~= "table" or type(body.value) ~= "string" then
        return c:send("expected a string field named value", 400)
    end
    c:send_json({
        id = c.params.id,
        name = c.req.query.name or "",
        value = body.value,
    })
end)

app:post("/upload", function(c)
    c:send_json({ bytes = #c.req.body_raw })
end)

app:run()
