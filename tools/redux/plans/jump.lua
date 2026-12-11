-- From a title-screen state (captures/t10/title.sstate, 67 s after power-on): same presses as walk1.lua, but keep
-- the mission progress byte $80085908 = YM_MISSION - 1 (MODULE00 picks the stage from it: module = byte + 1,
-- 6 -> 7, 11 -> 14 on a flag) so the game goes to mission YM_MISSION. Screenshots every 3 s, RAM/VRAM dumps.
local m = tonumber(os.getenv("YM_MISSION") or "2")
local secs = tonumber(os.getenv("YM_SECS") or "330") - 67
local p = {}
for s = 3, secs, 3 do p[#p + 1] = { frame = s * 60, shot = string.format("j%03d", s + 67) } end
for s = 70, 160, 10 do p[#p + 1] = { frame = (s - 67) * 60 + 30, press = "START" } end
for f = 60, secs * 60, 20 do p[#p + 1] = { frame = f, poke = 0x80085908, value = m - 1, size = 1 } end
for s = 175, secs + 67, 5 do p[#p + 1] = { frame = (s - 67) * 60, press = "CIRCLE" } end
for _, s in ipairs({ 200, 240, 280, 320 }) do
    if s - 67 < secs then p[#p + 1] = { frame = (s - 67) * 60 + 7, dump = string.format("m%03d", s) } end
end
p[#p + 1] = { frame = secs * 60 + 1, quit = true }
return p
