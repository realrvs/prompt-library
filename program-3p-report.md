---
name: program-3p-report
description: Preparation of a 3P report (Progress, Plans, Problems) for one program based on the program configuration file, charter, and connected sources (EvaProject / GitVerse issues / EvaWiki / Confluence / Jira / Slack). Use when the user asks for a 3P report, program status, progress/plans/problems, or program escalation. Do not invent dates, numbers, owners, or statuses: a gap is marked as Not verified. Confidence in dates is a two-step function (consistency flag, then threshold based on the calibration log), not a model assessment.
---

# program-3p-report

Preparation of a 3P report (Progress, Plans, Problems) for one program.
One run = one program. Sources and their locations are defined by
the program configuration file ([program-name].md from [config folder]);
no other sources are read.

## Resolving placeholders (RECOMMENDATION #3)

| Placeholder | How to resolve | Example |
|---|---|---|
| [config folder] | Environment variable CONFIG_FOLDER or path from gigacode.json configPath | D:\projects\programs\config |
| [reports folder] | Environment variable REPORTS_FOLDER or path from gigacode.json reportsPath | D:\projects\programs\reports |
| [program-name] | Program name from user request or from configuration | migration-2026 |

If the environment variable is not set, ask the user. Do not guess.

## When to use

- The user asks for a 3P report, program status, or a summary of progress/plans/problems.
- The user asks to check whether escalation is needed for the program.
- The request contains 3P, Progress Plans Problems, program status, or escalation.

Do NOT use for: portfolio report (multiple programs), team status, sprint review.
One program per run is a hard constraint.

## Required inputs

1. Program name and its configuration file ([program-name].md, [config folder]).
2. Launch type: scheduled or unscheduled.
3. Report date.
4. Previous report: the last scheduled 3P report for this program before the
   report date, from [reports folder].

If any input is missing, unclear, contains unfilled placeholders,
or the charter is unavailable:
- unscheduled launch stop and request information;
- scheduled launch return Skipped - [reason].

## Sources (only those listed in the configuration)

- **Charter (required).** URL from configuration. If unavailable mark Skipped.
- **EvaProject / Jira / GitVerse issues.** Statuses, completions, blockers, open
  risks since the last report.
- **EvaWiki / Confluence.** Changes in scope, milestones, dates.
- **Slack.** Context only. Any decision from Slack must be confirmed in EvaProject/Jira
  or EvaWiki/Confluence; otherwise mark Not verified.
- **Dependencies.** Check each tracking link from the configuration.
- **GitVerse repository.** PRs, build statuses, issues only for code Progress,
  not milestone statuses.

If a source requires access the owner does not have: mark
Absent no access and continue.

## State definitions

- **Green** = on schedule, no unmitigated risks. No intervention required.
- **Yellow** = milestone at risk OR risk without mitigation; recovery is possible
  within the program. Intervention at program level is required.
- **Red** = milestone will be missed OR the blocker needs external help.
  Intervention above program level is required.

**Risk** = future event with an owner and a mitigation plan. A past event is
a problem, not a risk.

**Escalation** if any:
- Red state;
- Yellow two times in a row (per status-log, see Step 3);
- external blocker;
- decision outside the owner authority;
- agreed date at risk.

Agreed date at risk is the same condition as Step 1 flag
blocker dependency is open and the milestone date has not moved. Not two independent rules:
a triggered flag automatically means escalation on this point. Checked
once (in Step 1), the result is used in two places (Plans + Problems)
to avoid a discrepancy where the flag is set but no escalation exists.

The fact of a shift is taken from two places equally: status-log on the launch date
and calibration-log (a record shift_actual: true for this milestone from the past
report). A discrepancy between them (the log says shift, status-log does not
show it) mark Not verified log and status-log discrepancy
in Sources and gaps and DO NOT count as a flag automatically: priority
goes to status-log as the primary source, the log is secondary. Otherwise the log,
written by the skill itself, could create flags for itself.

## Work steps (order is mandatory)

### Step 0. Read configuration

Read [program-name].md: name, owner, list of sources with exact
links, date of the last report. Do not read anything outside the list.

### Step 1. Consistency flag (FIRST, overrides everything)

For each milestone, check for contradiction with the source:

- milestone is green, but >= 40% of tasks in it are not started (share from EvaProject/issues);
- blocker dependency is open, and the milestone date has not moved;
- milestone date is missing from the source;
- status in the source changed after the date of the last report, and the state is not updated;
- a shift recorded in calibration-log.jsonl for this milestone (a record
  shift_actual: true from the past report), upon repeated High/Medium
  in the current report a candidate for the flag, even if the status in the source formally
  did not change (a date shift does not always change the status). Status did not change
  does not cancel date moved.

If the flag triggered DO NOT output confidence at all. Show
Not confirmed reason: ... in Plans AND add escalation to Problems
with the reason from the list (external blocker / date at risk / ...). The flag is a fact about
a data contradiction; it cannot confidently be right at 0.8. Numeric
confidence (Step 2) is computed only for milestones without a flag.

A flag without a paired escalation in Problems is a FAIL on Step 5 p.1.

### Step 2. Confidence in dates (only if Step 1 did not trigger)

Confidence is a function of data, not a model assessment. Do not guess a number.

**Input of function confidence(v)** for milestone v only from sources:

- closed_ratio = share of closed tasks in the milestone (EvaProject/issues);
- overdue_count = number of milestone overdue in the last 3 reports (status-log);
- blocker_open = is there an open blocker on a milestone dependency (0/1);
- n_v = number of milestones *of this program* with a known outcome (date is fixed
  in the source AND the fact of a shift/no-shift is recorded in status-log on the date
  of the next report).

n_v is a program-level metric, not per-milestone: one value per program,
identical for all its milestones in a given run. The floor protects the program as a whole
(little history no confidence in any milestone), not a specific milestone.

Expected behavior, not a bug: for a newly created milestone the outcome is unknown
by design; n_v grows only after the next report, and the first milestone
of a program will long return Not verified. This is a correct fail-safe with little
history, not a data error.

**Small-n window correlation (note, not a threshold).** overdue_count (last
3 reports) and n_v at small n are partially correlated: the window may overlap
with the same three milestones used to measure the outcome. Medium at n_v = 3
looks more stable than it is. At n_v < 5 add to Sources and gaps:
small overdue window (n=3) stability estimate is inflated. This does not affect the value chosen (thresholds are the same), it only affects the note.

**Rules (explicit formula RECOMMENDATION #4):**

1. **Floor on n.** If n_v < 3 Not verified not enough milestones with known outcome (n={n_v}). Not Medium, not Low. The n=3 threshold is starter, directed
   in a safe direction: an error in either direction gives Not verified, not a number.
2. **Date spread is not shown as a number when n_v < 5** only
   not enough data for spread. +/- 12 days on three points is not statistics.
3. **Thresholds are starter, not calibrated.** Before the first calibration (see Step 3)
   any value carries the label (starter threshold):
   - High: closed_ratio >= 0.8 AND overdue_count == 0 AND blocker_open == 0;
   - Medium: closed_ratio >= 0.6 AND overdue_count <= 1 AND blocker_open == 0;
   - Low: everything else at n_v >= 3.
   Low measured poor data (milestone does not reach Medium).
   Not verified no data. Mixing is forbidden: Low/Medium at
   n_v < 3 is impossible at n_v < 3 only Not verified.

**Explicit formula (if/elif/else):**
`
if n_v < 3:
    return Not verified not enough milestones with known outcome (n={n_v})
elif closed_ratio >= 0.8 AND overdue_count == 0 AND blocker_open == 0:
    return High (starter threshold)
elif closed_ratio >= 0.6 AND overdue_count <= 1 AND blocker_open == 0:
    return Medium (starter threshold)
elif n_v >= 3:
    return Low (starter threshold)
`

### Step 3. Calibration (a process, not a ritual)

Not check every N reports. An append-only calibration log is maintained
(like a hash-chain annotation in regulated-eval).

**Storage and log writing.** File [reports folder]/calibration-log.jsonl,
append-only (one JSON line per record, no overwriting). The skill writes to the log
on each run, not the owner: after Step 5, before saving the report,
the skill appends one line for each milestone of the past report for which
on the date of the current launch there is a fact of a shift/no-shift in status-log. The line:
{"program": "...", "milestone": "...", "reported_confidence": "...", "reported_date": "...", "shift_actual": true/false, "flag": false, "source": "status-log:..."}.

reported_confidence is one of high / medium / low / unverified /
unconfirmed. unverified the milestone was Not verified (floor on n);
unconfirmed Step 1 flag (no confidence, but an outcome may exist).

Only lines with an actual outcome (shift/no-shift
is known in status-log on the launch date) are written to the log. Milestones without an actual outcome are never included including unverified (there is no outcome by design).
unconfirmed is written only if an outcome exists. Records with
reported_confidence: unconfirmed (flag: true) are excluded from
calibration statistics: they had no stated confidence, nothing to compare with. The field flag exists so that the calibrator can explicitly filter them,
not guess by the value of the field.

If [reports folder] is not writable mark Not verified calibration log is not written in Sources and gaps and continue (do not stop
the run: the log is not critical for one report, only for calibration).

**Calibration thresholds are starter, not given:**

- K starter = 10 log records with an actual outcome AND at least 3 different
  milestones in these records. Both conditions are mandatory: 10 records from one or two milestones
  give a threshold skewed toward the type of these milestones (short/long, early/late),
  not the program;
- trigger threshold starter = 0.2 for High, 0.3 for Medium;
- tightening step starter: 0.8 to 0.9 (High), 0.6 to 0.7 (Medium).

Thresholds are recalculated only with >= K records with an actual outcome AND
>= 3 different milestones. If there are >= 10 records but < 3 different milestones calibration does
not start, thresholds remain starter with the label (starter threshold) in the log.
the reason is recorded insufficient sample diversity. This is
also a fail-safe: absence of calibration is more honest than calibration on a homogeneous
sample. The first calibration is by definition rough before K records and 3 milestones
the label is not removed from the report.

**Recalculation rule from the log, not from a feeling:**
- if the share of High to shift > 0.2 at K records the High threshold
  is tightened (0.8 to 0.9);
- if the share of Medium to shift > 0.3 at K records the Medium threshold
  is tightened (0.6 to 0.7).

**Asymmetry is intentional, not an oversight.** Recalculation only in the
direction of tightening. No reverse rule (relax the threshold if the share of High to shift is approximately 0) is intentionally absent: relaxation would turn Medium/Low into High
without a new factual basis this is fabrication of confidence, prohibited
by the constraints. Asymmetry in a safe direction: a too strict threshold gives
Medium/Low (not High), which is honestly labeled as starter threshold before K records.

Recalculating thresholds is recorded in the log (what changed, on what
basis from the log). The label (starter threshold) in the report refers to
confidence thresholds; calibration threshold labels are marked with the same word in the log, not in the report.

## Work steps (order is mandatory) - continued

### Step 4. Collect report sections

Only after Steps 1-2 (confidence is already determined, flags are already set).

- **Progress**: completed milestones, results, changes (EvaProject/issues,
  GitVerse PR/builds).
- **Plans**: next goals, upcoming milestones, confidence in dates
  (High/Medium/Low/Not verified from Step 2, with calibration label).
  A milestone with a Step 1 flag Not confirmed reason: ... and escalation
  in Problems (see Step 1), not confidence.
- **Problems**: risks (owner, mitigation only if present in the source),
  blocked dependencies, escalations (per definitions above; Step 1 flag
  is automatically added here).
- **Sources and gaps**: used, missing, unverified, conflicts.
  Conflict: EvaProject/Jira/GitVerse for statuses and dates, charter and
  EvaWiki/Confluence for scope mark the conflict, do not choose the correct one.
  Also add here: the note small overdue window (n=3) stability estimate is inflated
  at n_v < 5 (Step 2) and Not verified log and status-log discrepancy
  when there is a discrepancy between shift sources (State definitions).

### Step 5. Pre-save verification

1. Every statement and state is checked against definitions
   (Green/Yellow/Red; risk vs problem; escalation by list; flag
   from Step 1 has a paired escalation in Problems).
2. No date/number/owner/status without a source. If found mark
   Not verified and indicate the missing source.
3. Mechanical check of order (not model self-observation): go through the
   Plans section of the report **by milestone lines**. A milestone line in
   Plans has the format
   Milestone name - <confidence> [(starter threshold)] [Not confirmed reason: ...];
   the confidence field is the second element after -, the only source for
   this check. For each milestone with a Step 1 flag take the **confidence field
   of this line**, not search for words by substring. If the field contains
   High/Medium/Low (in any form) FAIL: remove the confidence,
   keep Not confirmed reason: .... Words in the milestone name (Medium phase),
   in Sources and gaps or in another section are not counted the
   check is on the confidence field of the milestone line, not an arbitrary substring
   in the section. The trigger fires independently of whether the model
   remembers the step order.

   **RECOMMENDATION #6:** In implementation, store the Step 1 flag as a
   structured variable (e.g., a dict of milestone_name -> flag_reason),
   not extracted from text. The mechanical check should verify this variable
   before serialization to text.

## Report format

```
Program Owner State Last updated

Progress: completed milestones, results, changes
Plans: next goals, upcoming milestones, confidence in dates
       (High/Medium/Low/Not verified; label (starter threshold)
       before the first calibration; Not confirmed reason: ... at a Step 1 flag;
       milestone line: Milestone name - <confidence> [Not confirmed reason: ...])
Problems: risks (owner, mitigation), blocked dependencies, escalations
Sources and gaps: used, missing, unverified, conflicts
```

Volume one page.

## Saving

- **Scheduled:** [reports folder]/[YYYY-MM-DD]/[program-name]-3p-[YYYY-MM-DD].md.
  Never overwrite: an existing file gets a suffix -v2.
  After saving, remind the owner to update the date of the last report
  in the configuration.
- **Unscheduled:** [reports folder]/ad_hoc/[YYYY-MM-DD]/, file name ends with
  -adhoc. Request confirmation before saving; before saving
  ask the owner to confirm unverified points. Mark Draft requires owner verification.

## Hard constraints

- Only the charter and sources from the configuration. One program per run.
- Never invent a date, number, owner, or status. A gap is better
  than a guess mark Not verified and indicate the missing source.
- Never overwrite a report file.
- Confidence is two-step: a consistency flag (Step 1) overrides numeric
  confidence (Step 2). Do not change the order, checked mechanically (Step 5 p.3).
- Low/Medium and Not verified must not be mixed: Low/Medium require
  n_v >= 3 and data; Not verified means no data.
- Date spread as a number only at n_v >= 5.
- A new date is never proposed.
- A Step 1 flag always has a paired escalation in Problems and never has
  confidence in Plans. Checked mechanically (Step 5 p.3).
- Recalculating calibration thresholds only in the direction of tightening; no relaxation is
  absent intentionally (fabrication of confidence is prohibited).
- The calibration log is written by the skill itself; milestones without an actual outcome
  are not written to the log; unconfirmed records are excluded from calibration statistics.
