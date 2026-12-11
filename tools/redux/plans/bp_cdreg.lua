-- From a save state: log writes to the CD-ROM registers (where the program talks to the drive).
return {
  { frame = 2, bp = 0xBF801801, kind = "Write", width = 1, max = 30 },
  { frame = 2, bp = 0x9F801801, kind = "Write", width = 1, max = 30 },
  { frame = 2, bp = 0x1F801800, kind = "Write", width = 1, max = 30 },
  { frame = 2, bp = 0xBF801800, kind = "Write", width = 1, max = 30 },
  { frame = 600, quit = true },
}
