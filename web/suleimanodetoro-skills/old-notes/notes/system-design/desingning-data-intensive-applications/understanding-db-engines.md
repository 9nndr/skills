# Database Storage Internals
## Study Notes - How Data Actually Gets Saved

> **Date:** January 18, 2026
> **Topics:** Storage engine, WAL, buffer pool, background writer, file system, disk controller

---

## The Big Picture: Layers of Abstraction

When you write `INSERT INTO users (name) VALUES ('Sam')`, your data travels through multiple layers before becoming electrons trapped in silicon.

**Each layer only talks to the one directly below it:**

```
Layer 1: Your Application (Supabase, your code)
    ↓
Layer 2: Database System (PostgreSQL)
    ↓
Layer 3: Storage Engine (buffer pool, WAL, background writer)
    ↓
Layer 4: Operating System File System (ext4, NTFS, APFS)
    ↓
Layer 5: Disk Controller (SSD's internal computer)
    ↓
Layer 6: Physical Storage (flash memory cells, electrons)
```

**Key insight:** Each layer hides complexity from the layer above. PostgreSQL doesn't know how SSDs work. SSDs don't know what a "file" is.

---

## The Journey of a Write Operation

### Step 1: Your Query Arrives

You send:
```sql
INSERT INTO users (name) VALUES ('Sam')
```

PostgreSQL receives this and:
1. **Parses** — understands it's an INSERT
2. **Plans** — figures out the most efficient way
3. **Executes** — hands it to the storage engine

---

### Step 2: Storage Engine Takes Over

Here's where it gets interesting. The storage engine does NOT just write directly to disk.

**It does THREE things:**

```
Your INSERT
    ↓
    ├──→ (a) Write to WAL (immediate, on disk)
    │
    ├──→ (b) Update Buffer Pool (in RAM)
    │
    └──→ (c) Return "success" to you
    
         ... later ...
    
    (d) Background Writer saves dirty pages to actual data files
```

---

## Part A: The Write-Ahead Log (WAL)

### What is WAL?

A special file where PostgreSQL journals every change BEFORE applying it.

```
WAL file (append-only):
─────────────────────────────────
Entry 1: "INSERT row {id:1, name:'Sam'} into users, page 847"
Entry 2: "UPDATE row id=3 in orders, set status='shipped', page 12"
Entry 3: "DELETE row id=99 from logs, page 9342"
─────────────────────────────────
```

---

### Why Write to WAL First?

**Crash safety.**

If power goes out mid-operation:
- RAM is gone (anything in buffer pool = lost)
- But WAL file survived on disk
- PostgreSQL restarts, reads WAL, replays the changes

**WAL = your insurance policy against data loss.**

---

### Why Not Just Write Directly to Data Files?

Because of HOW the writes work:

| WAL Writes | Data File Writes |
|------------|------------------|
| Sequential (append to end) | Random access (jump around) |
| Small (just the change) | Large (whole 8KB pages) |
| Fast | Slow |

**Sequential writes are MUCH faster than random writes.**

---

### The Trade-off

```
Write data twice to disk, but:
  ✅ Your query returns fast (WAL append is quick)
  ✅ You're crash-safe (WAL survives on disk)
  ✅ Background writer can batch the slow random writes
```

**Yes, it writes to disk twice. This is intentional and smart.**

---

## Part B: The Buffer Pool

### What is the Buffer Pool?

A chunk of RAM where PostgreSQL caches data it's working with.

```
Buffer Pool (RAM)
┌─────────────────────────────────────────────┐
│  Page 847 (users table)                     │
│  Page 12 (orders table)                     │
│  Page 100 (users table)                     │
│  Page 9342 (logs table)                     │
└─────────────────────────────────────────────┘
```

---

### Why Not Write Directly to Disk?

**Disk is slow. RAM is fast.**

- RAM access: ~100 nanoseconds
- SSD access: ~100,000 nanoseconds (1000x slower)

If PostgreSQL hit disk on every single operation, it would be painfully slow.

---

### What Are "Pages"?

PostgreSQL organizes data files into fixed-size chunks called **pages** (usually 8KB).

```
users.dat file on disk:
┌────────┬────────┬────────┬────────┬─────
│ Page 0 │ Page 1 │ Page 2 │ Page 3 │ ...
│  8KB   │  8KB   │  8KB   │  8KB   │
└────────┴────────┴────────┴────────┴─────
```

When PostgreSQL needs row #500, it loads the entire page containing that row into the buffer pool.

---

### What Does "Dirty" Mean?

**Dirty = changed in RAM but not yet saved to disk.**

Think of it like an unsaved Word document:

```
You open a file         → loads into RAM
You type some stuff     → RAM changes, disk still has old version
You see "unsaved" dot   → that's "dirty"
You hit save            → disk now matches RAM
No more dot             → "clean"
```

**Same with database pages:**

```
Page loaded from disk        → page.is_dirty = false (clean)
You INSERT a new row         → page modified in RAM
                             → page.is_dirty = true (dirty)
Background writer saves it   → page.is_dirty = false (clean again)
```

---

## Part C: The Background Writer

### What is It?

A separate process that's part of PostgreSQL. It runs in a loop, periodically writing dirty pages to disk.

When you start PostgreSQL, it spawns several helper processes:

```
$ ps aux | grep postgres

postgres: main process
postgres: background writer    ← this one
postgres: WAL writer
postgres: checkpointer
postgres: stats collector
```

---

### What Does It Do?

Simplified pseudocode:

```python
while True:
    sleep(200ms)
    
    for page in buffer_pool:
        if page.is_dirty:
            write_to_disk(page)
            page.is_dirty = False
```

---

### Visually:

```
Buffer Pool (RAM) - BEFORE
┌─────────────────────────────────────────────┐
│  Page 847 (users) — DIRTY                   │
│  Page 12 (orders) — DIRTY                   │
│  Page 100 (users) — clean                   │
│  Page 9342 (logs) — DIRTY                   │
└─────────────────────────────────────────────┘
        ↓
   Background writer wakes up
        ↓
   "I see 3 dirty pages. Let me write them."
        ↓
   Writes page 847 → /var/lib/postgresql/data/base/users
   Writes page 12  → /var/lib/postgresql/data/base/orders
   Writes page 9342 → /var/lib/postgresql/data/base/logs
        ↓
Buffer Pool (RAM) - AFTER
┌─────────────────────────────────────────────┐
│  Page 847 (users) — clean                   │
│  Page 12 (orders) — clean                   │
│  Page 100 (users) — clean                   │
│  Page 9342 (logs) — clean                   │
└─────────────────────────────────────────────┘
```

---

### Your Query Doesn't Wait

This is **asynchronous**. When you do an INSERT:

1. WAL write happens (you wait for this — it's fast)
2. Buffer pool update happens (instant, it's RAM)
3. You get "success" response
4. Background writer saves to data files **later** (you don't wait)

---

### What About the Checkpointer?

Background writer is lazy — it writes SOME dirty pages but not necessarily ALL.

The **checkpointer** runs less frequently (every few minutes) and guarantees ALL dirty pages get written.

After a checkpoint:
- Everything is safely on disk
- PostgreSQL can delete old WAL entries (they're no longer needed for recovery)

---

## Part D: Below the Database — File System

### What Happens When Background Writer Calls write()?

When PostgreSQL says:
```c
write(file_descriptor, page_data, 8192)  // write 8KB
```

The operating system's file system takes over.

---

### The File System's Job

PostgreSQL thinks in **files and offsets:**
```
"Write to file /var/lib/postgresql/data/base/12345/67890 at offset 8192"
```

But the disk thinks in **block numbers:**
```
"Write to block #847291"
```

**The file system translates between these.**

---

### How?

The file system maintains a map:

```
File: /var/lib/.../67890
├── Bytes 0-4095      → Block #847290
├── Bytes 4096-8191   → Block #847291
├── Bytes 8192-12287  → Block #847292   ← offset 8192 lands here
└── ...
```

So when PostgreSQL says "offset 8192", the file system says "that's block #847292."

---

## Part E: Below the File System — Disk Controller

### The SSD Has Its Own Computer

Your SSD contains a mini-computer called the **controller**.

The OS says: "Write to block #847292"

But the SSD might actually store it somewhere completely different internally.

---

### Why? Flash Translation Layer (FTL)

**Problem 1:** SSDs can't overwrite data in place. They must:
1. Erase a whole block first (slow)
2. Then write new data

**Problem 2:** Each cell can only be written ~10,000-100,000 times before it dies.

**Solution:** The SSD lies to the operating system.

```
OS: "Write to logical block 847292"
                ↓
SSD Controller: "I'll actually put this in physical cell group #1847291
                 because that area is fresher.
                 I'll update my internal mapping table."
                ↓
Flash Memory: *electrons get trapped*
```

This is called **wear leveling** — spreading writes around so no single cell dies early.

---

## Part F: The Actual Hardware

### Finally: Electrons

At the very bottom, your data becomes:

```
Flash memory cell:
├── Charged    = 1
├── Uncharged  = 0
```

Billions of tiny cells holding or not holding electrical charges.

That's your data. That's Sam's name. Trapped electrons in silicon.

---

## The Complete Picture

```
┌─────────────────────────────────────────────────────────────────┐
│  YOUR CODE                                                      │
│  INSERT INTO users (name) VALUES ('Sam')                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  POSTGRESQL                                                     │
│  Parser → Planner → Executor                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STORAGE ENGINE                                                 │
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌──────────────────┐    │
│  │ WAL Writer  │    │ Buffer Pool │    │ Background Writer│    │
│  │             │    │   (RAM)     │    │                  │    │
│  │ Append to   │    │             │    │ Periodically     │    │
│  │ log file    │    │ Page 847:   │    │ writes dirty     │    │
│  │ immediately │    │ DIRTY       │    │ pages to disk    │    │
│  └──────┬──────┘    └─────────────┘    └────────┬─────────┘    │
│         │                                       │               │
└─────────┼───────────────────────────────────────┼───────────────┘
          │                                       │
          │  (both use file system)               │
          ↓                                       ↓
┌─────────────────────────────────────────────────────────────────┐
│  FILE SYSTEM (ext4, NTFS, etc.)                                 │
│                                                                 │
│  "File X, offset 8192" → "Block #847292"                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  DISK CONTROLLER (SSD)                                          │
│                                                                 │
│  "Logical block #847292" → "Physical cell group #1847291"       │
│  (wear leveling, garbage collection, etc.)                      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  FLASH MEMORY                                                   │
│                                                                 │
│  Electrons trapped in silicon cells                             │
│  01010011 01100001 01101101 = "Sam"                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Common Confusions Cleared Up

### "Why does it write to disk twice (WAL + data files)?"

Because WAL writes are fast (sequential append) and give you crash safety immediately. Data file writes are slow (random access) and can be batched later. You get speed AND safety.

---

### "Is the buffer pool inside PostgreSQL or the OS?"

**Inside PostgreSQL.** It's RAM that PostgreSQL manages itself. The OS also has its own file cache, but that's separate.

---

### "Is the background writer part of PostgreSQL?"

**Yes.** It's a PostgreSQL process, spawned when PostgreSQL starts. It's part of the storage engine.

---

### "What's the difference between background writer and checkpointer?"

- **Background writer:** Lazy, writes SOME dirty pages periodically
- **Checkpointer:** Thorough, guarantees ALL dirty pages written, runs less often

---

### "If I query data, does it always hit disk?"

**No.** If the data is already in the buffer pool (RAM), PostgreSQL returns it immediately without touching disk. That's the whole point of caching.

---

### "What happens if power goes out?"

1. RAM is lost (buffer pool gone)
2. WAL file survives on disk
3. PostgreSQL restarts, reads WAL
4. Replays all changes that weren't yet in data files
5. Your data is safe

---

## Key Terminology

| Term | Definition |
|------|------------|
| **Storage Engine** | Part of database that manages how data lives on disk |
| **WAL** | Write-Ahead Log — journal of changes for crash recovery |
| **Buffer Pool** | RAM cache where PostgreSQL keeps frequently-used pages |
| **Page** | Fixed-size chunk of data (usually 8KB) |
| **Dirty Page** | Page modified in RAM but not yet saved to disk |
| **Background Writer** | PostgreSQL process that writes dirty pages to disk |
| **Checkpointer** | PostgreSQL process that ensures ALL dirty pages get written |
| **File System** | OS layer that translates files/offsets to disk blocks |
| **Disk Controller** | SSD's internal computer that manages physical storage |
| **FTL** | Flash Translation Layer — SSD's logical-to-physical mapping |
| **Wear Leveling** | SSD technique to spread writes and extend lifespan |

---

## Mental Model Summary

**Think of it like writing a book:**

1. **WAL** = Your quick handwritten notes (fast, rough, but captured)
2. **Buffer Pool** = Your working draft on your laptop screen (fast to edit)
3. **Background Writer** = Periodically hitting "save" to the actual file
4. **Data Files** = The saved .docx file on disk
5. **File System** = Your laptop figuring out where on the SSD to put it
6. **SSD Controller** = The SSD internally organizing its storage efficiently
7. **Flash Memory** = The actual physical storage medium

Each layer has a job. Each layer talks to the one below it. That's how your `INSERT` becomes trapped electrons.

---

## Key Takeaways

1. **Writes go to WAL immediately** (for crash safety), then buffer pool (for speed), then data files later (batched by background writer)

2. **Double-write is intentional** — trading disk space for speed and safety

3. **Buffer pool exists because RAM is 1000x faster than disk**

4. **"Dirty" just means "changed but not saved yet"**

5. **Background writer is part of PostgreSQL**, not a separate program

6. **Every layer hides complexity from the layer above** — that's the whole point of abstraction

7. **Your data eventually becomes electrons in silicon** — that's what storage actually is