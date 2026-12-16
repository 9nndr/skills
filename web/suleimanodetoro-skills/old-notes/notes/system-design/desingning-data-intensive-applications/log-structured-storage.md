# Storage Engines: Bitcask, Segments, and Compaction
## Study Notes - Log-Structured Storage

> **Date:** January 18, 2026
> **Topics:** Riak, Bitcask, append-only logs, segments, compaction, polyglot persistence

---

## Database Systems vs Storage Engines

**They're different layers:**

| Database System | Storage Engine |
|-----------------|----------------|
| PostgreSQL | Heap storage (built-in) |
| Riak | Bitcask (default) |
| MySQL | InnoDB, MyISAM (swappable) |

**Database system** = handles queries, users, security, distribution

**Storage engine** = handles how data actually gets written to/read from disk

---

## What is Riak?

A distributed key-value database.

**PostgreSQL's weakness:**

```
One server in London
        ↓
    PostgreSQL
        ↓
   [all your data]

Problems:
- Server dies? App is down.
- Users in Tokyo? Slow.
- 10 million requests/second? One machine can't handle it.
```

**Riak's approach:**

```
        Riak Cluster
    ┌─────┬─────┬─────┐
    │Node │Node │Node │  ← London
    └─────┴─────┴─────┘
    ┌─────┬─────┬─────┐
    │Node │Node │Node │  ← Tokyo
    └─────┴─────┴─────┘

- Data replicated across nodes
- Any node can handle reads/writes
- Node dies? Others pick up the slack
```

---

## When Would You Use Riak?

| Scenario | PostgreSQL | Riak |
|----------|------------|------|
| Complex queries (JOINs) | ✅ Great | ❌ Can't do it |
| Transactions (transfer money) | ✅ ACID | ❌ Nope |
| Simple key-value at massive scale | 😓 Struggles | ✅ Built for this |
| Must never go down | 😓 Complex setup | ✅ Built-in |

**Real use cases for Riak:**
- Session storage
- Shopping carts
- IoT sensor data
- Game leaderboards

**Bottom line:** Most apps don't need Riak. It's for massive scale + high availability.

---

## Redis vs Riak

**They're completely separate databases. Not related at all.**

| | Redis | Riak |
|--|-------|------|
| Data location | RAM | Disk |
| Speed | Extremely fast | Fast |
| Distributed | Optional add-on | Built-in |
| If server dies | Data gone (unless persisted) | Data safe (replicated) |

Both are key-value stores. Different designs, different trade-offs, different projects.

---

## Polyglot Persistence

**Using multiple databases, each for what it's best at:**

```
Your App
    │
    ├──→ PostgreSQL (users, orders — complex queries)
    │
    ├──→ Redis (sessions, cache — super fast, all RAM)
    │
    ├──→ Elasticsearch (search — "find blue shirts")
    │
    └──→ S3 (images, videos — file storage)
```

**Why not one database for everything?**

Each database is optimized for different workloads. Use the right tool for each job.

---

## Bitcask: Riak's Default Storage Engine

### The Core Idea

```
In-memory hash map (RAM)           Data file on disk (append-only)
┌──────────────────────┐           ┌─────────────────────────────┐
│ key → file position  │           │ cat_video_1: 10 plays       │
│                      │           │ cat_video_2: 5 plays        │
│ "cat_video_1" → 0    │──────────→│ cat_video_1: 11 plays       │
│ "cat_video_2" → 42   │           │ cat_video_1: 12 plays       │
└──────────────────────┘           └─────────────────────────────┘
```

- **All keys in RAM** (hash map pointing to disk locations)
- **All values on disk** (append-only log)
- **Writes are fast** (just append to file)
- **Reads are fast** (hash lookup → one disk seek)

---

### The Constraint

**All keys must fit in RAM.**

If you have 10 billion unique keys, Bitcask won't work.

But if you have fewer keys that get updated frequently (like video play counts), it's very fast.

---

### Best Use Case

> "A storage engine like Bitcask is well suited to situations where the value for each key is updated frequently."

**Example:** Tracking video play counts

- Key = video URL (maybe 1 million videos — fits in RAM)
- Value = play count (updated every time someone clicks play)

Few keys, many writes per key = perfect for Bitcask.

---

## The Problem with Append-Only

You never delete or overwrite. You just keep adding.

```
Data file:
─────────────────────────────
cat_video_1: 1
cat_video_1: 2
cat_video_1: 3
...
cat_video_1: 10000
─────────────────────────────
```

**Problem:** File grows forever. Disk fills up.

**Solution:** Segments + Compaction

---

## Segments

### What Are They?

Instead of one giant file, split the log into multiple smaller files.

```
Instead of:
┌─────────────────────────────────────────────────────────────┐
│ One giant file that grows forever (10GB and counting...)   │
└─────────────────────────────────────────────────────────────┘

Do this:
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ Segment 1        │  │ Segment 2        │  │ Segment 3        │
│ (10MB, closed)   │  │ (10MB, closed)   │  │ (still writing)  │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

---

### How It Works

1. Write to segment 1
2. Segment 1 hits size limit (e.g., 10MB) → close it forever
3. Open segment 2, start writing there
4. Segment 2 hits limit → close it
5. Open segment 3...

---

### What's Inside a Segment?

**ALL keys mixed together.** Not one key per segment.

```
Segment 1:
┌─────────────────────────────────────┐
│ mew: 1                              │
│ purr: 1                             │
│ mew: 2                              │
│ yawn: 1                             │
│ purr: 2                             │
│ mew: 3                              │
│ ...                                 │
└─────────────────────────────────────┘
```

Whatever writes come in, they go into the current segment. All jumbled together in order of arrival.

---

## Compaction

### What Is It?

**Removing old duplicate entries, keeping only the latest value for each key.**

---

### Why Do You Need It?

Look at a segment:

```
Segment 1:
┌─────────────────────────────────────┐
│ mew: 1                              │
│ mew: 2                              │
│ mew: 3                              │
│ ...                                 │
│ mew: 10000                          │
└─────────────────────────────────────┘
```

10,000 entries. But you only care about the CURRENT count: `mew: 10000`.

The other 9,999 entries are garbage.

---

### How It Works

**Take all the latest key-value entries, move to new file, delete the old bloated file.**

```
Old segment:                    New segment (compacted):
┌──────────────┐                ┌──────────────┐
│ mew: 1       │                │ mew: 10000   │
│ mew: 2       │   ──────→      └──────────────┘
│ mew: 3       │   
│ ...          │   Write new file with only
│ mew: 10000   │   latest values, delete old.
└──────────────┘
```

---

### With Multiple Keys

```
Before compaction:              After compaction:
┌──────────────┐                ┌──────────────┐
│ mew: 1       │                │ mew: 4       │  ← latest mew
│ purr: 1      │                │ purr: 3      │  ← latest purr
│ mew: 2       │   ──────→      │ yawn: 1      │  ← latest yawn
│ yawn: 1      │                └──────────────┘
│ purr: 2      │                
│ mew: 3       │                3 entries instead of 10.
│ purr: 3      │                
│ mew: 4       │                
└──────────────┘
```

---

### Why Not Edit In Place?

The segment is **append-only**. You never modify it.

You create a clean replacement and swap. Then delete the old file.

---

### Is Compaction Automatic?

**Yes.** Runs in a background process.

```
Main thread:           Background thread:
    │                       │
 Handles your              Watches segments
 reads/writes              │
    │                      "Segment has too many duplicates"
    │                       │
    │                      Compacts it
    │                       │
    │                      "Done, swapping files"
```

You don't trigger it manually. The database handles its own housekeeping.

(Admins CAN configure when/how often it runs, or trigger manually if needed.)

---

### "But What If I Need the Old Values?"

**You don't.** That's the assumption.

This is a key-value store. When you ask "what's the count for mew?", you want `10000`, not the entire history.

The old entries exist because append-only logs don't overwrite — not because you need them.

**If you DID need history:**
- Use event sourcing
- Use a database with versioning
- Don't run compaction

But Bitcask assumes: **you only care about the latest value per key.**

---

## Merging Segments

After compaction, segments are small. You can merge multiple compacted segments into one:

```
Segment 1 (compacted):    Segment 2 (compacted):    Merged segment:
┌──────────────┐          ┌──────────────┐          ┌──────────────┐
│ mew: 100     │    +     │ mew: 200     │    =     │ mew: 200     │
│ purr: 50     │          │ yawn: 30     │          │ purr: 50     │
└──────────────┘          └──────────────┘          │ yawn: 30     │
                                                    └──────────────┘

(If same key in both, keep the newer one)
```

This happens in background. Old segments deleted after merge completes.

---

## Segments vs Compaction

| Segments | Compaction |
|----------|------------|
| "File too big, start a new one" | "Too many duplicates, remove old ones" |
| Creates more files | Shrinks existing files |
| Happens during writes | Happens in background |
| Prevents single huge file | Reclaims wasted space |

**They work together:**

1. You write, file grows
2. File hits limit → **split** (start new segment)
3. Old segment has tons of duplicates → **compact** it
4. Compacted segments are tiny → **merge** them
5. Delete old files

---

## Key Terminology

| Term | Definition |
|------|------------|
| **Riak** | Distributed key-value database |
| **Bitcask** | Riak's default storage engine |
| **Append-only log** | File where you only add to the end, never overwrite |
| **Segment** | One chunk of the log (file closes when it hits size limit) |
| **Compaction** | Removing old duplicates, keeping only latest value per key |
| **Merging** | Combining multiple compacted segments into one |
| **Polyglot persistence** | Using multiple databases for different purposes |

---

## Key Takeaways

1. **Database system ≠ storage engine** — Riak is the database, Bitcask is how it stores data

2. **Bitcask keeps all keys in RAM, values on disk** — fast, but keys must fit in memory

3. **Append-only logs are fast but wasteful** — you accumulate garbage

4. **Segments split the log into manageable files** — prevents one giant file

5. **Compaction removes old duplicates** — take latest values, write new file, delete old bloated file

6. **All this happens automatically in the background** — database cleans up after itself

7. **Different databases for different jobs** — PostgreSQL for complex queries, Redis for caching, Riak for distributed key-value at scale

---

## The Big Picture

```
Write comes in
      ↓
Append to current segment
      ↓
Segment full? → Close it, open new one
      ↓
Background: Compact old segments (remove duplicates)
      ↓
Background: Merge small compacted segments
      ↓
Delete old files, reclaim disk space
```

Simple append-only writes + background cleanup = fast AND space-efficient.