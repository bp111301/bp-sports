"""Short editorial previews grounded in saved probabilities and sourced prior finals."""
import html,json,math,hashlib,re
from pathlib import Path
from urllib.request import Request,urlopen
import pandas as pd
import streamlit as st
from preview_data import game_id
from matchup_analysis import analysis_sections, recent_results, checked_meetings, result_record
PREVIEW_PATH=Path(__file__).parent/'data/matchup_previews.json'
PREVIEW_URL='https://raw.githubusercontent.com/bp111301/bp-sports/main/data/matchup_previews.json'
INDEX_URL=PREVIEW_URL.replace('matchup_previews.json','matchup_previews/index.json')
INDEX_PATH=PREVIEW_PATH.parent/'matchup_previews/index.json'
INDEX_LIMIT=2*1024*1024
GAME_LIMIT=256*1024


def _bounded_json(raw,limit):
    if len(raw)>limit:raise ValueError('Analysis response exceeds declared limit')
    value=json.loads(raw)
    if not isinstance(value,dict):raise ValueError('Invalid analysis object')
    return value


def _remote(url,limit):
    with urlopen(Request(url,headers={'User-Agent':'BP-Sports-Stories/2.0'}),timeout=8) as response:
        return response.read(limit+1)


def _entry(index,key):
    entry=index.get('games',{}).get(key)
    if not entry:raise ValueError('No analysis published for this game')
    digest=entry.get('sha256','')
    if not re.fullmatch('[0-9a-f]{64}',digest):raise ValueError('Invalid analysis digest')
    if entry.get('path')!='games/'+digest+'.json':raise ValueError('Invalid analysis path')
    if not 0<entry.get('bytes',0)<=GAME_LIMIT:raise ValueError('Invalid analysis size')
    return entry


def _checked_game(raw,entry,key):
    if len(raw)!=entry['bytes'] or hashlib.sha256(raw).hexdigest()!=entry['sha256']:
        raise ValueError('Analysis content verification failed')
    value=_bounded_json(raw,GAME_LIMIT)
    if value.get('sport','')+':'+str(value.get('game_id',''))!=key:raise ValueError('Analysis event mismatch')
    return value


def delivery_metadata(context,source,generated=None,reason=None,now=None):
    now=pd.Timestamp.now(tz='UTC') if now is None else pd.to_datetime(now,utc=True)
    observed=pd.to_datetime((context or {}).get('latest_context',context or {}).get('observed_at_utc'),utc=True,errors='coerce')
    start=pd.to_datetime((context or {}).get('start_time_utc'),utc=True,errors='coerce')
    # Frozen pregame analysis is expected after kickoff; don't label old completed games as failed refreshes.
    stale=bool(pd.isna(observed) or observed>now or (pd.notna(start) and now<start and now-observed>pd.Timedelta(hours=2)))
    return dict(source=source,generated_at_utc=generated,observed_at_utc=None if pd.isna(observed) else observed.isoformat(),stale=stale,reason=reason,cache_ttl_seconds=120)


def valid_latest_context(context,sport,r,now=None):
    if not context:return None
    try:
        saved=pd.to_datetime(r.get('snapshot_created_utc',r.get('created_at_utc',r.get('captured_at_utc'))),utc=True)
        cutoff=pd.to_datetime(context['cutoff_utc'],utc=True);start=pd.to_datetime(context['start_time_utc'],utc=True)
        now=pd.Timestamp.now(tz='UTC') if now is None else pd.to_datetime(now,utc=True)
        if context['sport']!=sport or (context['home_team'],context['away_team'])!=(str(r['home_team']),str(r['away_team'])):return None
        if str(context.get('game_id'))!=game_id(r['game_id']) or not saved<=cutoff<start or cutoff>now:return None
        expected=pd.to_datetime(r.get('kickoff_utc',r.get('start_time_utc')),utc=True,errors='coerce')
        if pd.notna(expected) and start!=expected:return None
        return context
    except (ValueError,TypeError,KeyError):return None

@st.cache_data(ttl=120,show_spinner=False)
def load_previews(key=None):
    if key is not None:
        error=None
        try:
            index=_bounded_json(_remote(INDEX_URL,INDEX_LIMIT),INDEX_LIMIT)
            entry=_entry(index,key)
            context=_checked_game(_remote(INDEX_URL.rsplit('/',1)[0]+'/'+entry['path'],GAME_LIMIT),entry,key)
            return {key:{**context,'_ui_delivery':delivery_metadata(context,'remote',index.get('generated_at_utc'))}}
        except Exception as exc:error=type(exc).__name__+': '+str(exc)
        try:
            index=_bounded_json(INDEX_PATH.read_bytes(),INDEX_LIMIT);entry=_entry(index,key)
            context=_checked_game((INDEX_PATH.parent/entry['path']).read_bytes(),entry,key)
            return {key:{**context,'_ui_delivery':delivery_metadata(context,'bundled',index.get('generated_at_utc'),error)}}
        except (OSError,ValueError,TypeError,KeyError):pass
        try:
            # Local-only migration fallback. Never download the legacy full-season feed for a game.
            context=json.loads(PREVIEW_PATH.read_text()).get('games',{}).get(key)
            if context:return {key:{**context,'_ui_delivery':delivery_metadata(context,'bundled legacy',reason=error)}}
        except (OSError,ValueError,TypeError):pass
        return {}
    # Compatibility API only; normal matchup rendering always supplies a key.
    try:
        with urlopen(Request(PREVIEW_URL,headers={'User-Agent':'BP-Sports-Stories/1.0'}),timeout=8) as response:
            raw=response.read(16*1024*1024+1)
        if len(raw)>16*1024*1024:raise ValueError('Story feed too large')
        return json.loads(raw).get('games',{})
    except Exception:pass
    try:return json.loads(PREVIEW_PATH.read_text()).get('games',{})
    except (OSError,ValueError):return {}

def valid_context(context,sport,r):
    if not context:return None
    try:
        saved=pd.to_datetime(r.get('snapshot_created_utc',r.get('created_at_utc',r.get('captured_at_utc'))),utc=True)
        captured=pd.to_datetime(context['cutoff_utc'],utc=True);start=pd.to_datetime(context['start_time_utc'],utc=True)
        if context['sport']!=sport or (context['home_team'],context['away_team'])!=(str(r['home_team']),str(r['away_team'])) or not captured<=saved<start:return None
        if context.get('game_id') is not None and r.get('game_id') is not None and str(context['game_id'])!=game_id(r['game_id']):return None
        expected=pd.to_datetime(r.get('kickoff_utc',r.get('start_time_utc')),utc=True,errors='coerce')
        if pd.notna(expected) and start!=expected:return None
        return context
    except (ValueError,TypeError,KeyError):return None

def form_paragraph(name,p,sport):
    if not p or not p['games']:return f'{name} has no earlier-date regular-season finals in this preview’s source window. There is not yet a recent-results sample to summarize.'
    unit='goals' if sport=='NHL' else 'points'
    record=f"{p['wins']}–{p['losses']}"+(f"–{p['ties']}" if p['ties'] else '')
    opening=f"{name} has won {p['wins']} of its {p['games']} games" if sport=='NHL' else f'{name} enters this matchup {record}'
    last=p['last'];outcome={'W':'win over','L':'loss to','T':'tie with'}[last['outcome']];high=max(last['for'],last['against']);low=min(last['for'],last['against'])
    recent=p.get('recent',[]);form=(' Its last '+str(len(recent))+' results: '+', '.join(recent)+'.') if len(recent)>1 else ''
    return f"{opening} in the regular season. Its latest result was a {high:g}–{low:g} {outcome} {last['opponent']}. Across those games, {name} averaged {p['scored_per_game']:.1f} {unit} scored and {p['allowed_per_game']:.1f} allowed."+form

def synopsis(sport,r,context=None,model_label=None):
    home,away=str(r['home_team']),str(r['away_team'])
    if sport=='NFL':pick=str(r['v4_pick']);prob=float(r['v4_adjusted_confidence']);label='NFL V4'
    else:
        p=float(r['home_win_prob']);pick=home if p>=.5 else away;prob=max(p,1-p);label=model_label or {'CFB':'CFB V1','NHL':'NHL reference','NBA':'NBA V1','CBB':'CBB V1 candidate'}[sport]
    if not math.isfinite(prob) or not .5<=prob<=1:return []
    opponent=away if pick==home else home;venue=context.get('venue') if context else None
    matchup=f'{away} meets {home}' if context and context.get('neutral_site') else f'{away} visits {home}'
    start=r.get('kickoff_utc',r.get('start_time_utc',context.get('start_time_utc') if context else None))
    date=pd.to_datetime(start,utc=True,errors='coerce')
    if pd.isna(date) and context:date=pd.to_datetime(context.get('start_time_utc'),utc=True,errors='coerce')
    when=(' on '+date.tz_convert('America/Chicago').strftime('%A, %b %d, at %I:%M %p CT').replace(' 0',' ')) if pd.notna(date) and str(r.get('kickoff_time_tbd',False)).lower() not in ('true','1','1.0') else ''
    intro=f"{matchup}"+(f" at {venue}" if venue else '')+when+f". The saved {label} forecast favors {pick} at {prob*100:.1f}%, leaving {opponent} a {(1-prob)*100:.1f}% chance according to the model."
    paragraphs=[intro]
    if context:paragraphs.extend(form_paragraph(name,context.get(side),sport) for name,side in [(away,'away_form'),(home,'home_form')])
    else:paragraphs.append('Recent-results context is not available for this saved forecast yet. The probability above comes from the preserved prediction.')
    if context:
        hf,af=context.get('home_form') or {},context.get('away_form') or {}
        if hf.get('games') and af.get('games'):
            unit='goals' if sport=='NHL' else 'points'
            hm=hf['scored_per_game']-hf['allowed_per_game'];am=af['scored_per_game']-af['allowed_per_game']
            paragraphs.append(f"The scoring comparison: {away} carries an average differential of {am:+.1f} {unit} per game, versus {hm:+.1f} for {home}. These are raw season averages across different opponents, not an opponent-adjusted rating or a new prediction.")
    if sport=='NFL':
        notes=[]
        if str(r.get('explosive_extreme')).lower() in ('true','1','1.0'):notes.append('The saved explosive-play matchup reached the model’s extreme-signal threshold.')
        if str(r.get('turnover_risk_flag')).lower() in ('true','1','1.0'):notes.append('The turnover matchup reduced confidence in this pick.')
        if str(r.get('early_down_risk_flag')).lower() in ('true','1','1.0'):notes.append('Early-down efficiency also reduced confidence.')
        takeaway=' '.join(notes) or 'The saved confidence flags show no secondary adjustment to the core forecast.'
    elif sport=='CFB':takeaway='CFB V1 combines efficiency, team strength and college-football context, balancing current-season information with prior-season performance.'
    elif sport=='NHL':takeaway='This frozen research forecast combines team strength, recent results, scoring, rest and team statistics. Starting-goalie reports belong to a separate paired experiment.'
    elif sport=='CBB':takeaway='The CBB candidate uses prior-season team efficiency, shooting, rebounding, rest and home-court context. Current rosters, transfers and injuries are not included.'
    else:takeaway='The NBA team model weighs efficiency, recent form, rest and home court. This pick also uses verified pregame injury data.' if r.get('nba_pick_source')=='injury' else 'The NBA team model weighs efficiency, recent form, rest and home court.'
    if prob<.55:takeaway+=' The probability is close to even, so the model sees only a small edge.'
    elif prob<.65:takeaway+=' The opponent still has a substantial chance to win.'
    else:takeaway+=' A stronger model preference still leaves room for an upset.'
    paragraphs.append(takeaway)
    return paragraphs

def record_text(form,recent=False):
    if not form or not form.get('games'):return '—'
    if recent:
        results=form.get('recent_games') or []
        outcomes=[g['outcome'] for g in results] if results else form.get('recent',[])
        if not outcomes:return '—'
        wins,losses,ties=[outcomes.count(k) for k in ('W','L','T')]
        return f'{wins}–{losses}'+(f'–{ties}' if ties else '')+f' in {len(outcomes)}'
    return f"{form['wins']}–{form['losses']}"+(f"–{form['ties']}" if form.get('ties') else '')


def matchup_story(sport,r,context=None,model_label=None):
    """One sourced narrative, without changing the saved forecast."""
    base=synopsis(sport,r,None,model_label)
    if not base:return []
    if not context:return base[:2]
    return [paragraph for section in analysis_sections(sport,r,context) for paragraph in section['paragraphs']]


def comparison_rows(sport,context):
    away,home=context.get('away_form') or {},context.get('home_form') or {}
    unit='Goals' if sport=='NHL' else 'Points'
    def number(form,key,sign=False):
        value=form.get(key)
        return '—' if value is None else f'{value:+.1f}' if sign else f'{value:.1f}'
    def margin(form):
        return '—' if not form.get('games') else f"{form['scored_per_game']-form['allowed_per_game']:+.1f}"
    def recent_record(form,name):
        games=recent_results(form,sport,name,context)
        return result_record(games)+f' in {len(games)}' if games else '—'
    return [('Results record',record_text(away),record_text(home)),
            (unit+' scored / game',number(away,'scored_per_game'),number(home,'scored_per_game')),
            (unit+' allowed / game',number(away,'allowed_per_game'),number(home,'allowed_per_game')),
            ('Average margin',margin(away),margin(home)),('Recent scored games',recent_record(away,context.get('away_team')),recent_record(home,context.get('home_team')))]


def comparison_html(sport,r,context):
    esc=lambda value:html.escape(str(value),quote=True)
    rows=comparison_rows(sport,context)
    header=f'<div class="story-compare-head" role="row"><span role="columnheader">TEAM COMPARISON</span><b role="columnheader">{esc(r["away_team"])}</b><b role="columnheader">{esc(r["home_team"])}</b></div>'
    return '<div class="story-compare" role="table" aria-label="Team comparison">'+header+''.join(f'<div class="story-compare-row" role="row"><span role="rowheader">{esc(label)}</span><strong role="cell">{esc(away)}</strong><strong role="cell">{esc(home)}</strong></div>' for label,away,home in rows)+'</div>'


_CONTEXT_UNSET=object()

def matchup_context(sport,r):
    key=sport+':'+game_id(r['game_id'])
    saved=load_previews(key).get(key)
    latest=valid_latest_context((saved or {}).get('latest_context'),sport,r)
    chosen=latest or valid_context(saved,sport,r)
    if not chosen:return None
    delivery=(saved or {}).get('_ui_delivery',{})
    if delivery:
        # Recompute against the validated selected context, rather than a rejected latest context
        # or the time a cached response first arrived.
        delivery=delivery_metadata({k:v for k,v in chosen.items() if k!='latest_context'},delivery['source'],delivery.get('generated_at_utc'),delivery.get('reason'))
    return {**chosen,'_ui_context_updated':bool(latest),'_ui_delivery':delivery}

def render_preview(sport,r,model_label=None,context=_CONTEXT_UNSET,title='Matchup analysis',show_probability=True):
    if context is _CONTEXT_UNSET:context=matchup_context(sport,r)
    st.markdown('#### '+title)
    delivery=(context or {}).get('_ui_delivery',{})
    if delivery:
        status='Stale analysis' if delivery.get('stale') else 'Analysis source'
        source=delivery.get('source','unknown')
        refreshed=delivery.get('observed_at_utc') or 'unknown'
        st.caption(f'{status}: {source} · Last successful context refresh: {refreshed} · Cached up to 120 seconds.')
        if delivery.get('reason'):st.caption('Remote analysis unavailable; using saved context. '+delivery['reason'])
    if not context:st.caption('Analysis data unavailable or failed event validation. The preserved pick remains available.')
    if context and context.get('venue'):st.caption(context['venue']+(' · Neutral site' if context.get('neutral_site') else ''))
    if not context:
        if show_probability:
            for paragraph in matchup_story(sport,r,None,model_label):st.write(paragraph)
        else:
            st.write(str(r['away_team'])+' meets '+str(r['home_team'])+'. Sourced recent-results analysis is unavailable for this saved matchup.')
            st.caption('The preserved raw estimate has not passed reliability checks; a trustworthy win probability is unavailable.')
        return
    sections=analysis_sections(sport,r,context)
    comparison_shown=False
    for index,section in enumerate(sections):
        st.markdown('##### '+section['title'])
        for paragraph in section['paragraphs']:st.write(paragraph)
        if index==1:
            st.markdown(comparison_html(sport,r,context),unsafe_allow_html=True)
            comparison_shown=True
    if not comparison_shown:st.markdown(comparison_html(sport,r,context),unsafe_allow_html=True)
    st.caption('Team-result analysis from earlier-date regular-season finals. Averages reflect different opponents; recent samples contain at most five scored games. Full-game scoring benchmarks are descriptive.')
    st.markdown('##### Recent game log')
    for side,name in [('away_form',r['away_team']),('home_form',r['home_team'])]:
        recent=recent_results(context.get(side) or {},sport,name,context)
        with st.expander(str(name)+' · recent games',expanded=False):
            if not recent:st.caption('No earlier verified scored results available.')
            for g in recent:
                date=pd.Timestamp(g['start']).tz_convert('America/Chicago').strftime('%b %-d')
                st.write(f"{date} · {g['outcome']} · {g['for']:g}–{g['against']:g} vs {g['opponent']}")
    if not checked_meetings(sport,r,context):st.caption('No previous meeting was available in the checked source window.')
    cutoff=pd.to_datetime(context['cutoff_utc'],utc=True).tz_convert('America/Chicago').strftime('%b %d, %I:%M %p CT')
    with st.expander('Sources & context'):
        st.caption(f'Results cutoff: {cutoff}. '+('Updated separately from the original prediction. ' if context.get('_ui_context_updated') else '')+'Earlier-date regular-season finals only. This analysis describes team results alongside the saved pick. The saved probability is unchanged.')
        observed=pd.to_datetime(context.get('observed_at_utc'),utc=True,errors='coerce')
        if pd.notna(observed) and observed>=pd.to_datetime(context['start_time_utc'],utc=True):
            st.caption('Historical game context reconstructed from prior results; this is not an original pregame input receipt.')
        for source in context.get('sources',[]):st.link_button(source['name'],source['url'])
