"""Bounded, network-free reuse of verified corpus copies. Candidate, not deployed."""
import argparse, collections, fcntl, gzip, hashlib, json, os
import pathlib, re, sqlite3, stat, tempfile, time

HEX = re.compile(r"[0-9a-f]{64}")
EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac"}
MAX_BYTES = 64 * 1024**2

def require(ok, message):
    if not ok:
        raise ValueError(message)

def regular(path):
    require(path.is_file() and not path.is_symlink() and path.resolve() == path,
            "unsafe or missing regular file")
    return path

def sha256(path):
    with regular(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read_manifest(root, pin):
    path = root / "public-corpus-manifest.jsonl.gz"
    require(HEX.fullmatch(pin) and sha256(path) == pin, "manifest pin mismatch")
    rows = {}; last = ""
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = tuple(json.loads(line))
            require(len(row) == 4, "invalid manifest row")
            a,h,e,n = row
            require(isinstance(a,str) and isinstance(h,str)
                    and HEX.fullmatch(a) and HEX.fullmatch(h) and a > last
                    and e in EXTENSIONS and type(n) is int and 0 < n <= MAX_BYTES,
                    "invalid manifest identity")
            rows[a] = row; last = a
    require(rows, "empty manifest")
    return rows

def file_path(root, row):
    a,h,e,n = row
    return root/"objects"/a[:2]/(a+"-"+h+e)

def verified(path, row):
    return regular(path).stat().st_size == row[3] and sha256(path) == row[1]

def pair_candidates(rows, done, limit):
    require(type(limit) is int and 1 <= limit <= 64, "invalid bounded limit")
    require(all(a in rows and rows[a] == row for a,row in done.items()),
            "receipt is not bound to pinned manifest")
    groups = collections.defaultdict(list)
    for row in done.values():
        groups[(row[1],row[3])].append(row)
    pairs = [(row,groups[(row[1],row[3])][0]) for a,row in rows.items()
             if a not in done and (row[1],row[3]) in groups]
    return pairs[:limit], len(pairs)

def sync_dir(path):
    fd = os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)

def local_copy(root, target_row, source_row):
    target = file_path(root,target_row); source = file_path(root,source_row)
    require(target != source and target_row[1] == source_row[1]
            and target_row[3] == source_row[3], "incompatible reuse")
    require(verified(source,source_row),"source hash/length mismatch")
    parent = target.parent
    require(not (root/"objects").is_symlink() and (root/"objects").is_dir(),
            "unsafe objects directory")
    parent.mkdir(mode=0o700,exist_ok=True)
    require(parent.is_dir() and not parent.is_symlink() and parent.resolve()==parent,
            "unsafe target directory")
    require(not target.is_symlink(),"unsafe target link")
    temp = None
    try:
        if not target.exists():
            digest = hashlib.sha256(); length = 0
            with tempfile.NamedTemporaryFile(dir=parent,prefix=".restore-local-",delete=False) as out:
                temp = pathlib.Path(out.name)
                with os.fdopen(os.open(source,os.O_RDONLY|os.O_NOFOLLOW),"rb") as inp:
                    require(stat.S_ISREG(os.fstat(inp.fileno()).st_mode),"source not regular")
                    for block in iter(lambda:inp.read(65536),b""):
                        length += len(block)
                        require(length <= target_row[3],"source length changed")
                        digest.update(block);out.write(block)
                require(length == target_row[3] and digest.hexdigest()==target_row[1],
                        "copy digest mismatch")
                out.flush();os.fsync(out.fileno())
            os.link(temp,target,follow_symlinks=False)  # atomic, never overwrites
            temp.unlink();temp=None;sync_dir(parent)
        require(verified(target,target_row),"target hash/length mismatch")
        require(not os.path.samefile(source,target),"existing hardlink is not a distinct copy")
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)

def run(root, pin, receipt_pin, limit=64, apply=False):
    root=pathlib.Path(root).absolute()
    require(root.is_dir() and root.resolve()==root,"unsafe root")
    db_path=regular(root/"restore-receipts.sqlite3")
    lock_path=regular(root/"restore.lock")
    fd=os.open(lock_path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        rows=read_manifest(root,pin)
        wal=pathlib.Path(str(db_path)+"-wal")
        require(not wal.is_symlink() and (not wal.exists() or wal.stat().st_size==0),
                "uncheckpointed WAL requires reconciliation")
        require(HEX.fullmatch(receipt_pin) and sha256(db_path)==receipt_pin,"receipt pin mismatch")
        db=sqlite3.connect(db_path if apply else db_path.as_uri()+"?mode=ro",uri=not apply,timeout=5)
        try:
            require(db.execute("pragma quick_check").fetchone()[0]=="ok","receipt DB corrupt")
            done={r[0]:tuple(r) for r in db.execute("select asset,sha256,ext,bytes from recovery")}
            pairs,total=pair_candidates(rows,done,limit)
            summary={"method":"INDEPENDENT_LOCAL_VERIFIED_HASH_REUSE","manifest_sha256":pin,
                     "total_assets":len(rows),"total_expected_bytes":sum(r[3] for r in rows.values()),
                     "eligible_candidates":total,"batch_selected":len(pairs),
                     "batch_verified":0,"batch_failed":0,"batch_bytes":0,"source_network_reads":0}
            if not apply:
                summary.update(status="PLAN_ONLY",verified_assets=len(done),
                               remaining_assets=len(rows)-len(done))
                return summary
            db.execute("pragma journal_mode=WAL");db.execute("pragma synchronous=FULL")
            start=int(time.time()); t=time.monotonic()
            # Prevalidate all selected source bytes before touching any target.
            for source in {s for _,s in pairs}:
                require(verified(file_path(root,source),source),"source hash/length mismatch")
            for target,source in pairs:
                local_copy(root,target,source)
                db.execute("insert into recovery values(?,?,?,?,?)",(*target,int(time.time())))
                db.commit()
                summary["batch_verified"]+=1;summary["batch_bytes"]+=target[3]
            count,size=db.execute("select count(*),coalesce(sum(bytes),0) from recovery").fetchone()
            summary.update(status="LOCAL_REUSE_VERIFIED",verified_assets=count,verified_bytes=size,
                           remaining_assets=len(rows)-count,elapsed_seconds=round(time.monotonic()-t,3),
                           outcomes={"RESTORED_VERIFIED_LOCAL_COPY":summary["batch_verified"]})
            if pairs:
                db.execute("insert into runs(started,completed,count_ok,count_failed,bytes_ok,summary) values(?,?,?,?,?,?)",
                           (start,int(time.time()),summary["batch_verified"],0,summary["batch_bytes"],
                            json.dumps(summary,sort_keys=True)))
                db.commit()
            db.execute("pragma wal_checkpoint(TRUNCATE)")
            require(db.execute("pragma quick_check").fetchone()[0]=="ok","receipt DB corrupt")
        finally: db.close()
        summary["receipt_sha256_after"]=sha256(db_path)
        return summary
    finally: os.close(fd)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",required=True)
    p.add_argument("--manifest-sha256",required=True)
    p.add_argument("--receipt-sha256",required=True)
    p.add_argument("--limit",type=int,default=64)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    print(json.dumps(run(a.root,a.manifest_sha256,a.receipt_sha256,a.limit,a.apply),sort_keys=True))
if __name__=="__main__": main()
