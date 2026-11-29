"""Shared product styling. No model, forecast or data-loading behavior."""
import streamlit as st


def render_product_styles():
    st.markdown('''<style>
.stApp{background:radial-gradient(ellipse at 90% 0,#14243b80,transparent 38%),#080b10}
.block-container{max-width:1180px;padding-top:1.25rem;padding-bottom:4rem}
/* Style and script-only blocks need no space in the content stack. */
[data-testid="stElementContainer"]:has(style):not(:has(h1,h2,h3,table,.bp-mini,.hero)){display:none}
[data-testid="stElementContainer"]:has(>.stHtml script){display:none}
[data-testid="stElementContainer"]:has(#bp-board-top){display:contents}
#bp-board-top{position:absolute;top:0}
.stMainBlockContainer [data-testid="stVerticalBlock"]{gap:12px}
.bp-nav{padding:4px 0 18px;border-bottom:1px solid #253247;margin-bottom:18px}
.bp-logo{gap:12px}.bp-mark{width:46px;height:46px;border-radius:14px;background:#182f4c;border:1px solid #42658c;color:#c2dcff;box-shadow:none;font-size:1.1rem}
.bp-wordmark{font-size:1.25rem;letter-spacing:-.04em}.bp-kicker{font-size:.57rem;color:#8ca3bd;letter-spacing:.16em;margin-top:3px}
.bp-edition{text-align:right;color:#d7e2f0;font-size:.8rem;font-weight:600}.bp-edition span{display:block;color:#849ab5;font-size:.65rem;margin-top:3px;font-weight:400}
.st-key-bp_sport{width:100%!important}
.st-key-bp_sport [data-testid="stRadioGroup"]{display:grid!important;grid-template-columns:1.35fr repeat(5,minmax(0,1fr))!important;gap:6px!important;width:100%!important}
.st-key-bp_sport [data-testid="stRadioGroup"]>div{width:100%!important;min-width:0}
.st-key-bp_sport [data-testid="stRadioOption"]{width:100%!important;min-width:0!important;min-height:44px;justify-content:center;border:1px solid #2a3c52!important;border-radius:11px!important;background:#101a28!important;padding:10px 6px!important;box-sizing:border-box}
.st-key-bp_sport [data-testid="stRadioOption"][data-selected="true"]{background:#203e62!important;border-color:#78a7df!important;box-shadow:0 0 0 1px #78a7df25}
.st-key-bp_sport label p{font-size:.83rem;font-weight:650}
.board-intro{padding:16px 0 8px}.board-eyebrow{font-size:.62rem;letter-spacing:.17em;color:#84abd7;font-weight:700;margin-bottom:8px}
.board-intro h1{font-size:clamp(1.65rem,4vw,2.25rem);line-height:1.12;letter-spacing:-.045em;font-weight:750;margin:0;padding:0;color:#f1f5fb}
.board-intro p{font-size:.91rem;line-height:1.6;color:#a7b7cc;margin:10px 0 0}
[data-testid="stTabs"] [role="tablist"]{gap:12px;border-bottom:1px solid #2b3a50;margin-top:6px}
[data-testid="stTabs"] [role="tab"]{font-size:.73rem;min-height:46px;padding:9px 2px;font-weight:650;letter-spacing:.025em}
@media(max-width:640px){
.st-key-bp_toolbar > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:8px!important}
.st-key-bp_toolbar > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]{flex:1 1 100%!important;width:100%!important;min-width:0!important}
}
.st-key-bp_toolbar{padding-bottom:6px}.st-key-bp_toolbar [data-testid="stButton"] button{min-height:42px;border-radius:10px}
[data-testid="stWidgetLabel"]{background:transparent!important;border:0!important;padding:0!important;min-height:0!important}
.st-key-desk_status [data-testid="stWidgetLabel"]{display:none!important}
.st-key-desk_status{width:100%!important}
.st-key-desk_status [data-testid="stRadioGroup"]{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.st-key-desk_status [data-testid="stRadioGroup"]>div{display:flex}
.st-key-desk_status [data-testid="stRadioOption"]{border-radius:10px;padding:8px 5px;background:#101b2b;border:1px solid #293e58;min-height:44px;width:100%;justify-content:center}
.st-key-desk_status [data-testid="stRadioOption"]>div{width:100%;justify-content:center}
.st-key-desk_status [data-testid="stRadioOption"][data-selected="true"]{background:#254a75;border-color:#8ab5e7}
.st-key-desk_status [data-testid="stRadioOption"] p{font-size:.72rem;text-align:center;line-height:1.4}
.st-key-desk_status [data-testid="stRadioOption"]>div>div:first-child:not([data-testid="stMarkdownContainer"]),.st-key-bp_sport [data-testid="stRadioOption"]>div>div:first-child:not([data-testid="stMarkdownContainer"]){display:none}
.bp-mini{padding:18px;border-radius:18px;border:1px solid #2d4058;border-left:3px solid var(--bp-pick);box-shadow:0 5px 22px #00000018;transition:border-color .15s,box-shadow .15s}
.bp-mini:hover{border-color:#587aa1;box-shadow:0 7px 25px #00000035}
.bp-mini-top{font-size:.72rem;color:#a7bdd8;line-height:1.4;margin-bottom:13px}
.bp-mini-team{margin:11px 0;gap:11px}.bp-mini-name{font-size:.98rem;line-height:1.35;font-weight:650}
.bp-mini-badge{width:34px;height:34px;flex-basis:34px;border-radius:10px}.bp-mini-team strong{font-size:1.25rem;font-variant-numeric:tabular-nums}
.bp-mini-pick{padding-top:13px;margin-top:15px}.bp-mini-selected{font-size:.6rem;letter-spacing:.04em}.bp-mini-selected b{font-size:.95rem;letter-spacing:0;line-height:1.4}
.bp-mini-selected small{font-size:.71rem;letter-spacing:0}.bp-mini-confidence b{font-size:1.35rem;font-variant-numeric:tabular-nums}.bp-mini-confidence small{font-size:.53rem;letter-spacing:.04em}
.bp-mini-bar{height:4px;margin-top:13px}.bp-mini-link{display:flex;justify-content:space-between;gap:8px;color:#afccee;font-size:.73rem;border-top:1px solid #2b3e5633;margin-top:13px;padding-top:10px}
[class*="st-key-bp_game_tile_"] button:focus-visible{outline:3px solid #a8cbff!important;outline-offset:3px!important}
.story-compare{border:1px solid #30435d;border-radius:15px;overflow:hidden;margin:20px 0 10px;background:#0f1b2b}
.story-compare-head,.story-compare-row{display:grid;grid-template-columns:minmax(0,1.2fr) repeat(2,minmax(0,1fr));align-items:center;gap:12px;padding:13px 16px}
.story-compare-head{background:#1a2c43;color:#c8d9ee;font-size:.75rem}.story-compare-head span{font-size:.58rem;letter-spacing:.06em;color:#92accd}
.story-compare-head b{overflow-wrap:anywhere;line-height:1.4;text-align:right}.story-compare-row{border-top:1px solid #293b52;font-size:.83rem;color:#aebfd3}.story-compare-row strong{font-size:.95rem;color:#eef4ff;text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
[role="dialog"]{max-width:780px;width:calc(100vw - 32px);border:1px solid #354b68;border-radius:20px;background:#0d1521}
[role="dialog"] [data-testid="stMetricValue"]{font-size:1.5rem;white-space:normal!important;overflow:visible!important;text-overflow:clip;overflow-wrap:anywhere;line-height:1.3}[role="dialog"] [data-testid="stMarkdownContainer"] p{line-height:1.75;color:#c8d5e5}
[role="dialog"] h4{font-size:1.25rem;letter-spacing:-.025em;padding-top:8px}
@media(max-width:640px){
.block-container{padding:1rem .95rem 3rem}.bp-nav{margin-bottom:14px;padding-bottom:15px}.bp-wordmark{font-size:1.08rem}.bp-mark{width:39px;height:39px;border-radius:12px}.bp-kicker{font-size:.49rem}.bp-edition{font-size:.7rem}
.st-key-bp_sport [data-testid="stRadioOption"]{padding:9px 3px!important}.st-key-bp_sport label p{font-size:.72rem}
.board-intro{padding:12px 0 6px}.board-intro p{font-size:.82rem;margin-top:8px}.board-eyebrow{font-size:.57rem}
[data-testid="stTabs"] [role="tablist"]{gap:5px}[data-testid="stTabs"] [role="tab"]{font-size:.65rem;padding:8px 3px}
.bp-mini{padding:15px;border-radius:16px}.bp-mini-name{font-size:.94rem}.bp-mini-pick{margin-top:12px}.bp-mini-link{font-size:.72rem}
.story-compare-head,.story-compare-row{padding:11px 10px;gap:8px;grid-template-columns:minmax(0,1.15fr) repeat(2,minmax(0,1fr))}.story-compare-row{font-size:.72rem}.story-compare-row strong{font-size:.84rem}.story-compare-head{font-size:.68rem}
[role="dialog"]{width:calc(100vw - 16px);border-radius:16px}[role="dialog"] [data-testid="stMetricValue"]{font-size:1.2rem}
}
@media(prefers-reduced-motion:reduce){.bp-mini{transition:none}}
/* Liquid glass: static lighting and translucent surfaces, with blur limited
   to navigation and floating panels rather than every game in a long slate. */
:root{
 --bp-glass:rgba(19,32,51,.82);
 --bp-glass-edge:rgba(190,218,255,.23);
 --bp-glass-shadow:0 14px 38px rgba(0,0,0,.23),inset 0 1px 0 rgba(255,255,255,.13);
}
.stApp{background:
 radial-gradient(ellipse at 8% 5%,rgba(51,108,170,.27),transparent 36rem),
 radial-gradient(ellipse at 96% 30%,rgba(73,66,140,.19),transparent 42rem),
 radial-gradient(ellipse at 35% 95%,rgba(37,111,125,.13),transparent 38rem),#080e19}
.stApp .bp-nav{padding:18px 20px;margin-bottom:14px;border:1px solid var(--bp-glass-edge);border-radius:24px;
 background:linear-gradient(115deg,rgba(255,255,255,.09),rgba(255,255,255,.015)),var(--bp-glass);box-shadow:var(--bp-glass-shadow)}
.stApp .bp-mark{background:linear-gradient(145deg,rgba(173,218,255,.22),rgba(44,94,149,.26));border-color:rgba(191,220,255,.35);box-shadow:inset 0 1px 0 #ffffff25,0 5px 15px #00000020}
.stApp .st-key-bp_sport{padding:7px!important;border:1px solid var(--bp-glass-edge)!important;border-radius:20px;background:rgba(21,34,54,.65);box-shadow:var(--bp-glass-shadow);box-sizing:border-box}
.stApp .st-key-bp_sport [data-testid="stRadioOption"]{background:rgba(255,255,255,.035)!important;border-color:transparent!important;border-radius:13px!important}
.stApp .st-key-bp_sport [data-testid="stRadioOption"][data-selected="true"]{background:linear-gradient(135deg,rgba(127,184,246,.29),rgba(72,116,181,.2))!important;border-color:rgba(169,210,255,.55)!important;box-shadow:inset 0 1px 0 #ffffff20,0 4px 12px #00000020}
.stApp .st-key-desk_status [data-testid="stRadioOption"],
.stApp .st-key-bp_toolbar [data-testid="stPopover"] button{
 background:linear-gradient(150deg,rgba(255,255,255,.07),rgba(255,255,255,.015)),rgba(20,33,53,.8);
 border:1px solid var(--bp-glass-edge);box-shadow:inset 0 1px 0 #ffffff12;border-radius:13px;min-height:44px}
.stApp .st-key-desk_status [data-testid="stRadioOption"][data-selected="true"]{background:linear-gradient(135deg,#365a80,#223d60);border-color:#9dc6f4;box-shadow:inset 0 1px 0 #ffffff25}
.stApp .bp-mini{background:
 linear-gradient(145deg,rgba(255,255,255,.09),transparent 43%),
 radial-gradient(ellipse at 0 0,var(--bp-away-tint),transparent 68%),
 radial-gradient(ellipse at 100% 100%,var(--bp-home-tint),transparent 68%),var(--bp-glass);
 border-color:var(--bp-glass-edge);border-left-color:var(--bp-pick);border-radius:22px;box-shadow:var(--bp-glass-shadow)}
.stApp .bp-mini-top{color:#c2d2e7}.stApp .bp-mini-name{color:#f0f5ff}
.stApp .bp-mini-pick{border-top-color:#c0dcff26}.stApp .bp-mini-selected{color:#bbcee4}
.stApp .bp-mini-link{color:#c1dcfa;border-top-color:#c0dcff1c}
.stApp .bp-mini-badge{box-shadow:inset 0 1px 0 #ffffff40,0 3px 8px #00000025}
.stApp .ov-sport{background:linear-gradient(140deg,rgba(255,255,255,.085),transparent 48%),var(--bp-glass);border-color:var(--bp-glass-edge);border-radius:21px;box-shadow:var(--bp-glass-shadow)}
.stApp .ov-detail{background:rgba(5,15,30,.36);border-color:#b8d7ff20}
.stApp .ov-table-wrap,.stApp .story-compare{background:rgba(15,28,46,.8);border-color:var(--bp-glass-edge);box-shadow:inset 0 1px 0 #ffffff12}
.stApp .story-compare-head{background:rgba(86,126,173,.2)}
.stApp [data-testid="stExpander"] > details{background:linear-gradient(125deg,#ffffff06,transparent),rgba(17,30,48,.6);border-color:var(--bp-glass-edge);border-radius:14px}
[role="dialog"],[data-testid="stPopoverBody"]{
 background:linear-gradient(135deg,rgba(255,255,255,.065),transparent 45%),rgba(12,23,39,.95);
 border:1px solid rgba(187,216,255,.3);box-shadow:0 24px 80px #00000080,inset 0 1px 0 #ffffff18}
@supports ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){
 .stApp .bp-nav,.stApp .st-key-bp_sport{-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}
 [role="dialog"],[data-testid="stPopoverBody"]{-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px)}
}
@media(hover:hover) and (pointer:fine){
 .stApp .bp-mini:hover{border-color:#b7d8ff70;border-left-color:var(--bp-pick);box-shadow:0 16px 42px #00000040,inset 0 1px 0 #ffffff26}
}
.stApp .st-key-bp_sport label:focus-within,.stApp .st-key-desk_status label:focus-within,
.stApp .st-key-bp_toolbar button:focus-visible{outline:3px solid #c2dfff;outline-offset:3px}
@media(max-width:640px){
 .stApp .bp-nav{padding:14px;border-radius:20px}.stApp .bp-mini{border-radius:19px}
 .stApp .st-key-bp_sport{padding:5px!important;border-radius:17px}
 .stApp .st-key-bp_sport [data-testid="stRadioGroup"]{gap:3px!important}
 .stApp .st-key-bp_sport [data-testid="stRadioOption"]{padding:9px 1px!important;border-radius:11px!important}
 .stApp .bp-nav,.stApp .st-key-bp_sport{-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
}
@media(prefers-reduced-transparency:reduce){
 .stApp .bp-nav,.stApp .st-key-bp_sport,.stApp .bp-mini,.stApp .ov-sport,
 [role="dialog"],[data-testid="stPopoverBody"]{background:#142238!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
}
@media(prefers-reduced-motion:reduce){.stApp .bp-mini{transition:none}}
@media(forced-colors:active){
 .stApp .bp-nav,.stApp .st-key-bp_sport,.stApp .bp-mini,.stApp .ov-sport,
 [role="dialog"],[data-testid="stPopoverBody"]{background:Canvas!important;color:CanvasText!important;border-color:CanvasText!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
 .stApp .st-key-bp_sport [data-testid="stRadioOption"][data-selected="true"],
 .stApp .st-key-desk_status [data-testid="stRadioOption"][data-selected="true"]{outline:2px solid Highlight;outline-offset:-2px}
}
/* Game-first density: retain one native, accessible full-card action. */
.stApp .gameday-intro{padding:5px 0 2px}.stApp .gameday-intro h1{font-size:1.5rem}
.st-key-desk_quick_dates button{min-height:44px;border-radius:13px;border-color:var(--bp-glass-edge);background:var(--bp-glass);font-size:.85rem}
.st-key-desk_quick_dates button[kind="primary"]{background:linear-gradient(135deg,#365a80,#223d60);border-color:#9dc6f4;color:#f1f6ff}
.stApp .bp-mini{padding:12px 14px;border-radius:18px}
.stApp .bp-mini-top{font-size:.68rem;margin-bottom:7px}
.stApp .bp-mini-team{margin:6px 0;gap:9px}.stApp .bp-mini-name{font-size:.9rem;line-height:1.3}
.stApp .bp-mini-badge{width:29px;height:29px;flex-basis:29px;border-radius:9px}
.stApp .bp-mini-team strong{font-size:1.35rem;line-height:1.2}
.stApp .bp-mini-pick{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;padding-top:9px;margin-top:9px}
.stApp .bp-mini-selected{font-size:.62rem;min-width:0;width:auto}.stApp .bp-mini-selected b{font-size:.85rem;margin:3px 0;line-height:1.3}
.stApp .bp-mini-selected small{font-size:.66rem;line-height:1.35}
.stApp .bp-mini-confidence{display:block;width:auto;text-align:right}.stApp .bp-mini-confidence b{font-size:1.2rem;white-space:nowrap}
.stApp .bp-mini-confidence small{display:block;font-size:.62rem;letter-spacing:.015em;text-align:right;white-space:normal;max-width:90px}
.stApp .bp-mini-bar{display:none}.stApp .bp-mini-link{margin-top:7px;padding-top:7px;font-size:.65rem}
[role="dialog"] [data-testid="stTabs"] [role="tablist"]{gap:12px}
[role="dialog"] [data-testid="stTabs"] [role="tab"]{min-height:44px;font-size:.83rem;padding:8px 12px}
@container(max-width:250px){
 .stApp .bp-mini-pick{grid-template-columns:minmax(0,1fr)}
 .stApp .bp-mini-confidence{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
 .stApp .bp-mini-confidence small{order:-1;text-align:left;max-width:none}
}
/* A modal drawer: native focus trap, Escape/outside dismissal and app routing. */
.stApp .st-key-bp_header{padding:12px 15px;border:1px solid var(--bp-glass-edge);border-radius:22px;background:linear-gradient(115deg,#ffffff12,#ffffff03),var(--bp-glass);box-shadow:var(--bp-glass-shadow)}
.st-key-bp_header > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child{flex:0 0 44px!important;width:44px!important;min-width:44px!important}
.st-key-bp_header > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{flex:1 1 0!important;min-width:0!important}
.stApp .st-key-bp_header .bp-nav{padding:0;margin:0;border:0;border-radius:0;background:none;box-shadow:none;backdrop-filter:none}
.st-key-bp_open_menu button{width:44px!important;height:44px;min-height:44px;border-radius:50%;padding:0;border-color:var(--bp-glass-edge);background:#ffffff08}
.st-key-bp_open_menu button p{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.st-key-bp_open_menu button [data-testid="stIconMaterial"]{font-size:27px}
.stApp .st-key-bp_sport [data-testid="stRadioGroup"]{grid-template-columns:repeat(5,minmax(0,1fr))!important}
[role="dialog"]:has(.st-key-bp_drawer_content){position:fixed!important;inset:0 auto 0 0!important;transform:none!important;margin:0!important;width:min(340px,88vw)!important;max-width:88vw!important;height:100dvh!important;max-height:100dvh!important;border-radius:0 22px 22px 0;border-left:0;overflow-y:auto!important;box-sizing:border-box;padding-top:max(20px,env(safe-area-inset-top));padding-bottom:max(16px,env(safe-area-inset-bottom));animation:bp-drawer-enter .18s ease-out}
.st-key-bp_drawer_content button > div{justify-content:flex-start!important;width:100%}
.st-key-bp_drawer_content button[kind="primary"]{background:#223e60;border-color:#9dc6f4;color:#eef4ff}
.st-key-bp_drawer_content button{min-height:48px;justify-content:flex-start;text-align:left;padding:10px 14px;border-radius:12px;width:100%;font-size:1rem}
.st-key-bp_drawer_content [data-testid="stButton"] button p{font-size:.95rem}
.st-key-bp_drawer_content [data-testid="stCaptionContainer"]{letter-spacing:.1em;font-size:.65rem}
.stApp .st-key-bp_toolbar [data-testid="stPopover"] button{min-height:44px}
@keyframes bp-drawer-enter{from{translate:-100% 0}to{translate:0 0}}
@media(max-width:640px){
 .stApp .st-key-bp_header{padding:11px;border-radius:18px}.st-key-bp_header .bp-mark{display:none}.st-key-bp_header .bp-logo{gap:0}
 .stApp .st-key-bp_toolbar > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important}
 .stApp .st-key-bp_toolbar > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child{flex:2 1 0!important;width:auto!important}
 .stApp .st-key-bp_toolbar > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{flex:1 1 0!important;width:auto!important}
}
@media(prefers-reduced-motion:reduce){[role="dialog"]:has(.st-key-bp_drawer_content){animation:none!important}}
@media(prefers-reduced-transparency:reduce){.stApp .st-key-bp_header{background:#142238}}
@media(forced-colors:active){.stApp .st-key-bp_header{background:Canvas;color:CanvasText;border-color:CanvasText;box-shadow:none}}
/* Streamlit's negative markdown/caption margins assume a larger stack gap. */
.stMainBlockContainer [data-testid="stMarkdownContainer"]:has(.compact-board-intro),
.stMainBlockContainer [data-testid="stCaptionContainer"]{margin-bottom:0!important}
/* Square surfaces; native radio indicators remain recognizable controls. */
.stApp :is(.st-key-bp_header,.bp-nav,.bp-mark,.st-key-bp_sport,.bp-mini,.bp-mini-badge,.ov-sport,.ov-tag,.ov-detail,.ov-table-wrap,.ov-table,.story-compare,.bp-score,.bp-game-state,.hero,.card,.panel,.stat,.spotlight,.model-strip,.model-cell,.team-dot,.team-box),
.stApp [data-testid="stButton"] button,.stApp [data-testid="stPopover"] button,
.stApp .st-key-bp_sport [data-testid="stRadioOption"],.stApp .st-key-desk_status [data-testid="stRadioOption"],
.stApp .st-key-bp_board_view [data-testid="stRadioOption"],
.stApp [data-testid="stExpander"] > details,.stApp [data-testid="stExpander"] summary,
.stApp :is(input,textarea),[data-baseweb="select"] > div,[data-baseweb="input"],[data-baseweb="base-input"],
[data-testid="stPopoverBody"],[role="dialog"],[role="dialog"] button,
[role="dialog"] :is(.story-compare,.bp-score,.bp-game-state,.ov-tag,.stat),[role="dialog"] [style*="border-radius"],
[data-testid="stDataFrame"],[data-testid="stDataFrame"] > div,
[data-testid="stAlert"],[data-testid="stAlert"] > div,[data-baseweb="tag"],[data-baseweb="popover"],[data-baseweb="calendar"],
[role="dialog"] [data-testid="stExpander"] > details,[role="dialog"] [data-testid="stExpander"] summary,
[data-testid="stSelectbox"] [role="group"],[data-testid="stMultiSelect"] [role="group"],[data-testid="stWidgetLabel"],
.st-key-bp_toolbar [style*="border-radius"]{border-radius:0!important}
.stApp .compact-board-intro{padding:6px 0 0}.stApp .compact-board-intro h1{font-size:1.5rem;line-height:1.2}
.st-key-bp_board_view [data-testid="stRadioGroup"]{gap:6px}
.st-key-bp_board_view [data-testid="stRadioOption"]{min-height:44px;padding:6px 10px;border:1px solid var(--bp-glass-edge);background:rgba(18,31,49,.65);box-sizing:border-box}
.st-key-bp_board_view [data-testid="stRadioOption"][data-selected="true"]{background:#223e60;border-color:#9dc6f4}
.st-key-bp_board_view [data-testid="stRadioOption"] p{font-size:.8rem}
@media(max-width:640px){
 .stApp .block-container{padding-top:.5rem}
 .stMainBlockContainer [data-testid="stVerticalBlock"]{gap:6px}
 .stApp .st-key-bp_header{padding:8px 10px}
 .stApp .st-key-bp_sport{padding:4px!important}
 .stApp .st-key-bp_toolbar{padding-bottom:0}
 .stApp .st-key-bp_toolbar [data-testid="stMarkdownContainer"] p{margin:0}
 .stApp .compact-board-intro{padding:3px 0 0}.stApp .compact-board-intro h1{font-size:1.3rem;line-height:1.2}
 .stApp [data-testid="stCaptionContainer"] p{margin-bottom:0}
 .stApp [data-testid="stExpander"] summary{min-height:44px;padding:8px 10px}
 .stApp .bp-mini{margin-top:2px}
}
</style>''',unsafe_allow_html=True)
