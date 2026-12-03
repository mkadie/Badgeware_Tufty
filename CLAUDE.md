# Badgeware_Tufty — rules for a Claude Code session

Read `RESTART.md`, then `bunnyfeedingfrenzy/claude_tufty_handoff.md` (the port plan,
decisions and acceptance gates), then `SipNPuff/docs/I2C_TARGET_PROTOCOL.md` (the cap
link). The handoff's §3 decisions and §10 working rules apply here.

- **This tree is the root.** Work on the game and the cap firmware happens in the
  submodules, on their branches: `bunnyfeedingfrenzy` → `badgeware-port`,
  `SipNPuff` → `i2c-target-badge`. Never commit to either project's `main`, never
  force-push. After pushing a submodule commit, record it at the top level
  (`git add <submodule> && git commit`).
- **Check out the branch before editing a submodule.** A plain `git submodule update`
  leaves a detached HEAD, and commits made there are easy to lose.
- **The I2C report is a contract between two repos.** Change it only in both places in
  one sitting: `SipNPuff/source/i2c_target_protocol.py` (Pico) and
  `SipNPuff/host/micropython/sipnpuff_badge.py` (badge driver), with the test in
  `SipNPuff/tests/` that pins both, and the table in `README.md`. Bit 0 = sip and
  bit 1 = puff are fixed by the handoff.
- **Hardware facts are unverified until measured on the badge.** Do not invent
  Badgeware API calls; read the installed firmware's docs and believe the device.
- **Physical actions need the user**, who is often away from the screen: batch the
  requests, and announce them on the bench speaker (`~/dev/claude/bench-say.sh`).
- **Tests run without hardware**: `cd SipNPuff && python3 -m pytest tests -q`; the
  desktop game must still start: `cd bunnyfeedingfrenzy && python main.py`.
- Keep `RESTART.md` current at the end of every session.
