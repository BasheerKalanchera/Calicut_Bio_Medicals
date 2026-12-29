#!/usr/bin/env python3
"""Rename a brand, and optionally one of its models.

No screen can do this. A product's full name is stored ("brand model
category") and the database rebuilds it only when the product's model or SBU
is written, so this script writes the model back to itself on each product of
the brand. Everything else links to the brand by id and needs no change.

Practice run by default: makes the change, prints it, then rolls back.
--apply commits. One transaction: all of it or none of it. Stops, changing
nothing, if the brand isn't found exactly once, the number of products isn't
the one given, or the new name is already in use in that SBU. Take a fresh UAT
backup (scripts/backup_uat.ps1) before an --apply on UAT; this script does
not. UAT: ask Basheer before every run, practice runs included.

Usage (from anywhere; paths are worked out from this file):
  python -I -X utf8 scripts/rename_brand.py --env dev --old ELECTROSCIENCE \
      --new ELECTROGENICS --products 1 --by "Abdul Latheef P" [--apply]
  Add --old-model "..." --new-model "..." to rename one model as well.

Uses ADMIN_DATABASE_URL. The audit log records the person named by --by (an
active Admin). On Dev, Basheer K is an SBU Manager, so name another Admin.
"""
import argparse
import sys
from pathlib import Path

import psycopg2

REPO = Path(__file__).resolve().parent.parent
ENV_FILES = {"uat": REPO / "backend" / ".env.uat", "dev": REPO / "backend" / ".env"}


def load_env(path):
    env = {}
    for line in path.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


class Stop(Exception):
    pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--env", choices=["uat", "dev"], required=True)
    ap.add_argument("--old", required=True, help="brand name now, exactly")
    ap.add_argument("--new", required=True, help="brand name to give it")
    ap.add_argument("--products", type=int, required=True, help="how many products the brand should have")
    ap.add_argument("--old-model", help="model name now, exactly")
    ap.add_argument("--new-model", help="model name to give it")
    ap.add_argument("--by", default="Basheer K", help="active Admin recorded in the audit log (default: Basheer K)")
    ap.add_argument("--apply", action="store_true", help="commit; without it, a practice run that rolls back")
    args = ap.parse_args()
    if bool(args.old_model) != bool(args.new_model):
        ap.error("give both --old-model and --new-model, or neither")
    if args.new != args.new.strip() or not args.new:
        ap.error("--new is empty or has spaces at an end")

    conn = psycopg2.connect(load_env(ENV_FILES[args.env])["ADMIN_DATABASE_URL"])
    conn.autocommit = False
    cur = conn.cursor()
    print(f"Environment: {args.env.upper()}")
    print("MODE:", "APPLY (will commit)" if args.apply else "PRACTICE RUN (will roll back)")
    try:
        # Who the audit log records, set for this transaction only.
        cur.execute("""SELECT up.id::text FROM user_profile up JOIN role r ON r.id = up.role_id
                       WHERE up.display_name = %s AND up.is_active AND r.role_name = 'Admin'""", (args.by,))
        found = cur.fetchall()
        if len(found) != 1:
            raise Stop(f"expected one active Admin named {args.by!r}, found {len(found)}")
        by_id = found[0][0]
        cur.execute("SELECT set_config('app.current_user_id', %s, true)", (by_id,))
        cur.execute("SELECT cabio_app_uid()::text")
        if cur.fetchone()[0] != by_id:
            raise Stop("audit user not set")

        cur.execute("SELECT id::text, sbu_id::text FROM brand WHERE name = %s FOR UPDATE", (args.old,))
        brands = cur.fetchall()
        if len(brands) != 1:
            raise Stop(f"expected one brand named {args.old!r}, found {len(brands)}")
        brand_id, sbu_id = brands[0]
        cur.execute("""SELECT name FROM brand WHERE sbu_id = %s AND id <> %s
                       AND lower(btrim(name)) = lower(%s)""", (sbu_id, brand_id, args.new))
        clash = cur.fetchall()
        if clash:
            raise Stop(f"another brand in the same SBU already has the new name: {clash[0][0]!r}")

        def products():
            cur.execute("SELECT id::text, name, is_active FROM product WHERE brand_id = %s ORDER BY id", (brand_id,))
            return cur.fetchall()

        before = products()
        if len(before) != args.products:
            raise Stop(f"the brand has {len(before)} product(s), expected {args.products}")

        cur.execute("UPDATE brand SET name = %s WHERE id = %s", (args.new, brand_id))
        if cur.rowcount != 1:
            raise Stop(f"brand: changed {cur.rowcount}, expected 1")
        print(f"\nBrand:   {args.old!r} -> {args.new!r}")
        audited = [("brand", brand_id)]

        if args.old_model:
            cur.execute("UPDATE model SET name = %s WHERE brand_id = %s AND name = %s RETURNING id::text",
                        (args.new_model, brand_id, args.old_model))
            models = cur.fetchall()
            if len(models) != 1:
                raise Stop(f"expected one model named {args.old_model!r}, found {len(models)}")
            print(f"Model:   {args.old_model!r} -> {args.new_model!r}")
            audited.append(("model", models[0][0]))

        # Writing model_id back to itself makes the database rebuild the name.
        cur.execute("UPDATE product SET model_id = model_id WHERE brand_id = %s", (brand_id,))
        after = products()
        if [r[0] for r in after] != [r[0] for r in before]:
            raise Stop("the brand's products changed during the run")
        for old, new in zip(before, after):
            if not new[1].startswith(args.new + " "):
                raise Stop(f"product name not rebuilt: {new[1]!r}")
            print(f"Product: {old[1]!r} -> {new[1]!r}{'' if new[2] else ' (inactive)'}")
            audited.append(("product", new[0]))

        for tbl, rid in audited:
            cur.execute("""SELECT count(*) FROM audit_log WHERE table_name = %s AND record_id = %s
                           AND action = 'UPDATE' AND changed_by = %s AND changed_at = now()""", (tbl, rid, by_id))
            if cur.fetchone()[0] < 1:
                raise Stop(f"no audit log entry for the {tbl}")
        print(f"Audit log: {len(audited)} record(s), by {args.by}.")

        # For information: Opportunities using these products (names follow by id).
        cur.execute("""SELECT DISTINCT o.name FROM opportunity o
                       JOIN opportunity_item i ON i.opportunity_id = o.id
                       JOIN product p ON p.id = i.product_id
                       WHERE p.brand_id = %s ORDER BY 1""", (brand_id,))
        opps = cur.fetchall()
        print(f"\nOpportunities using the brand (own names not changed): {len(opps)}")
        for (name,) in opps:
            print(f"  {name}")

        if args.apply:
            conn.commit()
            print("\nCOMMITTED.")
        else:
            conn.rollback()
            print("\nPRACTICE RUN: rolled back, nothing changed.")
        return 0
    except Stop as e:
        conn.rollback()
        print(f"STOPPED, nothing changed: {e}")
        return 1
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
