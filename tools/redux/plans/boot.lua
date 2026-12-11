-- Boot and take a screenshot every 3 s for YM_SECS seconds (default 90); press START every 10 s when YM_START=1.
local secs = tonumber(os.getenv("YM_SECS") or "90")
local p = {}
for s = 3, secs, 3 do p[#p + 1] = { frame = s * 60, shot = string.format("b%03d", s) } end
if os.getenv("YM_START") == "1" then
    for s = 10, secs, 10 do p[#p + 1] = { frame = s * 60 + 30, press = "START" } end
end
p[#p + 1] = { frame = secs * 60 + 1, quit = true }
return p
