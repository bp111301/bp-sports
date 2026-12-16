"""One read-only matchup view shared by all five sport boards."""
import math
import pandas as pd
import streamlit as st
from game_center_ui import score_html,confidence_html,context,esc
from matchup_preview_ui import render_preview,matchup_context
from preview_data import stamp,game_id

LABELS={'NFL':'NFL V4','CFB':'CFB V1','NHL':'NHL reference','NBA':'NBA V1','CBB':'CBB V1 candidate'}

def detail_payload(sport,row,model_label=None,settled=None):
    r=dict(row)
    if sport=='NFL':
        from nfl_availability_ui import project_row
        r=project_row(r)
    source=dict(r.get('details') or r)
    home=str(r.get('home',r.get('home_team')));away=str(r.get('away',r.get('away_team')))
    if sport=='NFL':
        pick=str(source.get('v4_pick',home if float(r.get('p',.5))>=.5 else away))
        prob=float(source.get('v4_adjusted_confidence',max(float(r.get('p',.5)),1-float(r.get('p',.5)))))
        p=prob if pick==home else 1-prob
    else:p=float(r.get('p',r.get('home_win_prob')));pick=home if p>=.5 else away;prob=max(p,1-p)
    if not math.isfinite(p) or not 0<=p<=1:raise ValueError('Invalid saved probability')
    capture=r.get('created',source.get('snapshot_created_utc',source.get('created_at_utc',source.get('captured_at_utc'))))
    start=r.get('start',r.get('schedule_kickoff_utc',r.get('kickoff_utc',r.get('start_time_utc'))))
    if pd.isna(stamp(start)):start=source.get('kickoff_utc',source.get('start_time_utc'))
    done=bool(r.get('settled',r.get('_settled',r.get('status')=='settled' or r.get('settlement_status') in ('final','tie')))) if settled is None else bool(settled)
    result='Pending · excluded from record'
    if done:
        correct=r.get('correct');y=r.get('y',r.get('actual_home_win'))
        if pd.notna(correct):result='Win' if float(correct)==1 else 'Loss'
        elif y in (0,1):result='Win' if (p>=.5)==int(y) else 'Loss'
        elif sport=='NFL':
            h,a=pd.to_numeric(r.get('actual_home_score'),errors='coerce'),pd.to_numeric(r.get('actual_away_score'),errors='coerce')
            if pd.notna(h) and pd.notna(a):result='Tie · excluded from record' if h==a else 'Win' if (pick==home)==(h>a) else 'Loss'
            else:result='Final · grade unavailable'
        else:result='Final · grade unavailable'
    preview={**source,'game_id':r['game_id'],'home_team':home,'away_team':away,'home_win_prob':p,'created_at_utc':capture,'start_time_utc':start}
    if sport=='NFL':preview.update(v4_pick=pick,v4_adjusted_confidence=prob,captured_at_utc=capture)
    if sport=='CFB':preview.update(snapshot_created_utc=capture,kickoff_utc=source.get('kickoff_utc',start))
    if sport=='NBA':
        model_label={'injury':'NBA injury-adjusted','team':'NBA team model','legacy':'NBA V1'}.get(source.get('nba_pick_source'),model_label)
    from dashboard_reliability import assessment, lineage
    if sport=='CFB':
        from coverage_status_ui import load_cfb_coverage,cfb_game_status
        validation=cfb_game_status(load_cfb_coverage(),r['game_id'])
        if validation and validation['state'] in ('unsupported','temporarily_blocked','awaiting_required_data'):
            source['input_validation']=validation
            preview['input_validation']=validation
    reliability=assessment(sport,{**r,'details':source})
    history=lineage({**r,'details':source})
    from dashboard_reliability import score_correction
    correction=score_correction(sport,{**r,'details':source})
    return dict(correction=correction,reliability=reliability,history=history,sport=sport,game_id=game_id(r['game_id']),home=home,away=away,p=p,pick=pick,prob=prob,capture=capture,start=start,settled=done,result=result,label=model_label or LABELS[sport],preview=preview)

def render_details(payload,extras=None,now=None):
    d=payload;sport=d['sport']
    from team_theme_ui import team_color,text_color,accent_color
    away_color=team_color(sport,d['away'],d['preview'].get('away_team_id'))
    home_color=team_color(sport,d['home'],d['preview'].get('home_team_id'))
    accent=accent_color(home_color if d['pick']==d['home'] else away_color)
    separator='vs' if d['preview'].get('neutral_site') else '@'
    st.markdown(f'''<div style="background:linear-gradient(120deg,{away_color}2b,{home_color}2b);border:1px solid #314158;border-left:3px solid {accent};border-radius:12px;padding:13px 15px;margin:0 0 10px">
<h3 style="display:flex;align-items:center;flex-wrap:wrap;gap:9px;font-size:1.15rem;line-height:1.4;margin:0;padding:0">
<span style="background:{away_color};color:{text_color(away_color)};padding:5px 10px;border-radius:8px;overflow-wrap:anywhere">{esc(d['away'])}</span><span style="color:#a5b7d0;font-size:.9rem">{separator}</span><span style="background:{home_color};color:{text_color(home_color)};padding:5px 10px;border-radius:8px;overflow-wrap:anywhere">{esc(d['home'])}</span></h3></div>''',unsafe_allow_html=True)
    st.caption(d['label']+(' · experimental' if sport in ('NHL','CBB') else ' · saved pregame forecast'))
    if d.get('correction'):
        correction=d['correction']
        st.write(f"Final · {d['away']} {correction['away_score']} — {d['home']} {correction['home_score']}")
        st.caption('Official score correction · original settlement and win/loss counts preserved. Correction '+', '.join(correction['correction_ids']))
    else:
        st.markdown(score_html(sport,d['game_id'],d['home'],d['away'],d['settled'],d['start'],now),unsafe_allow_html=True)
    preview_context=matchup_context(sport,d['preview'])
    if sport=='CFB' and d['preview'].get('display_uses_latest_pregame'):
        st.caption('Latest saved pregame forecast · locked at kickoff. Season records retain their original first-saved forecasts.')
    if sport=='NFL':
        from nfl_availability_ui import render_availability
        render_availability(d['game_id'])
        if d['preview'].get('display_uses_latest_pregame'):st.caption('Latest refreshed pregame forecast. The model record continues to use the original first saved snapshot.')
    reliability=d.get('reliability',{'show_probability':True,'label':'Saved model estimate','reasons':[]})
    a,b=st.columns([1,1]);a.metric('Saved pick',d['pick']);b.metric('Saved confidence',f'{d["prob"]*100:.1f}%' if reliability['show_probability'] else reliability['label'])
    if not reliability['show_probability']:
        st.warning(reliability['label']+' · '+'; '.join(reliability['reasons']).replace('_',' ')+'. The raw forecast remains preserved; this estimate has not passed input reliability checks.')
    history=d.get('history',{})
    st.caption(history.get('display_label','Original saved forecast'))
    if history.get('original'):
        original=history['original']
        st.caption(f'Original saved pick: {original["pick"]} · {original["probability"]:.1%} · {original["captured_at_utc"]}. Season records use the original forecast.')
    if d['result']=='Win':st.success('Saved pick result: Win')
    elif d['result']=='Loss':st.error('Saved pick result: Loss')
    else:st.caption('Saved pick result: '+d['result'])
    if sport=='NBA' and d['preview'].get('nba_pick_source')=='injury':
        baseline=float(d['preview']['nba_baseline_probability'])
        team=d['home'] if baseline>=.5 else d['away']
        actual=d['preview'].get('actual_home_win')
        grade=(' · Win' if (baseline>=.5)==actual else ' · Loss') if d['settled'] and actual in (0,1) else ''
        st.caption(f'Original team-model pick · {team} · {max(baseline,1-baseline):.1%}{grade}')
    audit=None
    if sport=='NHL':
        from nhl_ui import audit_note
        audit=audit_note(d['game_id'],d['preview'].get('bundle_sha256'))
    if sport=='CFB':st.caption('Raw model estimate · CFB confidence is not validated.')
    if audit:
        st.warning(audit['message']);st.link_button('View input audit',audit['report_url'])
    st.divider()
    from game_recap_ui import render_recap
    has_recap=render_recap(d,now)
    render_preview(sport,d['preview'],d['label'],context=preview_context,
                   title='Matchup analysis · pregame' if has_recap else 'Matchup analysis',
                   show_probability=reliability['show_probability'])
    if extras and extras.get('goalies'):
        from nhl_ui import goalie_text
        st.markdown('#### Saved goalie reports')
        for side,name in [('away',d['away']),('home',d['home'])]:
            report=extras['goalies'].get(side)
            st.write(name+': '+goalie_text(report))
            if report:st.caption('Captured '+str(report.get('captured_at_utc')))
        st.caption('Goalie reports are separate from the team-model probabilities above.')
    with st.expander('Forecast history'):
        from registry_status_ui import load_registry
        registry=load_registry(sport,'projection')
        records=[row for row in registry.get('games',[]) if str(row.get('game_id'))==str(d['game_id'])]
        if not records:
            st.caption('Durable revision history is unavailable for this game. The original forecast remains in its saved ledger; no closing revision is inferred.')
        for record in records:
            for key,label in [('original','First retained history record'),('current','Current validated record'),('closing','Closing validated record')]:
                event=record.get(key)
                if event:
                    mode=event.get('provenance_mode','unverified')
                    winner=event.get('predicted_winner')
                    name=d['home'] if winner==event.get('home_id') else d['away'] if winner==event.get('away_id') else str(winner)
                    if mode=='reconstructed':label+=' · reconstructed from preserved ledger'
                    elif key=='original':label+=' · observed since registry rollout'
                    st.write(label+': '+name+' · '+str(event.get('prediction_timestamp','time unavailable')))
                    st.caption('Input validation: '+str(event.get('validation_status','unknown'))+' · revision '+str(event.get('event_id','unavailable')))
            st.caption(str(record.get('revision_count',0))+' subsequent records. Historical evaluations continue to use their original cohorts.')
    with st.expander('About this pick & probability'):
        if reliability['show_probability']:
            st.markdown(confidence_html(d['prob'],sport,bool(audit)),unsafe_allow_html=True)
        else:
            st.caption('The frozen raw model estimate is retained for audit and historical evaluation. A trustworthy win probability is unavailable for this input state.')
    capture=stamp(d['capture']);at=capture.tz_convert('America/Chicago').strftime('%b %d, %Y · %-I:%M %p CT') if pd.notna(capture) else 'unavailable'
    st.caption('Prediction saved: '+at+' · Game ID: '+d['game_id']+'. The saved pick and probability stay fixed after game time.')

def open_details(payload,extras=None,now=None):
    # A score-feed update reruns the app. Keep the reader's selection independent
    # of the one-shot card button so that rerun can restore the same analysis.
    st.session_state['bp_active_analysis'] = (payload,extras,now)

def close_details():
    st.session_state.pop('bp_active_analysis',None)

@st.dialog('Game analysis',width='large',dismissible=False)
def _analysis_dialog(payload,extras=None,now=None):
    st.markdown('''<style>.st-key-bp_close_analysis button{
        min-width:44px!important;min-height:44px!important;
        color:#f5f7fb!important;background:#171d27!important;
        border:1px solid #73859e!important;border-radius:0!important}
        .st-key-bp_close_analysis button p{color:#f5f7fb!important}
        </style>''',unsafe_allow_html=True)
    with st.container(horizontal=True,horizontal_alignment='right'):
        if st.button('✕',key='bp_close_analysis',help='Close game analysis',on_click=close_details,width=44):
            st.rerun()
    render_details(payload,extras,now)

def render_active_analysis():
    selection=st.session_state.get('bp_active_analysis')
    if selection is not None:
        _analysis_dialog(*selection)

def details_button(sport,row,key,model_label=None,settled=None,extras=None,now=None):
    home=row.get('home',row.get('home_team'));away=row.get('away',row.get('away_team'))
    if st.button(f'Game details · {away} @ {home}',key=key,width='stretch'):
        open_details(detail_payload(sport,row,model_label,settled),extras,now)

def game_tile(sport,row,key,card,model_label=None,settled=None,extras=None,now=None,on_open=None):
    """One accessible native button covers the visual card."""
    with st.container(key='bp_game_tile_'+key):
        st.markdown(card,unsafe_allow_html=True)
        if on_open is None:
            details_button(sport,row,key,model_label,settled,extras,now)
        else:
            home=row.get('home',row.get('home_team'));away=row.get('away',row.get('away_team'))
            if st.button(f'Game details · {away} @ {home}',key=key,width='stretch'):
                on_open()
