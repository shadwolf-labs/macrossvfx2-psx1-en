-- From a state: screenshot every YM_EVERY frames for YM_FRAMES frames; YM_PRESS="frame:BUTTON,..." (optional);
-- YM_STATES="frame:name,..." save states (optional).
local n, every = tonumber(os.getenv("YM_FRAMES") or "1200"), tonumber(os.getenv("YM_EVERY") or "60")
local p = {}
for f = every, n, every do p[#p + 1] = { frame = f, shot = string.format("s%05d", f) } end
for fr, k in string.gmatch(os.getenv("YM_PRESS") or "", "(%d+):(%a+)") do p[#p + 1] = { frame = tonumber(fr), press = k } end
for fr, k in string.gmatch(os.getenv("YM_STATES") or "", "(%d+):([%w_]+)") do p[#p + 1] = { frame = tonumber(fr), state = k } end
p[#p + 1] = { frame = n + 1, quit = true }
return p
