"""Shared scores, preferences and probability guidance for the web UI."""
UI_REVISION="phase1-verified-rollout-20261216-r3"
import html,json
from pathlib import Path
from urllib.request import Request,urlopen
import pandas as pd
import streamlit as st
from game_status import matches,display_state,score
from live_scores import collect_scores
from preview_data import game_id,team,stamp
ROOT=Path(__file__).parent
STATUS_URL='https://raw.githubusercontent.com/bp111301/bp-sports/main/data/game_status.json'

def esc(x):return html.escape(str(x),quote=True)

@st.cache_data(ttl=60,refresh_mode='background',show_spinner=False)
def load_scores():
    try:
        minute=int(pd.Timestamp.now(tz='UTC').timestamp())//60
        with urlopen(Request(STATUS_URL+'?minute='+str(minute),headers={'User-Agent':'BP-Sports-Scores/1.0','Cache-Control':'no-cache'}),timeout=6) as response:archive=json.loads(response.read(4*1024*1024))
    except Exception:
        try:archive=json.loads((ROOT/'data/game_status.json').read_text())
        except (OSError,ValueError):archive={}
    return collect_scores(archive)

def context(sport,gid,home,away,feed=None):
    r=(load_scores() if feed is None else feed).get('games',{}).get(sport+':'+game_id(gid))
    return r if matches(r,sport,home,away) else None

def score_html(sport,gid,home,away,settled=False,start=None,now=None,feed=None):
    r=context(sport,gid,home,away,feed);state=display_state(r,settled,start,now)
    cls='final' if r and r['state']=='final' or settled else 'live' if r and r['state']=='live' else 'scheduled'
    h,a=(score(r.get('home_score')),score(r.get('away_score'))) if r else (None,None)
    value=f'{esc(away)} <b>{a}</b> <span>–</span> <b>{h}</b> {esc(home)}' if h is not None and a is not None else 'Score unavailable' if settled else 'Scores appear when verified'
    detail=r.get('detail','') if r and r['state']=='live' else ''
    if r and r['state']=='scheduled' and pd.notna(stamp(r.get('start_time_utc'))):detail=stamp(r['start_time_utc']).tz_convert('America/Chicago').strftime('%a %b %d · %-I:%M %p CT')
    checked=stamp(r.get('checked_at_utc')) if r else pd.NaT
    stale=pd.notna(checked) and (stamp(now) if now is not None else pd.Timestamp.now(tz='UTC'))-checked>pd.Timedelta(minutes=30) and r['state']!='final'
    age=' · update delayed' if stale else ''
    source=f'<a href="{esc(r["source_url"])}" target="_blank" rel="noopener noreferrer">Source</a>' if r else ''
    at=checked.tz_convert('America/Chicago').strftime('%b %d, %-I:%M %p CT') if pd.notna(checked) else 'not available'
    return f'<div class="bp-score"><div class="bp-score-top"><span class="bp-game-state {cls}">{esc(state+age)}</span><span>{esc(detail)}</span></div><div class="bp-score-value">{value}</div><div class="bp-score-source">Score check: {esc(at)} {source}</div></div>'

def confidence_html(prob,sport,audit=False):
    p=float(prob);opponent=(1-p)*100
    if audit:note='Input concern: missing power-play feature. Treat this estimate cautiously; see the audit.'
    elif sport=='CFB':note=('Unusually high raw estimate' if p>=.9 else 'Raw model estimate')+' · confidence is not validated. Compare estimates with actual results in Model record.'
    elif p>=.9:note='Unusually high estimate · limited prospective evidence at this confidence level.'
    elif sport=='NHL':note='Experimental estimate · NHL models have not passed the release gate.'
    else:note='Saved model estimate · performance is tracked against actual results.'
    return f'<div class="bp-confidence {"concern" if audit or p>=.9 else ""}"><b>Opponent chance: {opponent:.1f}%</b><span>{esc(note)}</span></div>'

def favorite_key(sport,name):return sport+':'+team(sport,name)

def favorites_mask(frame,sport,home='home_team',away='away_team',selected=None):
    chosen=set(st.session_state.get('bp_favorites',[]) if selected is None else selected)
    return frame.apply(lambda r:favorite_key(sport or r['sport'],r[home]) in chosen or favorite_key(sport or r['sport'],r[away]) in chosen,axis=1).astype(bool)

def filter_favorites(frame,sport,key,home='home_team',away='away_team'):
    only=st.toggle('My teams only',key=key)
    if not only:return frame
    if not st.session_state.get('bp_favorites'):st.info('Choose favorites in My teams to use this filter.')
    return frame[favorites_mask(frame,sport,home,away)]

def save_favorites():
    picks=st.session_state.get('bp_favorites',[])
    if picks:st.query_params['teams']='|'.join(picks)
    elif 'teams' in st.query_params:del st.query_params['teams']


def menu_route(page, sport=None):
    from navigation_ui import request_top
    st.session_state['bp_page']=page
    if sport is not None:st.session_state['bp_sport']=sport
    request_top()


def board_route():
    from navigation_ui import request_top
    st.session_state['bp_page']='Board'
    request_top()


def render_information(page):
    st.button('← Back to games',key='bp_back_to_board',on_click=board_route)
    if page in ('Season records','Results','Confidence','Research'):
        import overview_ui
        overview_ui.render_overview(section=page)
        return
    if page=='Weekly results':
        import overview_ui
        overview_ui.render_weekly_results()
        return
    if page=='About B.P. Sports':
        st.title('Sports, with a clearer picture.')
        st.caption('App release · dashboard-latest-cfb-pregame-20261204')
        st.write('B.P. Sports brings NFL, college football, NHL, NBA and college basketball into one sports desk. Follow your teams, read the game story, and track each saved pick against the result.')
        st.subheader('Built on evidence')
        st.write('We publish probabilities before games and preserve those snapshots. Confirmed results build the live record. A model’s historical testing is shown separately so you can see the difference between development results and real prospective performance.')
        st.subheader('Independent by design')
        st.write('Every sport keeps its own record. Research models are clearly labeled and tracked separately, so experimental picks stay distinct from established model records.')
        st.info('A probability is an estimate, never a guarantee. Even a strong favorite can lose.')
        return
    st.title('Our models & data')
    st.write('Each sport has its own model. Inputs use information available before the game; future scores do not belong in a pregame forecast.')
    models=[
        ('NFL · Frozen V4','NFL play-by-play and schedules from nflverse.','Team efficiency, opponent strength, Elo, recent form, rest and quarterback quality or changes. EPA measures how much a play improves a team’s expected scoring position. Explosive plays, turnovers and early-down efficiency can adjust confidence without flipping the core winner.','Starter inputs can be refreshed before kickoff. This is a new timestamped forecast, not a change to the frozen model weights.','main/model/v4/BP_V4_FROZEN_SPEC.md'),
        ('CFB · Frozen V1','College football matchup data built from cfbfastR, plus team context such as talent and returning production.','A 25% context and 75% dynamic-prior ensemble combines efficiency, Elo, home field, conference context, talent and coaching continuity. A seven-week transition gradually shifts emphasis from last season to this season.','CFB V1 excludes quarterback features. Frozen Candidate B is a separate challenger collecting results; it has not replaced V1.','main/model/cfb/v1/CFB_V1_FROZEN_SPEC.md'),
        ('NHL · Prospective research','Prior NHL results and team statistics; separately archived pregame goalie reports.','The watchlist compares a reference control, recency weighting and a regulation-probability blend. Team inputs include Elo, scoring, recent results, rest and statistics shifted to exclude the current game.','The original NHL V1 failed its release gate. Watchlist models and the confirmed-goalie paired experiment remain research; goalie experiments do not automatically change the board’s team-only picks.','nhl-v1-research/research/nhl/v2/HANDOFF.md'),
        ('NBA · Pregame injuries','Historical NBA box scores and schedules, plus verified pregame NBA injury reports.','Fourteen prior-game features cover Elo, home context, offense and defense, pace, effective shooting, turnovers, offensive rebounding, free throws, recent form, rest and back-to-backs.','Regular-season forecasts use a pregame injury adjustment when a verified report and sufficient player history are available. The original team forecast is the fallback.','nba-v1-research/research/nba/HANDOFF.md')]
    for title,source,inputs,limits,path in models:
        with st.expander(title):
            st.markdown('**Data**')
            st.write(source)
            st.markdown('**What goes into the prediction**')
            st.write(inputs)
            st.markdown('**Current status & limits**')
            st.write(limits)
            st.link_button('Read the model report','https://github.com/bp111301/bp-sports/blob/'+path)
    with st.expander('CBB · Research candidate'):
        st.write('Men’s Division I regular-season schedules and team box scores from the SportsDataverse ESPN data archive. Inputs include Elo, venue, prior-game offense and defense, shooting, turnovers, rebounding, free throws, pace, rest and experience.')
        st.write('The candidate passed its locked historical gate and is gathering prospective evidence. Early forecasts use prior-season team history with no current roster, transfer or injury inputs. Schedule coverage is incomplete; unconfirmed times and unknown eligibility are excluded. Historical testing stays separate from the prospective record.')
        st.link_button('Read the CBB research report','https://github.com/bp111301/bp-sports/blob/cbb-v1-research/research/cbb/HANDOFF.md')
    st.subheader('How we keep score')
    st.write('Frozen means the algorithm and weights stay fixed while we collect new results. Pregame information can update, but saved forecasts stay preserved. Any future model change receives its own version and evaluation.')
    st.write('Accuracy measures correct winners. Brier score and log loss measure probability quality: lower is better. Pending games do not count as wins or losses. Betting-market prices do not choose our winners.')

@st.cache_data(ttl=3600,show_spinner=False)
def college_favorites():
    """Small navigation catalog, independent of live forecast downloads."""
    try:
        catalog=json.loads((ROOT/'data/team_catalog.json').read_text())
    except (OSError,ValueError):return {}
    return {favorite_key(sport,name):sport+' · '+name for sport in ('CFB','CBB') for name in catalog.get(sport,[])}

def render_preferences(nfl):
    from nhl_ui import TEAMS as hockey
    from nba_ui import TEAMS as basketball
    options={favorite_key('NFL',k):'NFL · '+v+' ('+k+')' for k,v in nfl.items()}
    options.update({favorite_key('NHL',k):'NHL · '+v+' ('+k+')' for k,v in hockey.items()})
    options.update({favorite_key('NBA',k):'NBA · '+v+' ('+team('NBA',k)+')' for k,v in basketball.items()})
    options.update(college_favorites())
    if 'bp_favorites' not in st.session_state:st.session_state['bp_favorites']=[k for k in st.query_params.get('teams','').split('|') if k in options]
    with st.popover('My teams',use_container_width=True):
        st.multiselect('Choose favorite teams',sorted(options,key=options.get),format_func=options.get,key='bp_favorites',on_change=save_favorites)
        st.caption('Your teams are saved in this page’s link. Bookmark it to keep your selection. Use My teams only on any board; records still include all tracked picks.')
    st.markdown('''<style>
[data-testid="stPopoverBody"]{max-height:75vh;max-height:75dvh;overflow-y:auto;max-width:calc(100vw - 24px)}
.bp-score{background:#0b1420;border:1px solid #2a394c;border-radius:12px;padding:12px 14px;margin:12px 0}.bp-score-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:.7rem;color:#abbdd1}.bp-game-state{display:inline-block;font-weight:850;border-radius:30px;padding:4px 9px;background:#1d2c40;color:#bed6fa}.bp-game-state.live{background:#123e2d;color:#88f0bc}.bp-game-state.final{background:#25354d;color:#d4e3fb}.bp-score-value{font-size:1rem;color:#eef5ff;margin-top:8px;overflow-wrap:anywhere}.bp-score-value b{font-size:1.3rem}.bp-score-value span{color:#91a6c3}.bp-score-source{font-size:.65rem;color:#9bb0ca;margin-top:5px}.bp-score-source a{margin-left:8px;color:#93c1ff}.bp-confidence{display:flex;flex-direction:column;gap:4px;font-size:.72rem;color:#aabbd0;margin:10px 0 0;line-height:1.45}.bp-confidence b{font-weight:650;color:#c7d9ef}.bp-confidence.concern{border-left:3px solid #e4bc62;padding-left:10px;color:#ecd29c}
@media(max-width:640px){.st-key-bp_sport [role="radiogroup"]{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto;gap:4px;padding-bottom:4px}.st-key-bp_sport label{flex:0 0 auto!important;width:max-content!important;min-width:max-content!important;min-height:44px;padding:8px!important}.card-top{align-items:flex-start;gap:6px}.game-meta{letter-spacing:.03em;line-height:1.5}.team-box{gap:6px}.team-name{overflow-wrap:anywhere}.prob{white-space:nowrap}.model-strip{grid-template-columns:1fr!important}.model-cell{display:flex;justify-content:space-between;align-items:center;gap:10px}.model-cell .m,.model-cell .v{margin:0}.nhl-goalies{grid-template-columns:1fr!important}.nhl-goalies div:last-child{text-align:left!important}.bp-score{padding:10px}.bp-score-top{flex-wrap:wrap}.bp-score-value{font-size:.88rem}.bp-confidence{font-size:.73rem}.spotlight{grid-template-columns:1fr!important;gap:12px}.spot-prob{text-align:left}.hero-copy{line-height:1.6}.st-key-open_NFL button,.st-key-open_CFB button,.st-key-open_NHL button,.st-key-open_NBA button{min-height:44px} [data-testid="stTabs"] [role="tab"]{min-height:44px} [data-testid="stExpander"] summary{min-height:44px}}
.st-key-bp_sport [role="radiogroup"]{flex-wrap:nowrap!important;overflow-x:auto;max-width:100%;padding-bottom:4px}
.st-key-bp_sport [data-testid="stRadioOption"]{flex:0 0 auto!important;width:max-content!important;min-width:max-content!important;white-space:nowrap!important;min-height:44px}
.st-key-bp_sport [data-testid="stRadioOption"]>div{flex:0 0 auto!important;width:auto!important;min-width:max-content!important}
.st-key-bp_sport [data-testid="stRadioOption"]>div>div:first-child:not([data-testid="stMarkdownContainer"]){display:none}
.st-key-bp_sport [data-testid="stMarkdownContainer"],.st-key-bp_sport label p{white-space:nowrap!important;word-break:normal!important;overflow-wrap:normal!important;width:auto!important;max-width:none!important}
.st-key-bp_toolbar [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:8px!important}
.st-key-bp_toolbar [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important;width:calc(50% - 4px)!important}
.st-key-bp_toolbar button{min-height:44px;white-space:nowrap}
.st-key-bp_toolbar [data-testid="stCaptionContainer"] p{font-size:.7rem;line-height:1.35}
</style>''',unsafe_allow_html=True)

def score_freshness(feed,now=None):
    now=stamp(now) if now is not None else pd.Timestamp.now(tz='UTC')
    when=stamp(feed.get('updated_at_utc'))
    if pd.isna(when) or when>now:return 'Score check time unavailable','unknown',''
    minutes=int((now-when).total_seconds()//60)
    age='just now' if minutes==0 else f'{minutes} minute'+('' if minutes==1 else 's')+' ago' if minutes<60 else f'{minutes//60} hour'+('' if minutes//60==1 else 's')+f' {minutes%60} min ago'
    state='delayed' if minutes>30 else 'partial' if feed.get('errors') else 'current'
    return 'Scores checked '+age,state,when.tz_convert('America/Chicago').strftime('%b %-d · %-I:%M %p CT')

@st.fragment(run_every='5s')
def render_score_refresh():
    feed=load_scores();stamp_value=feed.get('updated_at_utc');old=st.session_state.get('bp_score_version')
    # Keep the reader's scroll position stable. Polling may continue, but defer
    # the full board repaint until X closes the analysis. Do not consume the
    # new version here: the first poll after closing must still repaint.
    reading=st.session_state.get('bp_active_analysis') is not None
    if not reading:st.session_state['bp_score_version']=stamp_value
    if old and stamp_value and old!=stamp_value and not reading:
        # Keep the fresh 60-second score cache across the full app rerun.
        # Clearing it here would refetch and change the timestamp indefinitely.
        st.rerun()
    label,state,at=score_freshness(feed)
    badge={'delayed':'Scores delayed','partial':'Some sources unavailable','unknown':'Check unavailable','current':''}[state]
    color='#efc678' if state!='current' else '#a9b9ce'
    status=f'<span style="display:inline-block;padding:3px 8px;border:1px solid #755f36;border-radius:20px;color:#efc678;font-size:.7rem">{esc(badge)}</span>' if badge else ''
    st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;color:{color};font-size:.78rem;margin:4px 0" title="{esc(at)}">{esc(label)} {status}</div>',unsafe_allow_html=True)


@st.dialog('Menu',width='small')
def open_navigation():
    with st.container(key='bp_drawer_content'):
        st.caption('B.P. SPORTS')
        pages=[('Games','sports'),('Season records','leaderboard'),('Results','scoreboard'),('Confidence','analytics'),('Research','science')]
        for page,icon in pages:
            destination='Board' if page=='Games' else page
            if st.button(page,key='bp_drawer_'+page.lower().replace(' ','_'),icon=':material/'+icon+':',on_click=menu_route,args=(destination,),type='primary' if st.session_state.get('bp_page','Board')==destination else 'secondary',width='stretch'):
                st.rerun()
        st.divider()
        st.caption('ABOUT & HELP')
        for page in ('About B.P. Sports','Our models & data'):
            if st.button(page,key='bp_drawer_'+('about' if page.startswith('About') else 'models'),on_click=menu_route,args=(page,),width='stretch'):
                st.rerun()
        with st.expander('Understanding predictions'):
            st.write('70% is the model’s estimated chance of winning: the opponent still has 30%. A single game can go either way. Confidence compares saved probabilities with actual wins across many graded games. Research models are tracked separately.')
        with st.expander('Score updates'):
            st.caption('Scores update automatically. This page checks about every minute while open. The source score feed is scheduled every 5 minutes; source or workflow delays can take longer. Confirmed finals may await grading. Forecasts and matchup stories follow their own refresh schedules.')


def render_header():
    day=pd.Timestamp.now(tz='UTC').tz_convert('America/Chicago').strftime('%a, %b %-d')
    with st.container(key='bp_header'):
        menu,brand=st.columns([1,6],gap='small',vertical_alignment='center')
        with menu:
            if st.button('Open menu',icon=':material/menu:',key='bp_open_menu',help='Open navigation menu',width='stretch'):
                open_navigation()
        with brand:
            st.markdown(f'<div class="bp-nav"><div class="bp-logo"><div class="bp-mark">BP</div><div><div class="bp-wordmark">B.P. <span>SPORTS</span></div><div class="bp-kicker">PICKS. SCORES. STORIES.</div></div></div><div class="bp-edition">{esc(day)}<span>Central time</span></div></div>',unsafe_allow_html=True)


def render_host_chrome():
    # Same-origin Community Cloud wrapper. Only its two floating badges are hidden.
    # Keep this optional so embedding the app elsewhere still works normally.
    st.html('''<script>(() => {
      try {
        const host = window.parent.document;
        if (!host.getElementById('bp-host-chrome')) {
          const style = host.createElement('style');
          style.id = 'bp-host-chrome';
          style.textContent = '[data-testid="manage-app-button"], a[href="https://streamlit.io/cloud"], a:has(>img[data-testid="appCreatorAvatar"]){display:none!important}';
          host.head.appendChild(style);
        }
      } catch (_) {}
    })();</script>''',unsafe_allow_javascript=True)
