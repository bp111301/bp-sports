"""Small, read-only operational panels. No forecasts are manufactured here."""
import json
from pathlib import Path
from urllib.request import Request, urlopen
import streamlit as st

SPORTS=('NFL','CFB','NHL','NBA','CBB')
LIMIT=2*1024*1024

@st.cache_data(ttl=120,show_spinner=False)
def load_registry(sport,kind='coverage'):
    if sport not in SPORTS or kind not in ('coverage','projection','health'):raise ValueError('Unknown registry path')
    path=f'data/reliability/{sport.lower()}/{kind}.json'
    source='remote'
    try:
        with urlopen(Request('https://raw.githubusercontent.com/bp111301/bp-sports/main/'+path,headers={'User-Agent':'BP-Sports-Reliability/2.0'}),timeout=4) as response:
            raw=response.read(LIMIT+1)
        if len(raw)>LIMIT:raise ValueError('Registry exceeds limit')
    except Exception:
        source='bundled fallback'
        local=Path(__file__).parent/path
        if not local.exists():return {'games':[],'_source':'unavailable'}
        raw=local.read_bytes()
        if len(raw)>LIMIT:return {'games':[],'_source':'unavailable'}
    try:
        value=json.loads(raw)
        if not isinstance(value,dict):raise ValueError('Invalid registry')
        return {**value,'_source':source}
    except (ValueError,UnicodeError):return {'games':[],'_source':'unavailable'}


def render_status(sport):
    with st.expander('Prediction coverage & reliability'):
        report=load_registry(sport)
        health=load_registry(sport,'health')
        if health.get('state')=='unavailable':st.warning('Coverage source unavailable · '+str(health.get('detail',health.get('reason',''))))
        if report['_source']=='unavailable':
            st.caption('The new coverage registry is unavailable. Saved picks and live scores remain separate; missing coverage has not been verified.')
        else:
            st.caption('Coverage source: '+report['_source']+'. Polling heartbeat is recorded in workflow logs; this registry changes only when durable state changes.')
            games=report.get('games',[])
            counts={}
            for game in games:
                state=game.get('coverage_state','unknown');counts[state]=counts.get(state,0)+1
            st.write(' · '.join(f'{state.replace("_"," ")}: {count}' for state,count in sorted(counts.items())) or 'No independently verified schedule entries available.')
            for game in games:
                if game.get('coverage_state') not in ('prediction_available','graded'):
                    st.write(f"{game.get('away_team','?')} @ {game.get('home_team','?')} · {game.get('coverage_state','unknown').replace('_',' ')}")
                    st.caption(str(game.get('coverage_reason','Reason unavailable'))+' · '+str(game.get('start_time','Time TBD')))
        if sport=='CFB':
            from coverage_status_ui import load_cfb_coverage, unsupported_cfb_games
            coverage=load_cfb_coverage();delivery=coverage.get('_delivery',{})
            if delivery.get('stale'):st.caption('CFB input coverage is stale or unavailable; last successful observation: '+str(delivery.get('checked_at_utc') or 'unknown'))
            for game in unsupported_cfb_games(coverage):
                st.write(f"{game['away_team']} @ {game['home_team']} · Unsupported by current model")
                st.caption(' · '.join(game['reasons'])+' · '+game['start_time_utc'])
        st.caption('Live scores are presentation data. Saved grading and original forecast records are tracked independently.')
