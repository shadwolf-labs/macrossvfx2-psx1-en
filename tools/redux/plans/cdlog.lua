-- From a save state: log every CD command the program sends (CD_cw at $800523F0: a0 = command, a1 -> parameters),
-- screenshot every YM_EVERY frames, press YM_BTN every 5 s (optional), YM_PRESS="frame:BUTTON,...", run YM_FRAMES frames.
-- Needs YM_REDUX_ARGS="-interpreter -debugger". Breakpoints set right after loading a state are lost: set at frame 30.
local n, every, btn = tonumber(os.getenv("YM_FRAMES") or "3600"), tonumber(os.getenv("YM_EVERY") or "300"), os.getenv("YM_BTN")
local p = { { frame = 30, bp = tonumber(os.getenv("YM_BP") or "800523f0", 16), max = 100000, a0bytes = 4, reg = "a1" } }
for f = 60, n, every do p[#p + 1] = { frame = f, shot = string.format("t%05d", f) } end
if btn then for f = 300, n, 300 do p[#p + 1] = { frame = f, press = btn } end end
for fr, k in string.gmatch(os.getenv("YM_PRESS") or "", "(%d+):(%a+)") do p[#p + 1] = { frame = tonumber(fr), press = k } end
p[#p + 1] = { frame = n + 1, quit = true }
return p
