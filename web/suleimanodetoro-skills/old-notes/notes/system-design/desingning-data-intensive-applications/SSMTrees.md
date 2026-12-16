# SSTables and LSM-Trees
## Study Notes - Sorted Storage and Efficient Merging

> **Date:** January 21, 2026
> **Topics:** SSTables, Sorted String Tables, sparse indexes, merging, compression, LSM-Trees

---

## Quick Recap: The Problem with Bitcask

Before diving into SSTables, remember what Bitcask does:

```
RAM: Hash map with ALL keys
┌────────────────────────┐
│ "mew" → byte 0         │
│ "purr" → byte 100      │
│ "handoff" → byte 4096  │
│ (every single key)     │
└────────────────────────┘
            ↓
Disk: Unsorted segment (append-only)
[mew:1][purr:1][mew:2][yawn:1][purr:2]...
```

**Fast reads:** O(1) — hash map tells you exactly where to go.

**The constraint:** ALL keys must fit in RAM.

**The question:** What if you have 10 billion keys? They won't fit. Now what?

---

## Enter SSTables

### What is an SSTable?

**SSTable = Sorted String Table**

Same concept as before (segments with key-value pairs), but with one change:

**The keys are sorted.**

---

### Before (Bitcask-style unsorted):

```
Segment (entries in arrival order):
┌─────────────────────────────────────┐
│ mew: 1                              │
│ purr: 1                             │
│ yawn: 1                             │
│ mew: 2                              │
│ purr: 2                             │
└─────────────────────────────────────┘

Keys are jumbled. Whatever comes in, append it.
```

---

### After (SSTable sorted):

```
SSTable (sorted by key alphabetically):
┌─────────────────────────────────────┐
│ mew: 2                              │
│ purr: 2                             │
│ yawn: 1                             │
└─────────────────────────────────────┘

Keys in order. Always.
```

---

## The Concern: "Doesn't Sorting Break Fast Writes?"

### What are Sequential Writes?

**Sequential writes = writing to the end of a file, one after another.**

```
Sequential writes (append-only):

File: [data][data][data][NEW DATA GOES HERE →]

Disk head moves in one direction. Fast.
```

Think of it like writing in a notebook — just write on the next blank line.

---

### What are Random Writes?

**Random writes = jumping around to different positions.**

```
Random writes (inserting in sorted order):

File: [aaa][bbb][ddd][eee]
              ↑
         INSERT ccc HERE

You have to go to the middle, shift stuff around. Slow.
```

Like being told "actually, insert this between page 5 and 6." You'd have to tear pages out, rearrange, tape things together.

---

### The Concern:

If segments must be SORTED, doesn't that mean we can't just append? We'd have to insert each new entry in its correct sorted position.

That would kill performance.

---

### The Answer:

There's a trick to get sorted segments WITHOUT giving up fast writes. The book explains this later (spoiler: you keep a sorted structure in RAM, then flush it to disk as a sorted segment periodically).

For now, just know: **SSTables are sorted, and there's a way to make it work.**

---

## Why Bother Sorting? The Advantages

### Advantage 1: You Don't Need All Keys in RAM

**Bitcask:** To find a key quickly, you need every key in the RAM hash map.

**SSTable:** Data is sorted. You can binary search on disk without having all keys in RAM.

```
Unsorted (Bitcask):
[mew][purr][yawn][handoff][cat]...
  ↓
Where's "handoff"? Could be anywhere. Need hash map to tell you.


Sorted (SSTable):
[aaa][bbb][cat][dog][handoff][mew][purr][yawn][zebra]
  ↓
Where's "handoff"? Binary search. Jump to middle, compare, go left or right.
```

---

### Advantage 2: Efficient Merging

Because segments are sorted, you can merge them efficiently using the mergesort algorithm.

This is a BIG deal. Let's dive into it.

---

## Merging Sorted Segments

### The Scenario:

You have 3 old segments. You want to merge them into 1 new segment.

Each segment is already sorted:

```
Segment 1: handbag → handful → handicap → handkerchief → handlebars → handprinted
Segment 2: handcuffs → handful → handicap → handiwork → handkerchief → handprinted
Segment 3: handful → handicap → handiwork → handlebars → handoff → handprinted
```

---

### The Mergesort Approach:

You don't need to load everything into RAM. Just look at the "front" of each segment at any moment.

```
Step 1: Look at first key of each segment
        Segment 1: handbag
        Segment 2: handcuffs
        Segment 3: handful
        
        "handbag" is lowest alphabetically → write to output
        Move Segment 1's pointer forward
        
Step 2: Compare fronts again
        Segment 1: handful
        Segment 2: handcuffs
        Segment 3: handful
        
        "handcuffs" is lowest → write to output
        Move Segment 2's pointer forward
        
Step 3: Continue...
        Compare fronts, write lowest, move pointer, repeat.
```

---

### When Same Key Appears in Multiple Segments:

`handful` appears in all 3 segments:
- Segment 1: handful: 40308
- Segment 2: handful: 42307
- Segment 3: handful: 44662

Which value do you keep?

---

### The Rule: Newer Segment Wins

Segments are created in chronological order:

```
Segment 1: Created Monday    (oldest)
Segment 2: Created Tuesday
Segment 3: Created Wednesday (newest)
```

Everything in Segment 3 was written AFTER everything in Segment 1 and 2.

So if a key appears in multiple segments, **always keep the value from the newest segment.**

```
Segment 1: handful: 40308  ← discard
Segment 2: handful: 42307  ← discard
Segment 3: handful: 44662  ← keep this one

Merged output: handful: 44662
```

No timestamps needed. Segment order = time order.

---

### Why is This Efficient?

You only read the "front" of each segment at any moment. You never have to jump around or load the whole file into memory.

Just stream through all segments start-to-finish, comparing as you go.

**This only works because the segments are sorted.**

---

### Merging Visually:

```
Segment 1:   [handbag: 8786] → [handful: 40308] → [handicap: 65995] → ...
Segment 2:   [handcuffs: 2729] → [handful: 42307] → [handicap: 67884] → ...
Segment 3:   [handful: 44662] → [handicap: 70836] → [handiwork: 45521] → ...
                    ↓
            Compare these "fronts"
            Write lowest to output
            Move that pointer forward
            Repeat
                    ↓
Merged:      [handbag: 8786] → [handcuffs: 2729] → [handful: 44662] → [handicap: 70836] → ...
```

---

## "Looking at the Front" vs "Reading a Random Key"

**Important distinction:**

---

### "Only look at the front" = During MERGING

When you're merging segments, you walk through ALL of them start to finish.

You're not searching FOR a specific key. You're processing ALL keys to create a new merged file.

---

### Reading/Querying = Different Operation

When you want to FIND a specific key (like "handoff"), that's when being sorted helps differently:

```
Sorted segment:
[aaa][bbb][ccc]...[handoff]...[zzz]
  ↓
Binary search. Jump to middle, compare, go left or right. Fast.
```

---

### Two Different Things:

| Operation | What you're doing | How sorted helps |
|-----------|-------------------|------------------|
| Merging | Combining all segments | Walk front-to-back efficiently, don't need all data in RAM |
| Reading | Finding one specific key | Binary search instead of full scan |

---

## The Sparse Index

### Bitcask's Full Index (What We Had Before):

```
RAM index has EVERY key:
┌─────────────────────┐
│ handbag → 102134    │
│ handcuffs → 102200  │
│ handful → 102250    │
│ handicap → 102300   │
│ handiwork → 102350  │  ← every single key
│ handkerchief → ...  │
│ handlebars → ...    │
│ handoff → ...       │
│ handprinted → ...   │
│ handsome → 104667   │
│ ... millions more   │
└─────────────────────┘
```

O(1) lookups, but ALL keys must fit in RAM.

---

### SSTable's Sparse Index:

```
RAM index has only SOME keys:
┌─────────────────────┐
│ hammock → 100491    │
│ handbag → 102134    │
│ handsome → 104667   │  ← only a few keys
│ hangout → 106812    │
└─────────────────────┘
```

Way less RAM needed.

---

### How Do You Find a Key Not in the Index?

**Example:** Find `handiwork`, but it's not in the sparse index.

```
Sparse index:
┌─────────────────────┐
│ handbag → 102134    │
│ handsome → 104667   │
└─────────────────────┘
```

**Step 1:** Look at sparse index.

**Step 2:** `handiwork` is alphabetically between `handbag` and `handsome`.

**Step 3:** Jump to `handbag`'s offset (102134).

**Step 4:** Scan forward until you find `handiwork` (or hit `handsome` and know it doesn't exist).

```
Jump to 102134, scan this range:
┌─────────────────────────────────────────────────────────────────┐
│ handbag → handcuffs → handful → handicap → handiwork            │
└─────────────────────────────────────────────────────────────────┘
                                                  ↑
                                              Found it!
```

---

### Why This Works:

The data is SORTED. So you KNOW `handiwork` must be between `handbag` and `handsome`.

You only scan a small block, not the whole file.

---

### The Trade-off:

| | Bitcask (full index) | SSTable (sparse index) |
|--|----------------------|------------------------|
| RAM usage | Every key | One key per few KB |
| Read speed | O(1) instant | Jump + small scan |
| 1 billion keys | Need tons of RAM | Still works fine |

---

### "One key per few kilobytes is sufficient"

The book says: keeping one index entry for every few KB of data is enough.

Why? Because scanning a few KB is basically instant. So you don't need to index every key — just enough to get you close.

---

## Edge Cases: What If Key Is Out of Range?

### Case 1: Key is Before First Indexed Key

```
Sparse index:
┌─────────────────────┐
│ handbag → 102134    │  ← first entry
│ handsome → 104667   │
│ hangout → 106812    │
└─────────────────────┘

You search for: "aardvark"
```

`aardvark` < `handbag` alphabetically.

**Solution:** Scan from the BEGINNING of the file up to `handbag`'s offset. If not found, it doesn't exist.

---

### Case 2: Key is After Last Indexed Key

```
Sparse index:
┌─────────────────────┐
│ handbag → 102134    │
│ handsome → 104667   │
│ hangout → 106812    │  ← last entry
└─────────────────────┘

You search for: "zebra"
```

`zebra` > `hangout` alphabetically.

**Solution:** Scan from `hangout`'s offset to the END of the file. If not found, it doesn't exist.

---

### Case 3: Key Simply Doesn't Exist

```
You search for: "handxyz"

Index says it's between handsome (104667) and hangout (106812).
You scan that range.
You hit "hangout" without finding "handxyz".
It doesn't exist.
```

---

### Summary of Edge Cases:

| Situation | What to do |
|-----------|------------|
| Key < first indexed key | Scan from file start to first index offset |
| Key > last indexed key | Scan from last index offset to file end |
| Key between two indexed keys | Scan between those two offsets |
| Key not found in scanned range | It doesn't exist |

---

## Block Compression

### The Realization:

You're already going to scan a small range of keys anyway (because of sparse index).

So why not compress that whole range into a block?

---

### Before (Uncompressed):

Raw key-value pairs stored as plain bytes on disk:

```
Disk:
┌─────────────────────────────────────────────────────────────────┐
│ h a n d b a g : 8 7 8 6 | h a n d c u f f s : 2 7 2 9 | ...    │
└─────────────────────────────────────────────────────────────────┘

Just raw text/bytes. What you see is what's stored.
```

---

### After (Compressed):

Run a compression algorithm (gzip, lz4, snappy) on that block:

```
Disk:
┌─────────────────────────────────────┐
│ █▀▄▀█▄▀▄█▀▄█▀▄▀█▄▀█▄▀█▄▀█          │
└─────────────────────────────────────┘

Same data, but encoded smaller.
```

---

### Why Does Compression Work Well Here?

Compression finds patterns. Look at these keys:

```
handbag
handcuffs
handful
handicap
handiwork
handkerchief
handlebars
handoff
handprinted
```

They ALL start with `hand`. A compression algorithm notices:

```
Instead of storing "hand" 9 times,
store it once and reference it.
```

Sorted data compresses REALLY well because similar keys are next to each other.

---

### How It Works With Sparse Index:

```
Sparse index:
┌─────────────────────┐
│ handbag → block 1   │
│ handsome → block 2  │
│ hangout → block 3   │
└─────────────────────┘

Disk:
[Block 1 compressed][Block 2 compressed][Block 3 compressed]
```

Each sparse index entry points to a compressed block, not individual keys.

---

### When You Search for `handiwork`:

1. Sparse index says: between `handbag` and `handsome` → Block 1
2. Read Block 1 from disk (compressed, small)
3. Decompress it in RAM
4. Scan for `handiwork`

---

### Why Bother?

| Benefit | Explanation |
|---------|-------------|
| Saves disk space | Compressed data is smaller |
| Faster reads | Less bytes to read from disk (I/O bandwidth) |
| You're scanning anyway | Decompression cost is worth it since you'd scan the range regardless |

---

### Compression Summary:

| | Before | After |
|--|--------|-------|
| Format | Raw bytes | Compressed blob |
| Size | Bigger | Smaller |
| Readable directly? | Yes | No, must decompress first |

You're just squishing the same data smaller. The trade-off is a small CPU cost to decompress, but you save disk space and I/O time.

---

## SSTable vs Bitcask: The Full Comparison

| Feature | Bitcask (unsorted + hash map) | SSTable (sorted + sparse index) |
|---------|-------------------------------|--------------------------------|
| Segment order | Unsorted (arrival order) | Sorted by key |
| Index type | Full (every key in RAM) | Sparse (some keys in RAM) |
| RAM requirement | ALL keys must fit | Minimal |
| Read speed | O(1) instant | O(log n) + small scan |
| Merging | Scan everything, check each key | Mergesort (efficient streaming) |
| Compression | Less effective (random order) | Very effective (similar keys together) |
| Best for | Few keys, many updates per key | Many keys, won't fit in RAM |

---

## It's Not "SSTable is Better"

**It's about trade-offs.**

**Bitcask:**
- Keys fit in RAM? → Use it. O(1) reads. Fast as hell.

**SSTable:**
- Keys DON'T fit in RAM? → Can't use Bitcask. SSTable is the best you can do. Sort the data → sparse index → binary search + small scan → O(log n).

---

## Key Terminology

| Term | Definition |
|------|------------|
| **SSTable** | Sorted String Table — segment file with keys in sorted order |
| **Sparse Index** | Index that only stores SOME keys (not all), pointing to ranges |
| **Sequential Writes** | Writing to the end of a file, one after another (fast) |
| **Random Writes** | Jumping to different positions to insert (slow) |
| **Mergesort** | Algorithm that merges sorted lists efficiently by comparing fronts |
| **Block Compression** | Compressing a group of key-value pairs together |
| **Binary Search** | Finding a value in sorted data by repeatedly halving the search range |

---

## Key Takeaways

1. **SSTable = Sorted Segment** — Same as before, but keys are in alphabetical order

2. **Sorting seems to break fast writes** — But there's a trick (covered later)

3. **Sorted data enables binary search** — Don't need all keys in RAM

4. **Sparse index** — Store only some keys in RAM, jump to approximate location, scan small range

5. **Efficient merging** — Because segments are sorted, you can merge by comparing "fronts" (mergesort style)

6. **Newer segment always wins** — When same key in multiple segments, keep the newest value

7. **Block compression** — Group keys into blocks, compress them, sparse index points to blocks

8. **Similar keys compress well** — Sorted data puts similar keys together (hand, handbag, handcuffs...)

9. **It's all trade-offs** — Bitcask is faster if keys fit in RAM. SSTable works when they don't.

---

## What's Next (Not Yet Covered)

- How to actually construct SSTables without losing sequential writes (the trick)
- LSM-Trees (Log-Structured Merge Trees) — the full architecture
- Bloom filters — quickly check "this key definitely doesn't exist"
- Compaction strategies
- Read/write amplification

---

## The Big Picture So Far

```
Bitcask:
- Append to unsorted log
- Keep ALL keys in RAM hash map
- Fast, but limited by RAM

SSTable:
- Sorted segments
- Sparse index (only some keys in RAM)
- Works with billions of keys
- Efficient merging via mergesort
- Great compression

Both use:
- Append-only writes (mostly)
- Segments
- Compaction to remove duplicates
- Background merging
```

The evolution: Same core ideas, but SSTable removes the "all keys in RAM" constraint by leveraging sorting.