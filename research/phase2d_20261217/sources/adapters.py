"""Source-specific observations, never game-availability or historical-publication inference."""
from datetime import datetime,timezone
from urllib.parse import urlsplit
import hashlib,re,math
from bs4 import BeautifulSoup
from research.phase2c_20261217.capture.collectors import record,espn_events
from research.phase2b_20261216.core.capture import normalize_availability
VERSION='phase2d-sources-v1'

def obs(sport,namespace,entity,feature,value,*,kind='announcement',event_time=None,event_id=None,quality='limited',identity='verified'):
 r=record(sport,f'{namespace}:{entity}',feature,value,event_id=event_id,event_time=event_time,kind=kind,identity=identity,quality=quality,provider_id=entity)
 r.update(source_version=VERSION,transformation_version=VERSION);return r

def aware(value):
 t=datetime.fromisoformat(value.replace('Z','+00:00'))
 if t.utcoffset() is None:raise ValueError('aware source clock required')
 return t

def espn_injuries(sport,payload,observed_at):
 if sport not in ['NBA','NFL']:raise ValueError('unsupported injury sport')
 if payload.get('status')!='success' or not isinstance(payload.get('injuries'),list):raise ValueError('injury schema unavailable')
 now=aware(observed_at);rows=[];seen=set();metadata_time=payload.get('timestamp');clock_quality='unknown'
 if metadata_time:clock_quality='future_provider_timestamp_not_publication' if aware(metadata_time)>now else 'provider_response_timestamp_not_publication'
 league='nba' if sport=='NBA' else 'nfl'
 for group in payload['injuries']:
  team=str(group.get('id',''))
  if not team.isdigit():raise ValueError('missing exact source team identity')
  for injury in group.get('injuries',[]):
   athlete=injury.get('athlete',{});ids=set()
   if str(athlete.get('id','')).isdigit():ids.add(str(athlete['id']))
   for link in athlete.get('links',[]):
    u=urlsplit(link.get('href',''))
    if u.scheme=='https' and u.hostname in ['www.espn.com','espn.com']:
     m=re.match('/'+league+r'/player(?:/[^/]+)?/_/id/(\d+)(?:/|$)',u.path)
     if m:ids.add(m.group(1))
   if len(ids)!=1:raise ValueError('missing or conflicting provider athlete IDs; no name matching')
   player=ids.pop();embedded=str(athlete.get('team',{}).get('id',team))
   if embedded!=team:raise ValueError('injury player/team conflict')
   key=player
   if key in seen:raise ValueError('duplicate injury player/team observation')
   seen.add(key);status=normalize_availability(injury.get('status'))
   rows.append(obs(sport,'espn:player',player,'provider_injury_status',{'provider_team_id':team,'provider_injury_id':str(injury.get('id')) if injury.get('id') is not None else None,'status':status,'source_report_date_label':injury.get('date'),'response_timestamp_label':metadata_time,'source_clock_quality':clock_quality,'position':athlete.get('position',{}).get('abbreviation'),'target_game_availability_verified':False,'scope':'provider current injury listing; no game mapping or official announcement proof'}))
 return rows

def nfl_official_practice(html):
 soup=BeautifulSoup(html,'html.parser');tables=soup.find_all('table');rows=[];seen=set()
 for table in tables:
  headers=[x.get_text(' ',strip=True) for x in table.select('thead th')]
  if headers!=['Player','Position','Injuries','Practice Status','Game Status']:continue
  title=table.find_previous(class_='d3-o-section-sub-title');team_label=title.get_text(' ',strip=True) if title else None
  for tr in table.select('tbody tr'):
   cells=tr.find_all('td',recursive=False)
   if len(cells)!=5:raise ValueError('official NFL injury table schema changed')
   link=cells[0].find('a',href=True);path=link['href'] if link else ''
   if not re.fullmatch(r'/players/[a-z0-9-]+/',path):raise ValueError('missing official player-path identity')
   if path in seen:raise ValueError('duplicate official player path')
   seen.add(path);position=cells[1].get_text(' ',strip=True);game=cells[4].get_text(' ',strip=True)
   rows.append(obs('NFL','nfl:player',path,'official_practice_game_status',{'official_player_path':path,'provider_team_display_label':team_label,'position':position,'reported_injury':cells[2].get_text(' ',strip=True) or None,'practice_participation':cells[3].get_text(' ',strip=True) or None,'game_status':normalize_availability(game or None),'target_game_availability_verified':False,'crosswalk_to_GSIS_or_PFR':None,'scope':'official report-page observation; team/game/date mapping not established'}))
 if not rows:raise ValueError('official NFL structured injury tables unavailable')
 return rows

def college_team(sport,payload,requested_id):
 if sport not in ['CFB','CBB']:raise ValueError('unsupported sport')
 team=payload.get('team',{})
 if str(team.get('id'))!=str(requested_id):raise ValueError('team identity mismatch')
 groups=team.get('groups')
 if not isinstance(groups,dict) or not str(groups.get('id','')).isdigit():raise ValueError('current affiliation unavailable')
 return [obs(sport,'espn:team',str(requested_id),'current_provider_affiliation',{'provider_group_id':str(groups['id']),'provider_parent_group_id':str(groups.get('parent',{}).get('id')) if groups.get('parent',{}).get('id') is not None else None,'provider_is_conference':groups.get('isConference'),'provider_active':team.get('isActive'),'verified_historical_affiliation':False,'verified_venue_classification':'unknown','scope':'current provider affiliation snapshot, not dated historical membership or game roster'})]

def college_statistics(sport,payload,requested_id):
 if sport not in ['CFB','CBB']:raise ValueError('unsupported sport')
 if payload.get('status')!='success' or str(payload.get('team',{}).get('id'))!=str(requested_id):raise ValueError('statistics schema/team identity mismatch')
 season=payload.get('season',{});cats=payload.get('results',{}).get('stats',{}).get('categories')
 if not isinstance(cats,list) or not cats:raise ValueError('statistics categories missing')
 values={};identical_duplicates=0
 for cat in cats:
  name=cat.get('name')
  if not name:raise ValueError('stat category missing')
  for stat in cat.get('stats',[]):
   key=name+':'+str(stat.get('name',''));v=stat.get('value')
   if not stat.get('name'):raise ValueError('missing statistic identity')
   if key in values:
    if values[key]!=v:raise ValueError('conflicting duplicate statistic identity')
    identical_duplicates+=1;continue
   if v is not None and (isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v)):raise ValueError('invalid statistic')
   values[key]=v
 result=obs(sport,'espn:team',str(requested_id),'current_provider_team_statistics',{'provider_season':season,'statistics':values,'verified_opponent_adjustment':False,'identical_duplicate_statistics_collapsed':identical_duplicates,'scope':'current season aggregate snapshot; never backfill historical predictions or treat as pregame as-of history'})
 result['transformation_version']='phase2d-college-statistics-v2'
 return [result]

def nba_official_document(raw,text,url):
 if not raw.startswith(b'%PDF-') or not text.strip():raise ValueError('real PDF/text required')
 if not re.fullmatch(r'https://ak-static\.cms\.nba\.com/referee/injury/[A-Za-z0-9_.-]+\.pdf',url):raise ValueError('official injury document URL required')
 h=hashlib.sha256(raw).hexdigest();counts={s:len(re.findall(r'\b'+s+r'\b',text)) for s in ['Out','Questionable','Doubtful','Probable','Available']}
 return [obs('NBA','nba:document',url,'official_injury_document',{'document_sha256':h,'status_token_counts':counts,'source_report_label':text.splitlines()[0].strip(),'player_identity_crosswalk':'unavailable; names are not guessed to IDs','publication_clock_verified':False,'scope':'document availability only; token counts are not unique players or verified availability transitions'})]
