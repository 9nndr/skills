"""Local setup routine: verify dependencies, validate the skill registry, and
seed the knowledge base if missing.

Run after cloning/installing:

    python -m scripts.setup            # check env, registry, knowledge base
    python -m scripts.setup --seed      # also seed the knowledge base
"""

from __future__ import annotations

import argparse
import importlib
import logging
import sys

logger = logging.getLogger("setup")

REQUIRED_PACKAGES = {
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
    "sklearn": "scikit-learn",
    "matplotlib": "matplotlib",
    "jsonschema": "jsonschema",
}
OPTIONAL_PACKAGES = {"feedparser": "feedparser", "crawl4ai": "crawl4ai"}


def check_packages(packages: dict[str, str], optional: bool = False) -> list[str]:
    missing: list[str] = []
    for import_name, dist in packages.items():
        try:
            importlib.import_module(import_name)
            logger.info("OK   %s (%s)", import_name, dist)
        except Exception as exc:  # noqa: BLE001
            level = "WARN" if optional else "MISSING"
            logger.warning("%s %s (%s): %s", level, import_name, dist, exc)
            if not optional:
                missing.append(dist)
    return missing


def validate_registry() -> bool:
    try:
        from config.skill_registry import get_registry

        reg = get_registry()
        order = reg.execution_order("comprehensive-data-analysis")
        logger.info(
            "OK   skill registry: %d skills, execution order length %d", len(reg), len(order)
        )
        return True
    except Exception as exc:  # noqa: BLE001
        logger.error("FAIL skill registry: %s", exc)
        return False


def check_knowledge_base(seed: bool) -> bool:
    from config import get_settings

    settings = get_settings()
    exists = settings.knowledge_path.exists()
    if exists:
        logger.info("OK   knowledge base present: %s", settings.knowledge_path)
        if seed:
            logger.info(
                "Seed requested but knowledge base already exists; "
                "skipping (use scripts.seed_knowledge_base to refresh)."
            )
        return True
    if seed:
        from scripts.seed_knowledge_base import main as seed_main

        logger.info("Seeding knowledge base at %s", settings.knowledge_path)
        seed_main(["--seeds-only"])
        return settings.knowledge_path.exists()
    logger.warning(
        "WARN knowledge base missing: %s (run with --seed to create it)", settings.knowledge_path
    )
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local setup for the EDA skill.")
    parser.add_argument("--seed", action="store_true", help="Seed the knowledge base if missing.")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    ok = True
    missing = check_packages(REQUIRED_PACKAGES)
    if missing:
        ok = False
        logger.error("Install required packages: pip install %s", " ".join(missing))
    check_packages(OPTIONAL_PACKAGES, optional=True)
    if not validate_registry():
        ok = False
    check_knowledge_base(args.seed)

    logger.info("Setup %s", "complete" if ok else "complete with warnings (see above)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
