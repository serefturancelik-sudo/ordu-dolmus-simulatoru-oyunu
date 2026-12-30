import requests,re,concurrent.futures as cf,json
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=16))
def ls(p):
    r=S.get(B,params={'list-type':'2','delimiter':'/','prefix':p},timeout=30).text
    return re.findall(r'<Prefix>([^<]*L2A/)</Prefix>',r)
ps=[f'sentinel-s2-l2a-cogs/37/T/DF/{y}/{m}/' for y in (2024,2025,2026) for m in (5,6,7,8,9,10)]
with cf.ThreadPoolExecutor(12) as ex: sc=[x for l in ex.map(ls,ps) for x in l]
def meta(p):
    i=p.rstrip('/').split('/')[-1]
    try:
        j=S.get(B+p+i+'.json',timeout=30).json(); q=j['properties']
        return q.get('eo:cloud_cover',99),q.get('s2:nodata_pixel_percentage',q.get('sentinel:data_coverage')),p
    except Exception as e: return 100,0,p
with cf.ThreadPoolExecutor(14) as ex: r=sorted(ex.map(meta,sc))
print(len(sc)); [print(x) for x in r[:22]]
