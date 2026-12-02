# Card entries proposed by kick2/check (for the lead of E-stoch-inf; helpers do not enter them)

None. This package had 0 card-hours and needed none: every check ran on processors (32^3 and 64^3).

What the card side still needs, and whose it is (nothing of it blocks this check):
- The card check of `noise_kick_consistent` (the card build `scratch/core/exe/core_kick-order2/athena_gpu` is
  compiled and run in no test): core's, decision 0069 item 2(f), under the rule of decision 0063 item 2.
- The paired set with the option on and off at the same random numbers (decision 0069 item 2(c)): the lead's.
  Suggested pairing from this check: each production member twice, option absent and present, same seed and
  deck, with `dump_vars` holding at least phi, Pi, chi, K, Mx, My, Mz (the even part of K and chi is where the
  members differ most; M shows whether the option acted). Disk per member is the deck's own; the option adds no
  output and nothing to a restart file. Cost on processors: +6 to 8 per cent (core sec. 8.3; not timed here).
