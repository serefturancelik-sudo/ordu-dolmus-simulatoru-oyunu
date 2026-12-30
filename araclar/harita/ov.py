import sys, time, os, concurrent.futures as cf
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.fs as pafs, pyarrow.compute as pc
REL='release/2026-12-16.0'
B='overturemaps-us-west-2'
# Altinordu ilcesi genis kutu
BBOX=(37.66,40.76,38.10,41.10)
proxy=os.environ.get('HTTPS_PROXY')
fs=pafs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=proxy,connect_timeout=30,request_timeout=120)
def files(t):
    s=pafs.FileSelector(f'{B}/{REL}/{t}',recursive=False)
    return [f.path for f in fs.get_file_info(s) if f.path.endswith('.parquet')]
def overlaps(md,rg,idx):
    r=md.row_group(rg)
    st=[r.column(idx[k]).statistics for k in ('bbox.xmin','bbox.xmax','bbox.ymin','bbox.ymax')]
    if any(s is None or not s.has_min_max for s in st): return True
    return st[0].min<=BBOX[2] and st[1].max>=BBOX[0] and st[2].min<=BBOX[3] and st[3].max>=BBOX[1]
def one(path):
    for a in range(5):
        try:
            f=pq.ParquetFile(path,filesystem=fs,pre_buffer=True)
            md=f.metadata
            idx={}
            for i in range(md.num_columns):
                p=md.schema.column(i).path
                if p.startswith('bbox.'): idx[p]=i
            rgs=[i for i in range(md.num_row_groups) if overlaps(md,i,idx)]
            if not rgs: return None
            t=f.read_row_groups(rgs)
            bb=t.column('bbox').combine_chunks()
            g=lambda n: pc.struct_field(bb,n)
            m=pc.and_(pc.and_(pc.less_equal(g('xmin'),BBOX[2]),pc.greater_equal(g('xmax'),BBOX[0])),pc.and_(pc.less_equal(g('ymin'),BBOX[3]),pc.greater_equal(g('ymax'),BBOX[1])))
            t=t.filter(m)
            return t if t.num_rows else None
        except Exception as e:
            err=e; time.sleep(2*(a+1))
    print('FAIL',path,err,flush=True); return None
out=sys.argv[1]
for t in sys.argv[2:]:
    t0=time.time(); fl=files(t)
    with cf.ThreadPoolExecutor(12) as ex: res=[r for r in ex.map(one,fl) if r is not None]
    if not res: print(t,'EMPTY',flush=True); continue
    tb=pa.concat_tables(res,promote_options='default')
    fn=os.path.join(out,t.split('type=')[1]+'.parquet'); pq.write_table(tb,fn)
    print(t,len(fl),'files ->',tb.num_rows,'rows',round(os.path.getsize(fn)/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
