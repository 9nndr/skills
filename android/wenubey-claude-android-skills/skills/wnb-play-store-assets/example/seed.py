#!/usr/bin/env python3
"""Example seed script (Tally, a Room app): replace a debug build's data on the emulator with demo data.

Copy to <project>/.claude/store-assets/seed.py and change PACKAGE, DATABASE and seed() for your schema.

Needs a *debug* build installed and opened once (so Room has created the database) — `run-as` only
works for debuggable apps. Respects ANDROID_SERIAL. The phone's real data is never touched: this is
for an emulator used to take store screenshots.

    python3 seed_tally_demo.py
"""
import os
import subprocess
import sqlite3
import tempfile
import time

PACKAGE = "com.wenubey.tally"
DATABASE = "tally.db"


def adb(*args, **kw):
    return subprocess.run(["adb", *args], check=True, **kw)


def pull(path: str, dest: str) -> bool:
    with open(dest, "wb") as out:
        result = subprocess.run(["adb", "exec-out", "run-as", PACKAGE, "cat", f"databases/{path}"], stdout=out)
    return result.returncode == 0 and os.path.getsize(dest) > 0


def seed(db: sqlite3.Connection) -> None:
    now = int(time.time() * 1000)
    hour, day = 3_600_000, 86_400_000
    db.execute("PRAGMA foreign_keys=ON")
    for table in ("score_entries", "players", "games"):
        db.execute(f"DELETE FROM {table}")

    def game(gid, name, condition, target, rnd, created, finished, players, rounds):
        db.execute(
            "INSERT INTO games(id,name,winCondition,targetScore,currentRound,createdAt,finishedAt) VALUES (?,?,?,?,?,?,?)",
            (gid, name, condition, target, rnd, created, finished),
        )
        ids = []
        for seat, (player, color) in enumerate(players):
            pid = gid * 10 + seat + 1
            ids.append(pid)
            db.execute("INSERT INTO players(id,gameId,name,colorIndex,seat) VALUES (?,?,?,?,?)", (pid, gid, player, color, seat))
        t = created
        for number, row in enumerate(rounds, start=1):
            for pid, points in zip(ids, row):
                if points:
                    t += 60_000
                    db.execute(
                        "INSERT INTO score_entries(gameId,playerId,round,points,createdAt) VALUES (?,?,?,?,?)",
                        (gid, pid, number, points, t),
                    )

    # In progress, current round partly scored.
    game(1, "Rummy night", "HIGHEST", 500, 6, now - 2 * hour, None,
         [("Alex", 0), ("Sam", 5), ("Kim", 3), ("Jordan", 6)],
         [[65, 40, 20, 85], [90, 35, 70, 15], [40, 95, 55, 60], [75, 60, 30, 45], [85, 25, 80, 40], [30, 0, 15, 0]])
    # In progress; finish this one on camera for the confetti shot.
    game(2, "Yahtzee", "HIGHEST", None, 3, now - 5 * hour, None,
         [("Mia", 1), ("Leo", 4), ("Ava", 7)], [[28, 25, 30], [35, 22, 19], [0, 0, 0]])
    # Finished, lowest wins.
    game(3, "Uno", "LOWEST", 200, 7, now - 2 * day, now - 2 * day + 2 * hour,
         [("Noah", 5), ("Emma", 0), ("Lucas", 3)],
         [[12, 30, 8], [25, 6, 40], [0, 22, 18], [31, 9, 27], [14, 40, 5], [9, 18, 33], [20, 45, 12]])
    # Finished, two players.
    game(4, "Scrabble", "HIGHEST", None, 9, now - 5 * day, now - 5 * day + 3 * hour,
         [("Emma", 0), ("Noah", 5)],
         [[24, 31], [18, 22], [42, 15], [27, 33], [19, 26], [35, 20], [22, 28], [30, 17], [16, 21]])
    db.commit()


def main() -> None:
    adb("shell", "am", "force-stop", PACKAGE)
    with tempfile.TemporaryDirectory() as tmp:
        local = os.path.join(tmp, DATABASE)
        if not pull(DATABASE, local):
            raise SystemExit("No database found: install a debug build and open the app once first.")
        # Room keeps recent writes in the WAL; bring it along so sqlite merges it.
        for suffix in ("-wal", "-shm"):
            if not pull(DATABASE + suffix, local + suffix):
                os.remove(local + suffix)

        db = sqlite3.connect(local)
        seed(db)
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        db.execute("PRAGMA journal_mode=DELETE")
        db.close()

        adb("push", local, f"/data/local/tmp/{DATABASE}", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    adb("shell", f"run-as {PACKAGE} sh -c 'rm -f databases/{DATABASE}-wal databases/{DATABASE}-shm; "
                 f"cat /data/local/tmp/{DATABASE} > databases/{DATABASE}'")
    adb("shell", "rm", f"/data/local/tmp/{DATABASE}")
    print("Seeded 4 demo games (2 in progress, 2 finished).")


if __name__ == "__main__":
    main()
