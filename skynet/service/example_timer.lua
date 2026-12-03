local skynet = require "skynet"

local ticks = 0

local function tick()
    ticks = ticks + 1
    skynet.timeout(100, tick)
end

skynet.start(function()
    skynet.dispatch("lua", function(_, _, command)
        assert(command == "ticks")
        skynet.retpack(ticks)
    end)
    skynet.timeout(100, tick)
end)
