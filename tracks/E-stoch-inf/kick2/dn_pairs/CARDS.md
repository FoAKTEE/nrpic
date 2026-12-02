# CARDS.md of kick2/dn_pairs: proposed card entry for the lead (not entered by this helper)

Decision 0069 item 2(c): a paired set with `noise_kick_consistent` on and off at the same random numbers, after the
check (done: `../check/CHECK.md`, "Blocking: none") and a card check (core's q0156, NOT yet run on 2026-12-02 06:05
PST). Decision 0071 item 4: the lead enters card entries in one stated order.

## Prerequisite (not mine)

- q0156 (core, label core-k2-card): the card check of `scratch/core/exe/core_kick-order2b/athena_gpu`. Enter DN128
  only after it has run and core has judged it (`RELEASE-v0.13.md`). If the lead wants it earlier, the entry below
  is its own card test only for these decks; say so in the purpose.

## Entry DN128 (one batch job)

| field | value |
|---|---|
| what | 3 seeds (20262000-20262002, the first G3 seeds) x s = +-1 x option on / absent = 12 members, 128^3, the G3 inflection deck and band (nmax2 = 1024, |n| <= 32), dumps at t = 0 and tlim = N* + 10 |
| decks | `inputs/card128_on.athinput`, `inputs/card128_off.athinput` (the G3 deck without the restart output and with `dump_vars = phi, Pi, chi, K, alpha, gxx, gxy, gxz, gyy, gyz, gzz`; the on deck adds `noise_kick_consistent = true`); smoke-tested at 32^3 for 3 cycles: both parse, 11 fields dumped, no restart files, option line only in on (E-20261202-133827-3662f9f) |
| list | `inputs/card128.list` (written by `inputs/gen_card_list.py 3`) |
| executable | `/data/haiyangw/nrpic/scratch/core/exe/core_kick-order2b/athena_gpu` (both members of a pair on the same build) |
| card-hours | about 0.75: 0.06 a member without the option (`g3/inputs/base00.list` header, G3P-1), +7.5 per cent with it (32^3 processors, this package; the card build is untimed: core's interface text section 8.3). Request 1.0, wall 01:00:00 (14 G3 members fitted one hour) |
| disk | 12 x 0.37 GB = 4.4 GB (two lean dumps of 185 MB a member; a G3-style member was 1.5 GB) |
| priority | 5 (no gate waits for it); 2 if the lead makes it part of a G3 or G2T record |
| prediction | `JOURNAL.md` entry 3, last paragraph (P128): Delta a_zeta in 4e-7 .. 2e-6, positive in every seed; map part below 1e-3 of it; Delta var/var below 1e-8; Delta skew(zeta) 1.2e-6 .. 6e-6 |
| reading | `scripts/dn_read.py OUT --run <run dir> --seeds 0-2 --dumps 1 --procs 3` (dump 1 is tlim with dump_dt = tlim; G3 table map at the reading time; about 40 min a seed on one core: the full map on 2.1e6 cells is the check) then `scripts/sizing.py` is not needed |

Command for the lead (from the worktree, after `git merge --no-edit main`):

    harness/bin/nrpic-queue add --label E-dn128 --priority 5 -- --kind scouting --gate G3 --launcher batch \
      --list tracks/E-stoch-inf/kick2/dn_pairs/inputs/card128.list \
      --exe /data/haiyangw/nrpic/scratch/core/exe/core_kick-order2b/athena_gpu --gpu-hours 1.0 --wall 01:00:00 \
      --package tracks/E-stoch-inf/kick2/dn_pairs \
      --purpose "kick2/dn_pairs DN128 (decision 0069 item 2(c)): 128^3 G3 inflection deck, 3 seeds x s=+-1 x noise_kick_consistent on/absent, lean dumps; prediction dn_pairs/JOURNAL entry 3 (P128)"

(The argument form follows q0156; check it with `nrpic-run submit ... --dry-run` first.)

## Cheaper variant (B), not recommended before one check

6 members (option on only) at 0.39 card-hours, the off members taken from G3's 128 pairs (release card build
core-v0.7, full dumps). The paired difference (1.3e-4 of a_zeta at 32^3) is far above card rounding, but the two
builds differ by five releases; one off member on the k2b card build compared cell by cell with its G3 twin would
have to show identity to rounding first. Option A avoids the question.

## Why so few members

At 32^3 the per-seed scatter of Delta a_zeta is 2.5 per cent of its mean (8 seeds, E-20261202-134629-b109c3c), so a
tenth needs 1 seed and 3 is the minimum for an error; at 128^3 the scatter is at most that (S1) or 8 times smaller
(S2). Unpaired seeds would need about 1.4e4 per arm (`JOURNAL.md` entry 3, D6).
