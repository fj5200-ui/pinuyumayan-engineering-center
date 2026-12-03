import fcntl,gzip,hashlib,json,os,pathlib,sqlite3,tempfile,unittest
from local_reuse import run,file_path,sha256,pair_candidates

class Cases(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
        self.root=pathlib.Path(self.t.name).resolve()
        (self.root/"objects").mkdir();(self.root/"restore.lock").touch()
        self.data=b"independent synthetic fixture"; h=hashlib.sha256(self.data).hexdigest()
        self.rows=[(f"{i:064x}",h,".mp3",len(self.data)) for i in (1,2,3)]
        self.manifest=self.root/"public-corpus-manifest.jsonl.gz"
        with gzip.open(self.manifest,"wt") as f:
            for row in self.rows:f.write(json.dumps(row)+"\n")
        self.pin=sha256(self.manifest); self.db=self.root/"restore-receipts.sqlite3"
        self.source=file_path(self.root,self.rows[0]);self.source.parent.mkdir();self.source.write_bytes(self.data)
        with sqlite3.connect(self.db) as c:
            c.execute("create table recovery(asset text primary key,sha256 text,ext text,bytes integer,verified_epoch integer)")
            c.execute("create table runs(id integer primary key,started integer,completed integer,count_ok integer,count_failed integer,bytes_ok integer,summary text)")
            c.execute("insert into recovery values(?,?,?,?,?)",(*self.rows[0],1))
        self.rpin=sha256(self.db)
    def count(self):
        with sqlite3.connect(self.db) as c:return c.execute("select count(*) from recovery").fetchone()[0]
    def call(self,apply=False,limit=64):
        return run(self.root,self.pin,self.rpin,limit,apply)
    def test_plan(self):
        r=self.call();self.assertEqual(r["eligible_candidates"],2);self.assertEqual(self.count(),1)
        self.assertEqual(sha256(self.db),self.rpin)
    def test_copy(self):
        r=self.call(True);self.assertEqual(r["batch_verified"],2);self.assertEqual(self.count(),3)
        self.assertEqual(r["source_network_reads"],0)
        for row in self.rows[1:]:
            p=file_path(self.root,row);self.assertEqual(p.read_bytes(),self.data)
            self.assertFalse(os.path.samefile(self.source,p))
    def test_bound(self):
        self.assertEqual(self.call(True,1)["batch_verified"],1);self.assertEqual(self.count(),2)
    def test_bad_manifest_pin(self):
        with self.assertRaises(ValueError):run(self.root,"0"*64,self.rpin)
    def test_bad_receipt_pin(self):
        with self.assertRaises(ValueError):run(self.root,self.pin,"0"*64)
    def test_source_mismatch(self):
        self.source.write_bytes(b"x"*len(self.data))
        with self.assertRaises(ValueError):self.call(True)
        self.assertEqual(self.count(),1)
    def test_no_overwrite(self):
        p=file_path(self.root,self.rows[1]);p.write_bytes(b"wrong")
        with self.assertRaises(ValueError):self.call(True)
        self.assertEqual(p.read_bytes(),b"wrong");self.assertEqual(self.count(),1)
    def test_link(self):
        p=file_path(self.root,self.rows[1]);p.symlink_to(self.source)
        with self.assertRaises(ValueError):self.call(True)
        self.assertTrue(p.is_symlink());self.assertEqual(self.count(),1)
    def test_hardlink(self):
        p=file_path(self.root,self.rows[1]);os.link(self.source,p)
        with self.assertRaises(ValueError):self.call(True)
        self.assertEqual(self.count(),1)
    def test_lock(self):
        with (self.root/"restore.lock").open("rb") as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError):self.call(True)
    def test_receipt_mismatch(self):
        with sqlite3.connect(self.db) as c:c.execute("update recovery set bytes=1")
        self.rpin=sha256(self.db)
        with self.assertRaises(ValueError):self.call()
    def test_bad_limit(self):
        for n in (0,65,True):
            with self.assertRaises(ValueError):self.call(limit=n)
    def test_after_checkpoint(self):
        r=self.call(True,1);self.rpin=r["receipt_sha256_after"]
        self.assertEqual(self.call(True,1)["verified_assets"],3)
        self.assertEqual(self.count(),3)
    def test_existing_valid(self):
        p=file_path(self.root,self.rows[1]);p.write_bytes(self.data)
        self.assertEqual(self.call(True)["batch_verified"],2)
    def test_bad_receipt_not_in_manifest(self):
        with self.assertRaises(ValueError):pair_candidates({}, {self.rows[0][0]:self.rows[0]},64)
if __name__=="__main__":unittest.main()
