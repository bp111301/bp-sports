"""Download NHL Stats REST per-game team reports for leakage-safe rolling features."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd,requests

BASE="https://api.nhle.com/stats/rest/en/team"
REPORTS=["summary","powerplay","penaltykill"]

def fetch(report,season):
 if str(season)=='20262027':
  from nhl_stats import report_rows, request_page, validate_report
  def get_page(url):
   return request_page(url),None
  frame,_=report_rows(report,get_page,str(season))
  schedule=Path('runtime/nhl/prospective/current_games/nhl_games_20262027.csv')
  games=pd.read_csv(schedule,dtype={'season':str})
  if games.game_id.duplicated().any() or not games.season.eq(str(season)).all():
   raise ValueError('Duplicate or wrong-season schedule')
  finals=games[games.game_state.isin(['OFF','FINAL'])]
  if finals[['home_score','away_score']].isna().any().any() or finals.home_score.eq(finals.away_score).any():
   raise ValueError('Invalid NHL final')
  validate_report(report,frame,season,finals)
  return frame.to_dict('records')
 params={"isAggregate":"false","isGame":"true","start":0,"limit":-1,"factCayenneExp":"gamesPlayed>=1","cayenneExp":f"seasonId={season} and gameTypeId=2"}
 r=requests.get(f"{BASE}/{report}",params=params,timeout=60,headers={"User-Agent":"BP-Sports-Research/1.0"});r.raise_for_status();return r.json().get("data",[])

def main():
 ap=argparse.ArgumentParser();ap.add_argument("seasons",nargs="+");ap.add_argument("--out-dir",default="runtime/nhl/team_game_stats");ap.add_argument("--schema-out",default="research/nhl/results/team_stats_schema.json");a=ap.parse_args();out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True);schemas={}
 for s in a.seasons:
  for report in REPORTS:
   rows=fetch(report,s);df=pd.DataFrame(rows);dest=out/f"{report}_{s}.csv";df.to_csv(dest,index=False);schemas[f"{report}_{s}"]={"rows":int(len(df)),"columns":list(df.columns)};print(s,report,len(df),list(df.columns))
 Path(a.schema_out).parent.mkdir(parents=True,exist_ok=True);Path(a.schema_out).write_text(json.dumps(schemas,indent=2)+"\n")
if __name__=="__main__":main()
