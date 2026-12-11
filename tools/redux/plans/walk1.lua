-- From power-on: same START presses as boot.lua YM_START=1, save states at the title / briefing,
-- then press CIRCLE every 5 s (briefing NEXT, plane select ...) with a screenshot every 3 s.
local secs = tonumber(os.getenv("YM_SECS") or "420")
local p = {}
for s = 3, secs, 3 do p[#p + 1] = { frame = s * 60, shot = string.format("w%03d", s) } end
for s = 70, 160, 10 do p[#p + 1] = { frame = s * 60 + 30, press = "START" } end
p[#p + 1] = { frame = 67 * 60, state = "title" }
p[#p + 1] = { frame = 106 * 60, state = "brief01_start" }
p[#p + 1] = { frame = 170 * 60, state = "brief01_panel" }
for s = 175, secs, 5 do p[#p + 1] = { frame = s * 60, press = "CIRCLE" } end
p[#p + 1] = { frame = secs * 60 + 1, quit = true }
return p
