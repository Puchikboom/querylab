"""Reproducible PostgreSQL index comparison on a disposable database."""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess

ROOT=Path(__file__).resolve().parent
QUERY="""SELECT id,created_at,total FROM orders
WHERE customer_id=42 AND status='paid'
AND (created_at,id) < ('2026-01-01 00:00:00+00'::timestamptz,9223372036854775807)
ORDER BY created_at DESC,id DESC LIMIT 20"""

def psql(sql=None, file=None):
    args=["psql","-X","-v","ON_ERROR_STOP=1","-qAt"]
    args+=["-f",str(file)] if file else ["-c",sql]
    return subprocess.run(args,text=True,capture_output=True,check=True).stdout

def summarize(plan):
    root=plan[0]
    nodes=[]
    def visit(node):
        nodes.append({"type":node["Node Type"],"index":node.get("Index Name"),"actualRows":node.get("Actual Rows")})
        for child in node.get("Plans",[]):visit(child)
    visit(root["Plan"])
    return {"executionMs":root["Execution Time"],"planningMs":root["Planning Time"],
            "sharedHitBlocks":root["Plan"].get("Shared Hit Blocks",0),
            "sharedReadBlocks":root["Plan"].get("Shared Read Blocks",0),"nodes":nodes}

def phase(repeats):
    # Warm up once, then keep each measured plan and aggregate actual results.
    sql="EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+QUERY
    psql(sql)
    raw=[json.loads(psql(sql)) for _ in range(repeats)]
    runs=[summarize(plan) for plan in raw]
    return {"medianExecutionMs":statistics.median(r["executionMs"] for r in runs),"runs":runs,"plans":raw}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disposable",action="store_true",help="Acknowledge this creates tables and seeds synthetic data in the selected database")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repeats",type=int,default=5)
    args=parser.parse_args()
    if not args.disposable or not 3<=args.repeats<=20 or not os.environ.get("PGDATABASE"):
        parser.error("Set PGDATABASE, use a new disposable database, and specify --disposable; repeats 3–20")
    if args.output.exists():parser.error("Output already exists")
    # Refuse to modify existing tables. Migration never drops user data.
    if psql("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('customers','orders')").strip()!="0":
        parser.error("Existing customers/orders tables found; use a fresh database")
    for step in ["001_schema.sql","002_seed.sql"]:psql(file=ROOT/"sql"/step)
    before_rows=psql(QUERY)
    before=phase(args.repeats)
    psql(file=ROOT/"sql/003_indexes.sql")
    after_rows=psql(QUERY)
    after=phase(args.repeats)
    if before_rows!=after_rows:raise RuntimeError("Query results changed")
    psql(file=ROOT/"sql/queries.sql")
    report={"postgresVersion":psql("SHOW server_version").strip(),"orders":int(psql("SELECT count(*) FROM orders")),
            "query":QUERY,"equivalentResults":True,"repeats":args.repeats,"before":before,"after":after,
            "note":"Synthetic fixture, warm cache; timings vary by host. No guaranteed speedup."}
    with args.output.open("x",encoding="utf-8") as out:json.dump(report,out,indent=2)
    print(json.dumps({k:report[k] for k in ("orders","equivalentResults","repeats")}))
if __name__=="__main__":main()
