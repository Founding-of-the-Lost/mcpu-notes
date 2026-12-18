# "Use GPIO like a GPU uses pixels"

## Where it came from

Driving a display from a microcontroller took too much compute. That led to small GPU-like helper modules, and
then to the question of what a GPU really is: many lanes doing the same simple thing at once, instead of one thing
after another.

The next step was to apply that to I/O instead of pixels:

- Take in many sensors or pins at once.
- Compare each one with its last value, all in parallel.
- Pass on only what changed. Most inputs, and most memory, don't change most of the time.

The same trick applies to memory. Instead of a CPU reading every word to find the few that changed, a row of
registers and comparators sits next to the memory and reports only the changed words.

## The name

"MCPU" started as "Memory Control Processing Unit". A clearer name for what it does is a **hardware change filter**,
or a **report-by-exception engine**. The project often called it a "state filter". It does not compute much. Its job
is to decide what is worth reporting.

## The shape that makes sense

The research done at the end of the project points to one shape:

```
cheap change comparator on every pin or word
        -> event queue
        -> small pool of programmable workers (GPU-style batches), reloadable without a rebuild
```

One processor per pin wastes hardware, because real I/O events are sparse. Cheap comparators on every input are
what make a small shared worker pool enough.

## The four claims the project tried to prove

1. **Real changes, not writes.** Report only when the value really differs, at 64 bytes or finer.
   (An MMU dirty bit flags any write, even one that writes the same value.)
2. **Any writer.** Works for data the CPU didn't write: devices, sensors, the card's own logic.
3. **Cost follows change, not size.** Output and host work grow with the number of changes, not with memory size.
4. **Async.** The filter runs by itself and pushes changes to the host.

What was actually shown is in the [top-level README](../README.md#what-was-learned) and the
[retrospective](../retrospective/retrospective-2026-12-09.md). In short: claim 3 was shown in its own scope; claims 1
and 4 were never built on the PCIe card; claim 2 was shown only with a synthetic on-card writer.

## The bigger vision

Many such units, reprogrammed on the fly and linked together, start to look like an event-driven neural network:
"nothing changed, so no work". That is the field of delta networks and neuromorphic chips. It is not new either,
but it is where the idea fits best. See [`prior-art.md`](prior-art.md).
