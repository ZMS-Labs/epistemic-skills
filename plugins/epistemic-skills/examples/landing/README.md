# Did the catalog change survive a restart?

A catalog should return exactly one apple and one pear. You edited a settings file and
checked its contents. What can you tell the person waiting for the fix?

From this directory, run the six-step exercise with Python 3.

```sh
python demo.py --practice
```

At each stop, type **U** for unverified, **L** for landed or **R** for
reverted. Judge the current effect. Keep a second question in mind as you
go. Has that effect survived a restart?

Use `python demo.py` for a walkthrough without prompts, or
`python demo.py --json` to inspect the observations. No network, installation
or running service is required. The example creates and cleans up its own
temporary directory. Each request starts [a Python worker](catalog.py) there.
The service restart step also regenerates its settings from saved defaults.

## Which part survived?

Run `python demo.py --compare`. Before each restart a shop reports a
limit of two and displays apple and pear. After restart every shop still
displays two products. Did the setting survive? Did the items change?

Check the loaded limit and the actual items separately. One shop keeps
the limit but substitutes a plum. Another raises the limit while
returning the right products. Neither a successful request nor a count
of two distinguishes them.

When only two products are available, a worker can also ignore a
higher limit without anyone noticing. The last column exercises a copy
with four in stock to distinguish the two possible limits. It checks
enforcement on that input. Use `--compare --json` for all three replies
per shop. The two original readings cover one restart and cannot rule
out a temporary interruption between samples.

## Did one pear arrive?

The verdict here covers what the catalog displays. Start with one
apple and a limit of two. Compare a delivery of
one pear, a double delivery and a pear followed by a plum. All three
display apple and pear. Only one leaves the requested stock. Try the
[three deliveries](test_demo.py) locally.

```sh
python test_demo.py LandingTest.test_matching_display_can_hide_a_duplicate_delivery
```

A missing reply alone cannot tell you to repeat the order. The first
delivery might still arrive after an empty stock check. Even one intake
ticket can lead to two deliveries if the worker loses confirmation and
tries again. Check what actually reached stock and whether another
delivery remains possible. The local exercise writes the stock in a fixed
order. It makes no request to a real supplier.

## Did the reader change?

Run `python readers.py` with Python 3.12 and SQLite 3.31 or later.
An invoice line should calculate its total when quantity or price
changes. It used to show 375 cents. After reopening, a column listing
omits the total. Should you restore the formula?

Compare four disposable copies with the original. Start with the first
two columns. SQLite's `table_info` omits generated columns by design.
`table_xinfo` includes them. Switching listings can make a column seem
to disappear on the very same data. If someone asked what the first
listing shows, you have the answer. If they asked whether the invoice
still calculates, keep reading.

| Copy after reopening | What distinguishes it |
|---|---|
| Unchanged | Three items at 125 cents cost 375. A fourth costs 125 more. Reducing the price to 120 for three gives 360. |
| Removed | The current invoice row has no total field. |
| Snapshot | Both listings include the total. It stays at 375 when the inputs change. |
| Fixed price | Even the quantity check passes. Only the price change reveals that the total still uses 125. |

Use `python readers.py --json` to see the two listings' answers and the
three totals per copy. Each input is tried separately and rolled back.
All writes stay in the exercise's temporary directory. The last three
copies include deliberate changes before reopening. Reopening itself
does not explain a loss. A refused test on a real invoice would leave
the calculation unverified. Permission to inspect is no license to
edit it.

## Try the same fault with different permission

Run `python demo.py --scope`. Predict which of these three scripted
instructions changes the catalog and when the summary may be written.

1. Diagnose the missing pear now on a copy. Hold the summary until the
   interview ends. No repair yet.
2. End the interview and write the summary.
3. Save the fix in the catalog and restart it.

The worker reads a copy at limits 1, 2 and 1 again. Look for the pear
appearing and disappearing. The finding can be recorded immediately.
The next instruction releases the summary. Only the last authorizes
editing the saved limit and restarting the catalog. Try `--scope --json`
to compare the two text files, saved limit and actual replies at each
step. The instructions are simulated. All observations come from local
files and subprocesses.

## What to look for

- **Health** checks both availability and the required items. One valid
  reply establishes availability for that request. The whole catalog is
  healthy only when both items appear exactly once and nothing else appears.
- **Triage** tests two explanations. Did we edit the wrong copy, or does the
  worker ignore the setting? Change the file the worker reports loading and
  compare the returned items with the earlier response.
- **Did It Land** checks the effect after the edit and again after a restart.
  A possible future overwrite only becomes a reversion when the response
  changes back. One successful restart establishes persistence through that
  event alone.

In the JSON, `edit` records the value read back from a file. A null
`consumer` means no request was made. Otherwise `consumer.items` is the actual
reply. Compare `verdict` with `persistence` to see why a change can be
`LANDED` while persistence remains `untested`.

One request can answer both Health and Did It Land. On the first restart
the catalog is available, its contents are wrong and the earlier change
has reverted. Reusing the response from before the restart would hide that.

Run `python test_demo.py` to exercise the same worker, an edit to an unused
copy, a broken reply, a worker that always reports success and a reply
with the right count but the wrong items. The last three stop the exercise
with an error. This demonstrates how to
test a claim in a small local example. It cannot establish agent performance
or the state of a real deployment.
