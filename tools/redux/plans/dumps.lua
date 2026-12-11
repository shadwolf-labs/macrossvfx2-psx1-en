-- From a state: memory + video memory dumps (YM_DUMPS="frame:name,..."), presses (YM_PRESS), states (YM_STATES).
local p = {}
local n = 0
for fr, k in string.gmatch(os.getenv("YM_DUMPS") or "", "(%d+):([%w_]+)") do
    p[#p + 1] = { frame = tonumber(fr), dump = k, shot = k }
    n = math.max(n, tonumber(fr))
end
for fr, k in string.gmatch(os.getenv("YM_PRESS") or "", "(%d+):(%a+)") do p[#p + 1] = { frame = tonumber(fr), press = k } end
for fr, k in string.gmatch(os.getenv("YM_STATES") or "", "(%d+):([%w_]+)") do p[#p + 1] = { frame = tonumber(fr), state = k } end
p[#p + 1] = { frame = n + 1, quit = true }
return p
