"""Bounded, cached, resumable research fetches with no access-control bypass."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,time
from urllib.parse import urlsplit,urljoin
import requests
from .storage import RawStore

class FetchError(RuntimeError):pass
class AccessBlocked(FetchError):pass
class RateLimited(FetchError):
    def __init__(self,retry_after):self.retry_after=retry_after;super().__init__('provider rate limit; retry after '+str(retry_after))

def now():return datetime.now(timezone.utc).isoformat()

class Fetcher:
    def __init__(self,root,*,session=None,sleep=time.sleep,clock=time.monotonic):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True);self.raw=RawStore(root);self.session=session or requests.Session();self.sleep=sleep;self.clock=clock;self.last={}
    def fetch(self,url,source_id,**policy):
        import fcntl
        key=hashlib.sha256((source_id+'\0'+url).encode()).hexdigest();folder=self.root/'downloads'/key;folder.mkdir(parents=True,exist_ok=True)
        with (folder/'download.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            try:return self._fetch(url,source_id,**policy)
            except Exception as error:
                # Local operational receipt, not a semantic feature transition or Git commit.
                with (folder/'failures.jsonl').open('a') as f:f.write(json.dumps({'source_id':source_id,'acquisition_time':now(),'error_type':type(error).__name__,'reason':str(error)})+'\n')
                raise
    def _fetch(self,url,source_id,*,access_allowed=False,min_interval=1.,max_bytes=25_000_000,refresh=False,timeout=20.,allowed_redirect_hosts=()):
        if not access_allowed:raise AccessBlocked('source policy must allow this research request')
        parsed=urlsplit(url)
        if parsed.scheme!='https' or parsed.username or parsed.password:raise AccessBlocked('HTTPS URL without embedded credentials required')
        if max_bytes<1 or min_interval<0:raise ValueError('invalid acquisition limits')
        key=hashlib.sha256((source_id+'\0'+url).encode()).hexdigest();folder=self.root/'downloads'/key;folder.mkdir(parents=True,exist_ok=True)
        receipt_path=folder/'latest.json';part=folder/'payload.part';state_path=folder/'partial.json'
        previous=json.loads(receipt_path.read_text()) if receipt_path.exists() else None
        if previous and not refresh:
            p=Path(previous['path'])
            if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=previous['sha256']:raise FetchError('cached payload integrity failure')
            return dict(previous,cache_hit=True)
        headers={'User-Agent':'BPSportsResearch/Phase2B','Accept-Encoding':'identity'}
        if previous:
            if previous.get('etag'):headers['If-None-Match']=previous['etag']
            elif previous.get('last_modified'):headers['If-Modified-Since']=previous['last_modified']
        state=json.loads(state_path.read_text()) if state_path.exists() else {}
        offset=part.stat().st_size if part.exists() else 0
        # Resume only against a stable validator; never concatenate unversioned source revisions.
        if offset and state.get('etag') and not str(state['etag']).startswith('W/'):
            headers.update(Range=f'bytes={offset}-',**{'If-Range':state['etag']})
        elif offset:offset=0
        host=parsed.netloc;pause=min_interval-(self.clock()-self.last.get(host,float('-inf')))
        if pause>0:self.sleep(pause)
        self.last[host]=self.clock()
        response=self.session.get(url,headers=headers,timeout=timeout,stream=True,allow_redirects=False)
        try:
            if response.status_code in [401,403]:raise AccessBlocked(f'HTTP{response.status_code}; stop without authentication/bypass')
            if response.status_code==429:raise RateLimited(response.headers.get('Retry-After','unspecified; manual backoff required'))
            if 300<=response.status_code<400 and response.status_code!=304:
                target=urljoin(url,response.headers.get('Location',''));target_host=urlsplit(target).netloc
                if target_host not in allowed_redirect_hosts:raise AccessBlocked('redirect host requires explicit source-policy approval')
                if target==url:raise FetchError('redirect loop')
                return self.fetch(target,source_id,access_allowed=True,min_interval=min_interval,max_bytes=max_bytes,refresh=refresh,timeout=timeout,allowed_redirect_hosts=())
            if response.status_code==304:
                if not previous:raise FetchError('304 without validated prior payload')
                p=Path(previous['path'])
                if hashlib.sha256(p.read_bytes()).hexdigest()!=previous['sha256']:raise FetchError('304 cache corrupt')
                return dict(previous,cache_hit=True,not_modified=True,checked_at=now())
            if response.status_code not in [200,206]:raise FetchError('HTTP'+str(response.status_code))
            if response.headers.get('Content-Encoding','identity').lower() not in ['','identity']:raise FetchError('encoded range bytes unsupported; preserve partial and retry controlled')
            if response.status_code==206:
                expected=f'bytes {offset}-'
                if not offset or not response.headers.get('Content-Range','').startswith(expected):raise FetchError('mismatched range; do not concatenate')
                if response.headers.get('ETag')!=state.get('etag'):raise FetchError('source changed during resume')
            else:offset=0  # Range ignored or validator changed: restart instead of corrupt concatenation.
            length=response.headers.get('Content-Length')
            if length and offset+int(length)>max_bytes:raise FetchError('source exceeds declared byte budget')
            state_path.write_text(json.dumps({'url':url,'etag':response.headers.get('ETag'),'last_modified':response.headers.get('Last-Modified')},sort_keys=True))
            total=offset
            with part.open('ab' if offset else 'wb') as f:
                for chunk in response.iter_content(chunk_size=65536):
                    if not chunk:continue
                    total+=len(chunk)
                    if total>max_bytes:raise FetchError('stream exceeds declared byte budget')
                    f.write(chunk);f.flush()
            if length and total-offset!=int(length):raise FetchError('interrupted body length; partial retained')
            if response.status_code==206:
                suffix=response.headers['Content-Range'].split('/')[-1]
                if suffix.isdigit() and total!=int(suffix):raise FetchError('incomplete resumed representation')
            raw=self.raw.put(part.read_bytes());time_seen=now();receipt=dict(raw,source_id=source_id,source_url=url,first_observed_time=previous['first_observed_time'] if previous and previous['sha256']==raw['sha256'] else time_seen,acquisition_time=time_seen,publication_time=None,http_last_modified=response.headers.get('Last-Modified'),etag=response.headers.get('ETag'),http_status=response.status_code,cache_hit=False,publication_note='HTTP metadata/acquisition is not a historical publication clock')
            # Immutable acquisition receipt; mutable pointer is local cache metadata, never a forecast.
            receipt_name=folder/(hashlib.sha256(json.dumps(receipt,sort_keys=True).encode()).hexdigest()+'.receipt.json')
            with receipt_name.open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2)
            receipt_path.write_text(json.dumps(receipt,sort_keys=True,indent=2));part.unlink();state_path.unlink(missing_ok=True)
            return receipt
        finally:response.close()
