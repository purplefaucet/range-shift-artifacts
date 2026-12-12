import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa, os, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
out=sys.argv[1]
s3=fs.S3FileSystem(anonymous=True, region='us-east-1', **({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}))
infos=s3.get_file_info(fs.FileSelector('gbif-open-data-us-east-1/occurrence/2026-12-01/occurrence.parquet'))
cols=['order','countrycode','family','species','taxonrank','decimallatitude','decimallongitude','coordinateuncertaintyinmeters','year','basisofrecord','datasetkey','occurrencestatus']
def work(i):
    for a in range(4):
        try:
            t=pq.read_table(i.path, filesystem=s3, columns=cols)
            m=pc.and_(pc.equal(t['order'],'Orthoptera'), pc.is_in(t['countrycode'], pa.array(['US','CA'])))
            return t.filter(pc.fill_null(m,False)).drop_columns(['order'])
        except Exception as e:
            err=e; time.sleep(5*(a+1))
    print('FAIL',i.path,err,flush=True); return None
parts=[]; t0=time.time(); n=0
with ThreadPoolExecutor(24) as ex:
    for f in as_completed([ex.submit(work,i) for i in infos]):
        r=f.result(); n+=1
        if r is not None and r.num_rows: parts.append(r)
        if n%500==0: print(n,len(infos),round(time.time()-t0),flush=True)
tb=pa.concat_tables(parts); pq.write_table(tb,out)
print('DONE rows',tb.num_rows,'secs',round(time.time()-t0),flush=True)
